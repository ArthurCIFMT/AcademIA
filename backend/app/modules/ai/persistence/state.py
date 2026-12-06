import os
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta
from uuid import UUID, uuid4, uuid5

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.contracts.structured import digest
from app.events.contracts import AuditEvent
from app.modules.ai.orchestration.settings import Config
from app.modules.ai.persistence.models import (
    EvidenceRecord,
    Execution,
    StageRecord,
    TriageRecord,
)
from app.modules.ai.ports.execution import Context, ExecutionConflict, ProviderError
from app.modules.ai.schemas.execution import (
    Completion,
    Consumption,
    ProviderQuotaInfo,
    RunRequest,
    RunResult,
    Stage,
    Usage,
    request_payload,
)
from app.modules.audit.service import record_audit
from app.modules.identity.service import utc_now
from app.policies.access import Actor

_WORKER = uuid4()


class RateLimited(Exception):
    retry_after = 60


class PostgresState:
    def __init__(
        self,
        sessions: sessionmaker[Session],
        *,
        context: Context | None = None,
        base_id: UUID | None = None,
        publisher: Callable[[Session, Actor, Execution, RunResult], UUID] | None = None,
        clock: Callable[[], float] = time.perf_counter,
        now: Callable[[], datetime] = utc_now,
        worker: UUID = _WORKER,
    ) -> None:
        self.sessions, self.context, self.base_id = sessions, context, base_id
        self.publisher, self.clock, self.now, self.worker = (
            publisher,
            clock,
            now,
            worker,
        )
        raw_wait = os.environ.get("ACADEMIA_LLM_QUOTA_ESPERA_SEGUNDOS", "60")
        if not (raw_wait.isascii() and raw_wait.isdecimal() and len(raw_wait) <= 4):
            raise ValueError("Espera de cota de LLM inválida.")
        self.quota_wait = int(raw_wait)
        if not 1 <= self.quota_wait <= 3600:
            raise ValueError("Espera de cota de LLM deve ter entre 1 e 3600 segundos.")

    @staticmethod
    def id(actor: Actor, id: UUID) -> UUID:
        return uuid5(actor.user_id, str(id))

    @staticmethod
    def _serialize(result: RunResult) -> dict[str, object]:
        return result.model_dump(
            mode="json", exclude={"proposta", "evidencias", "consumo"}
        )

    @staticmethod
    def _consumption(stage: StageRecord) -> Consumption:
        incoming, outgoing = stage.tokens_entrada, stage.tokens_saida
        if (incoming is None) != (outgoing is None):
            raise ValueError("Consumo persistido incoerente.")
        usage = (
            Usage(
                prompt_tokens=incoming,
                completion_tokens=outgoing,
                total_tokens=incoming + outgoing,
            )
            if incoming is not None and outgoing is not None
            else None
        )
        return Consumption.model_validate(
            {
                "etapa": stage.tipo,
                "tentativa": stage.tentativa or 1,
                "provedor": stage.provedor,
                "modelo": stage.modelo,
                "quota": stage.quota,
                "recusada_por_cota": stage.estado == "RECUSADA_POR_COTA",
                "chamadas_fisicas": stage.chamadas,
                "limite_saida_tokens": stage.limite_saida_tokens,
                "prompt_bytes": stage.prompt_bytes,
                "prompt_sha256": stage.prompt_sha256,
                "uso": usage,
                "consumo_desconhecido": usage is None,
            }
        )

    def _view(self, session: Session, row: Execution) -> RunResult:
        result = RunResult.model_validate(row.resultado)
        consumption = [
            self._consumption(stage)
            for stage in session.scalars(
                select(StageRecord)
                .where(StageRecord.execucao_id == row.id)
                .order_by(StageRecord.tipo, StageRecord.tentativa)
            )
        ]
        return result.model_copy(
            update={
                "consumo": consumption,
                "versao_publicada_id": row.versao_publicada_id,
            }
        )

    @contextmanager
    def _locked(self, actor: Actor, id: UUID) -> Iterator[tuple[Session, Execution]]:
        with self.sessions.begin() as session:
            row = session.get(Execution, self.id(actor, id))
            if row is None or row.ator_id != actor.user_id:
                raise KeyError(id)
            session.execute(
                text("SELECT pg_advisory_xact_lock(hashtextextended(:client, 0))"),
                {"client": str(row.cliente_id)},
            )
            row = session.scalar(
                select(Execution)
                .where(Execution.id == row.id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            assert row is not None
            yield session, row

    def _terminal(self, row: Execution, result: RunResult) -> None:
        row.estado, row.terminada_em = result.estado, self.now()
        row.modelo = result.modelo
        row.resultado = self._serialize(result)

    def _expire(self, session: Session, row: Execution) -> None:
        if row.estado != "EM_EXECUCAO":
            return
        if row.worker_id != self.worker or self.now() >= row.prazo_em:
            result = self._view(session, row).model_copy(
                update={
                    "estado": "TIMEOUT"
                    if self.now() >= row.prazo_em
                    else "INTERROMPIDA",
                    "motivo": "PRAZO_OU_PROCESSO_ENCERRADO",
                }
            )
            self._terminal(row, result)

    def lookup(
        self, actor: Actor, client_id: UUID, request: RunRequest
    ) -> RunResult | None:
        with self.sessions.begin() as session:
            exists = session.get(Execution, self.id(actor, request.solicitacao_id))
        if exists is None:
            return None
        with self._locked(actor, request.solicitacao_id) as (session, row):
            if row.cliente_id != client_id or row.request_hash != digest(
                request_payload(request)
            ):
                raise ExecutionConflict()
            self._expire(session, row)
            return self._view(session, row)

    def claim(
        self,
        actor: Actor,
        client_id: UUID,
        request: RunRequest,
        input_hash: str,
        initial: RunResult,
        deadline: float,
    ) -> tuple[bool, RunResult]:
        with self.sessions.begin() as session:
            session.execute(
                text("SELECT pg_advisory_xact_lock(hashtextextended(:client, 0))"),
                {"client": str(client_id)},
            )
            old = session.get(Execution, self.id(actor, request.solicitacao_id))
            if old:
                if (
                    old.cliente_id != client_id
                    or old.request_hash != digest(request_payload(request))
                    or old.entrada_hash != input_hash
                ):
                    raise ExecutionConflict()
                self._expire(session, old)
                return False, self._view(session, old)
            now = self.now()
            from app.modules.ai.chat.quota import occupied_slots

            count = (
                occupied_slots(
                    session, client_id, self.id(actor, request.solicitacao_id)
                )
                if request.finalidade in {"DUVIDA", "ADAPTACAO"}
                else 0
            )
            if request.finalidade in {"DUVIDA", "ADAPTACAO"} and count >= 6:
                raise RateLimited()
            remaining = deadline - self.clock()
            if remaining <= 0:
                raise ProviderError("TIMEOUT")
            prep = self.context.preparation if self.context else None
            row = Execution(
                id=self.id(actor, request.solicitacao_id),
                ator_id=actor.user_id,
                cliente_id=client_id,
                idempotency_key=f"{actor.user_id}:{request.solicitacao_id}",
                entrada_hash=input_hash,
                request_hash=digest(request_payload(request)),
                finalidade=request.finalidade,
                estado="EM_EXECUCAO",
                onboarding_id=prep.snapshot.id if prep and prep.snapshot else None,
                versao_base_id=self.base_id,
                versao_publicada_id=None,
                config_version=1,
                modelo=initial.modelo,
                prompt_version=initial.versao_prompts,
                iniciada_em=now,
                prazo_em=now + timedelta(seconds=remaining),
                terminada_em=None,
                resultado=self._serialize(initial),
                worker_id=self.worker,
            )
            session.add(row)
            session.flush()
            return True, initial

    def phase(self, actor: Actor, id: UUID, phase: str) -> None:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            if row.estado == "EM_EXECUCAO":
                result = self._view(session, row)
                row.resultado = self._serialize(
                    result.model_copy(update={"etapas": [*result.etapas, phase]})
                )

    def reserve(self, actor: Actor, id: UUID, consumption: Consumption) -> None:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            existing = self._stage(session, row, consumption.etapa)
            if row.estado != "EM_EXECUCAO":
                raise ProviderError("ETAPA_ENCERRADA_OU_RESERVADA")
            config = Config.load()
            tokens, _ = config.stage_limits(consumption.etapa)
            allowed = {"CHAT"} if row.finalidade == "DUVIDA" else {"TRIAGEM", "GERACAO"}
            if (
                consumption.etapa not in allowed
                or consumption.chamadas_fisicas != 0
                or not 0 < consumption.limite_saida_tokens <= tokens
                or not 0 < consumption.prompt_bytes <= config.prompt_bytes
            ):
                raise ProviderError("ORCAMENTO_INVALIDO")
            if consumption.tentativa == 2:
                if (
                    row.finalidade == "ADAPTACAO"
                    or existing is None
                    or existing.tentativa != 1
                    or existing.estado != "RECUSADA_POR_COTA"
                    or not consumption.provedor
                    or existing.provedor == consumption.provedor
                    or session.scalar(
                        select(StageRecord.id).where(
                            StageRecord.execucao_id == row.id,
                            StageRecord.tentativa == 2,
                        )
                    )
                    is not None
                ):
                    raise ProviderError("ETAPA_ENCERRADA_OU_RESERVADA")
            elif existing is not None:
                raise ProviderError("ETAPA_ENCERRADA_OU_RESERVADA")
            session.add(
                StageRecord(
                    id=uuid5(
                        row.id,
                        consumption.etapa
                        if consumption.tentativa == 1
                        else f"{consumption.etapa}:2",
                    ),
                    execucao_id=row.id,
                    tipo=consumption.etapa,
                    tentativa=consumption.tentativa,
                    provedor=consumption.provedor,
                    modelo=consumption.modelo,
                    estado="RESERVADA",
                    chamadas=0,
                    limite_saida_tokens=consumption.limite_saida_tokens,
                    prompt_bytes=consumption.prompt_bytes,
                    prompt_sha256=consumption.prompt_sha256,
                    enviada_em=None,
                    duracao_ms=None,
                    tokens_entrada=None,
                    tokens_saida=None,
                )
            )

    @staticmethod
    def _stage(session: Session, row: Execution, stage: Stage) -> StageRecord | None:
        return session.scalar(
            select(StageRecord)
            .where(StageRecord.execucao_id == row.id, StageRecord.tipo == stage)
            .order_by(StageRecord.tentativa.desc())
            .limit(1)
        )

    def _quota_block(self, session: Session, provider: str, stage: Stage) -> str | None:
        entry = session.scalar(
            select(StageRecord)
            .where(
                StageRecord.provedor == provider,
                StageRecord.quota_observada_em.is_not(None),
            )
            .order_by(StageRecord.quota_observada_em.desc())
            .limit(1)
        )
        if entry is None or entry.quota is None or entry.quota_observada_em is None:
            return None
        quota = ProviderQuotaInfo.model_validate(entry.quota)
        age = (self.now() - entry.quota_observada_em).total_seconds()
        if entry.estado == "RECUSADA_POR_COTA":
            reset = (
                quota.renova_pedidos_segundos
                if quota.janela == "DIA" and quota.pedidos_dia_restantes == 0
                else quota.renova_tokens_segundos
                if quota.janela == "MINUTO" and quota.tokens_minuto_restantes == 0
                else None
            )
            waits = [
                value for value in (quota.espera_segundos, reset) if value is not None
            ]
            wait = max(waits, default=self.quota_wait)
            if age < wait:
                return "QUOTA_EXCEDIDA"
        if stage == "CHAT" and provider == "groq":
            pending_calls, pending_tokens = session.execute(
                select(
                    func.count(),
                    func.coalesce(func.sum(StageRecord.limite_saida_tokens), 0),
                ).where(
                    StageRecord.provedor == provider,
                    StageRecord.estado == "ENVIADA",
                    StageRecord.enviada_em
                    > max(entry.quota_observada_em, self.now() - timedelta(seconds=60)),
                )
            ).one()
            if (
                quota.pedidos_dia_restantes is not None
                and quota.pedidos_dia_restantes <= 2 + pending_calls
                and age < (quota.renova_pedidos_segundos or 60)
            ):
                return "COTA_RESERVADA_PARA_FICHA"
            if quota.tokens_minuto_restantes is not None and age < (
                quota.renova_tokens_segundos or 60
            ):
                config = Config.load("principal")
                usage = session.execute(
                    select(StageRecord.tipo, func.max(StageRecord.tokens_entrada))
                    .where(
                        StageRecord.provedor == provider,
                        StageRecord.modelo == config.model,
                        StageRecord.enviada_em > self.now() - timedelta(days=1),
                        StageRecord.tokens_entrada.is_not(None),
                    )
                    .group_by(StageRecord.tipo)
                )
                observed = {step: tokens for step, tokens in usage}
                estimated_stages: tuple[Stage, ...] = ("TRIAGEM", "GERACAO", "CHAT")
                reserved = sum(
                    config.stage_limits(step)[0] + (observed.get(step) or 0)
                    for step in estimated_stages
                )
                if quota.tokens_minuto_restantes <= reserved + pending_tokens:
                    return "COTA_RESERVADA_PARA_FICHA"
        return None

    def quota_block(self, provider: str, stage: Stage) -> str | None:
        with self.sessions.begin() as session:
            return self._quota_block(session, provider, stage)

    def dispatched(self, actor: Actor, id: UUID, stage: Stage) -> None:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            entry = self._stage(session, row, stage)
            if row.estado != "EM_EXECUCAO" or entry is None or entry.chamadas:
                raise ProviderError("DESPACHO_RECUSADO")
            if entry.provedor:
                session.execute(
                    text(
                        "SELECT pg_advisory_xact_lock(hashtextextended(:provider, 1))"
                    ),
                    {"provider": entry.provedor},
                )
                reason = self._quota_block(session, entry.provedor, stage)
                if reason:
                    raise ProviderError(reason)
            entry.enviada_em = self.now()
            entry.chamadas, entry.estado = 1, "ENVIADA"

    def usage(
        self, actor: Actor, id: UUID, stage: Stage, completion: Completion
    ) -> None:
        with self._locked(actor, id) as (session, row):
            entry = self._stage(session, row, stage)
            if entry is None or entry.chamadas != 1:
                raise ProviderError("CONSUMO_SEM_DESPACHO")
            entry.estado = "RECEBIDA"
            if completion.quota and (
                completion.quota.tokens_minuto_restantes is not None
                or completion.quota.pedidos_dia_restantes is not None
            ):
                entry.quota = completion.quota.model_dump(mode="json")
                entry.quota_observada_em = self.now()
            if entry.enviada_em:
                entry.duracao_ms = max(
                    0, int((self.now() - entry.enviada_em).total_seconds() * 1000)
                )
            entry.tokens_entrada, entry.tokens_saida = (
                (completion.usage.prompt_tokens, completion.usage.completion_tokens)
                if completion.usage is not None
                else (None, None)
            )

    def reject_quota(
        self, actor: Actor, id: UUID, stage: Stage, quota: ProviderQuotaInfo
    ) -> None:
        with self._locked(actor, id) as (session, row):
            entry = self._stage(session, row, stage)
            if entry is None or entry.estado != "ENVIADA":
                raise ProviderError("CONSUMO_SEM_DESPACHO")
            entry.estado = "RECUSADA_POR_COTA"
            entry.quota, entry.quota_observada_em = (
                quota.model_dump(mode="json"),
                self.now(),
            )

    def active(self, actor: Actor, id: UUID, now: float) -> bool:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            return row.estado == "EM_EXECUCAO"

    def finish(self, actor: Actor, id: UUID, result: RunResult) -> RunResult:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            terminal = row.estado != "EM_EXECUCAO"
            if terminal:
                ended = self._view(session, row)
                result = ended.model_copy(
                    update={
                        "triagem": result.triagem or ended.triagem,
                        "evidencias": result.evidencias,
                    }
                )
            if not terminal and result.proposta and self.publisher:
                # Savepoint impede publicação parcial, preservando o recibo de falha.
                try:
                    with session.begin_nested():
                        published = self.publisher(session, actor, row, result)
                        if self.now() >= row.prazo_em:
                            raise PublicationRejected("PRAZO_PUBLICACAO_EXCEDIDO")
                    row.versao_publicada_id = published
                    result = result.model_copy(
                        update={
                            "estado": "PUBLICADA",
                            "versao_publicada_id": published,
                            "proposta": None,
                        }
                    )
                except PublicationRejected as error:
                    result = result.model_copy(
                        update={
                            "estado": "TIMEOUT"
                            if error.code == "PRAZO_PUBLICACAO_EXCEDIDO"
                            else "INTERROMPIDA",
                            "motivo": error.code,
                            "proposta": None,
                        }
                    )
            elif not terminal and result.proposta:
                result = result.model_copy(
                    update={
                        "estado": "FALHA",
                        "motivo": "PUBLICADOR_AUSENTE",
                        "proposta": None,
                    }
                )
            if result.triagem and result.triagem.snapshot:
                triage = result.triagem
                assert triage.snapshot is not None
                triage_id = uuid5(row.id, "triagem")
                stored_triage = session.get(TriageRecord, triage_id)
                if stored_triage:
                    stored_triage.estado = triage.estado
                    stored_triage.motivos = list(triage.motivos)
                else:
                    session.add(
                        TriageRecord(
                            id=uuid5(row.id, "triagem"),
                            execucao_id=row.id,
                            onboarding_id=triage.snapshot.id,
                            regra_version=triage.regra_versao,
                            estado=triage.estado,
                            motivos=list(triage.motivos),
                        )
                    )
            for evidence in result.evidencias:
                if (
                    session.get(
                        EvidenceRecord, uuid5(row.id, str(evidence.fragmento_id))
                    )
                    is not None
                ):
                    continue
                session.add(
                    EvidenceRecord(
                        id=uuid5(row.id, str(evidence.fragmento_id)),
                        execucao_id=row.id,
                        fragmento_id=evidence.fragmento_id,
                        finalidade=row.finalidade,
                        metadados=evidence.model_dump(mode="json", exclude={"texto"}),
                    )
                )
            if terminal:
                row.resultado = self._serialize(result)
            else:
                self._terminal(row, result.model_copy(update={"proposta": None}))
            record_audit(
                session,
                AuditEvent(
                    id=uuid5(row.id, "finished"),
                    actor_id=actor.user_id,
                    action="ai.execution.finished",
                    resource_type="execucao_ia",
                    resource_id=row.id,
                    reason_code=result.estado.lower(),
                    correlation_id=id,
                    occurred_at=self.now(),
                ),
            )
            session.flush()
            return self._view(session, row)

    def cancel(self, actor: Actor, id: UUID) -> RunResult:
        with self._locked(actor, id) as (session, row):
            self._expire(session, row)
            if row.estado == "EM_EXECUCAO":
                self._terminal(
                    row,
                    self._view(session, row).model_copy(
                        update={
                            "estado": "CANCELADA",
                            "motivo": "CANCELAMENTO_SOLICITADO",
                            "resposta": None,
                            "proposta": None,
                        }
                    ),
                )
            return self._view(session, row)


class PublicationRejected(Exception):
    def __init__(self, code: str) -> None:
        self.code = code
