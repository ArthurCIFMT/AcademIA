import json
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.modules.ai.adapters.gemini import GeminiAdapter
from app.modules.ai.adapters.groq import GroqAdapter
from app.modules.ai.adapters.quota_headers import rejected_quota
from app.modules.ai.generation import GenerationService
from app.modules.ai.orchestration.reserve import Reserve, demo_reserve_stages
from app.modules.ai.orchestration.service import Orchestrator
from app.modules.ai.orchestration.settings import Config, GeminiSettings, GroqSettings
from app.modules.ai.persistence.models import StageRecord
from app.modules.ai.persistence.state import PostgresState
from app.modules.ai.ports.execution import ProviderError, ProviderQuota
from app.modules.ai.schemas.execution import (
    Completion,
    ProviderQuotaInfo,
    RunResult,
    Stage,
)
from app.modules.knowledge.ingestion.index_models import Fragment, Ingestion
from app.modules.training.workout_models import WorkoutVersion
from app.policies.access import Actor
from tests.ai.execution_fakes import Contexts, Model, Sources
from tests.ai.test_execution import chat, plan, request, setup, triage
from tests.ai.test_generation import Provider, Scenario
from tests.ai.test_generation import scenario as scenario
from tests.knowledge.test_indexing import migration as migration
from tests.knowledge.test_indexing import sessions as sessions


def refusal() -> ProviderQuota:
    return ProviderQuota(ProviderQuotaInfo(janela="DIA", espera_segundos=120))


@pytest.mark.parametrize("step", ["TRIAGEM", "GERACAO"])
def test_local_quota_switch_preserves_completed_triage_and_replay(step: str) -> None:
    actor, context, evidence, state = setup()
    valid_plan = json.dumps(plan(context, evidence))
    primary = Model([refusal()] if step == "TRIAGEM" else [triage(), refusal()])
    backup = Model([triage(), valid_plan] if step == "TRIAGEM" else [valid_plan])
    fallback = Reserve(
        Config.load("reserva-gemini"), backup, frozenset({"TRIAGEM", "GERACAO"})
    )
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=fallback,
    )
    req = request()
    result = service.execute(actor, actor.user_id, req)
    assert result.estado == "PRONTA_PARA_PUBLICACAO" and result.proposta
    assert result.houve_troca_modelo and result.modelo == fallback.config.model
    assert primary.calls == (
        ["TRIAGEM"] if step == "TRIAGEM" else ["TRIAGEM", "GERACAO"]
    )
    assert backup.calls == (
        ["TRIAGEM", "GERACAO"] if step == "TRIAGEM" else ["GERACAO"]
    )
    assert len(result.consumo) == 3
    failed = next(row for row in result.consumo if row.recusada_por_cota)
    assert failed.tentativa == 1 and failed.quota and failed.quota.janela == "DIA"
    assert failed.consumo_desconhecido and failed.provedor == "groq"
    assert service.execute(actor, actor.user_id, req) == result
    assert len(primary.calls) + len(backup.calls) == 3


@pytest.mark.parametrize(
    "primary_code", ["QUOTA_LOCAL", "CREDENCIAL_RECUSADA", "TIMEOUT"]
)
def test_non_provider_quota_does_not_switch(primary_code: str) -> None:
    actor, context, evidence, state = setup()
    primary = Model([ProviderError(primary_code)])
    backup = Model([])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(
            Config.load("reserva-gemini"), backup, frozenset({"TRIAGEM", "GERACAO"})
        ),
    )
    result = service.execute(actor, actor.user_id, request())
    assert result.motivo == primary_code and not result.houve_troca_modelo
    assert not backup.calls


def test_chat_prefers_qualified_demo_model_and_stops_on_second_quota() -> None:
    actor, context, evidence, state = setup()
    primary, backup = Model([refusal()]), Model([refusal()])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(Config.load("reserva-gemini"), backup, frozenset({"CHAT"})),
    )
    result = service.execute(actor, actor.user_id, request("DUVIDA"))
    assert result.estado == "FALHA" and result.motivo == "QUOTA_EXCEDIDA"
    assert result.houve_troca_modelo and result.resposta is None
    assert [row.provedor for row in result.consumo] == ["gemini", "groq"]
    assert primary.calls == backup.calls == ["CHAT"]


def test_revoked_evidence_after_rejection_prevents_another_dispatch() -> None:
    actor, context, evidence, state = setup()
    primary = Model([refusal()], hook=lambda: setattr(evidence, "valid", False))
    alternate = Model([])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(
            Config.load("reserva-gemini"), alternate, frozenset({"TRIAGEM", "GERACAO"})
        ),
    )
    result = service.execute(actor, actor.user_id, request())
    assert result.motivo == "EVIDENCIA_SUPERADA" and not alternate.calls


def test_cancelled_request_does_not_dispatch_its_reserve() -> None:
    actor, context, evidence, state = setup()
    req = request("DUVIDA")

    def cancel() -> None:
        state.cancel(actor, req.solicitacao_id)

    primary = Model([])
    preferred = Model([refusal()], hook=cancel)
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(Config.load("reserva-gemini"), preferred, frozenset({"CHAT"})),
    )
    result = service.execute(actor, actor.user_id, req)
    assert result.estado == "CANCELADA"
    assert preferred.calls == ["CHAT"] and not primary.calls


@pytest.mark.parametrize(
    ("headers", "body", "window"),
    [
        (
            {"x-ratelimit-remaining-tokens": "0", "retry-after": "12"},
            "Limite",
            "MINUTO",
        ),
        (
            {"x-ratelimit-remaining-tokens": "882"},
            "limit on tokens per day (TPD)",
            "DIA",
        ),
        ({}, "Indisponível", "DESCONHECIDA"),
    ],
)
def test_quota_diagnostic_classifies_only_known_signals(
    headers: dict[str, str], body: str, window: str
) -> None:
    response = httpx.Response(429, headers=headers, text=body)
    info = rejected_quota(response, groq=True)
    assert info.janela == window
    assert info.espera_segundos == (12 if window == "MINUTO" else None)
    assert body not in info.model_dump_json()


def test_gemini_retry_detail_and_bucket_are_sanitized() -> None:
    response = httpx.Response(
        429,
        json={
            "error": {
                "details": [
                    {"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier"},
                    {"retryDelay": "13.2s"},
                ]
            }
        },
    )
    info = rejected_quota(response)
    assert info.janela == "MINUTO" and info.espera_segundos == 14
    assert "GenerateRequests" not in info.model_dump_json()


def test_demonstration_requires_qualification_and_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = Config.load("principal")
    monkeypatch.setenv("ACADEMIA_LLM_RESERVA_ETAPAS", "CHAT")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-sintetica")
    monkeypatch.delenv("ACADEMIA_LLM_DEMO_SINTETICA", raising=False)
    assert not demo_reserve_stages(config)
    monkeypatch.setenv("ACADEMIA_LLM_DEMO_SINTETICA", "1")
    assert demo_reserve_stages(config) == {"CHAT"}
    monkeypatch.setenv("ACADEMIA_LLM_RESERVA_ETAPAS", "")
    assert not demo_reserve_stages(config)


@pytest.fixture
def authorized_chat(
    sessions: sessionmaker[Session], scenario: Scenario
) -> tuple[Actor, Contexts, Sources]:
    actor = scenario[0]["cliente"]
    _, context, evidence, _ = setup()
    context.context = replace(
        context.context, actor_id=actor.user_id, client_id=actor.user_id
    )
    with sessions.begin() as session:
        fragment = session.scalars(select(Fragment)).first()
        assert fragment is not None
        ingestion = session.get(Ingestion, fragment.ingestao_id)
        assert ingestion is not None
        evidence.package.evidencias[0] = evidence.package.evidencias[0].model_copy(
            update={
                "fragmento_id": fragment.id,
                "ingestao_id": ingestion.id,
                "documento_versao_id": ingestion.documento_versao_id,
                "texto_hash": fragment.texto_hash,
            }
        )
    return actor, context, evidence


@pytest.mark.integration
def test_provider_quota_attempts_are_persisted_and_expire(
    sessions: sessionmaker[Session], authorized_chat: tuple[Actor, Contexts, Sources]
) -> None:
    actor, context, evidence = authorized_chat
    timestamp = datetime(2026, 12, 4, 15, 0, tzinfo=UTC)
    state = PostgresState(sessions, now=lambda: timestamp)
    primary, backup = Model([chat(evidence)]), Model([refusal()])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(Config.load("reserva-gemini"), backup, frozenset({"CHAT"})),
    )
    req = request("DUVIDA")
    result = service.execute(actor, actor.user_id, req)
    assert result.estado == "RESPOSTA_PRONTA" and result.houve_troca_modelo
    assert state.quota_block("gemini", "CHAT") == "QUOTA_EXCEDIDA"
    assert state.lookup(actor, actor.user_id, req) == result
    timestamp += timedelta(seconds=121)
    assert state.quota_block("gemini", "CHAT") is None
    with sessions.begin() as session:
        stages = list(
            session.scalars(select(StageRecord).order_by(StageRecord.tentativa))
        )
        assert [stage.provedor for stage in stages] == ["gemini", "groq"]
        assert [stage.estado for stage in stages] == ["RECUSADA_POR_COTA", "RECEBIDA"]
        assert stages[0].tokens_entrada is None


@pytest.mark.integration
def test_cloudflare_fallback_keeps_its_provider_in_persisted_attempts(
    sessions: sessionmaker[Session], authorized_chat: tuple[Actor, Contexts, Sources]
) -> None:
    actor, context, evidence = authorized_chat
    state = PostgresState(sessions)
    primary = Model([refusal()])
    cloudflare = Model([chat(evidence)])
    config = Config.load("reserva-cloudflare")
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        chat_reserve=Reserve(config, cloudflare, frozenset({"CHAT"})),
    )
    req = request("DUVIDA")
    result = service.execute(actor, actor.user_id, req)
    assert result.estado == "RESPOSTA_PRONTA"
    assert result.modelo == config.model and result.houve_troca_modelo
    assert state.lookup(actor, actor.user_id, req) == result
    with sessions.begin() as session:
        attempts = session.scalars(
            select(StageRecord).order_by(StageRecord.tentativa)
        ).all()
        assert [attempt.provedor for attempt in attempts] == ["groq", "cloudflare"]
        assert [attempt.tentativa for attempt in attempts] == [1, 2]


@pytest.mark.integration
def test_quota_after_triage_publishes_once_with_real_database(
    sessions: sessionmaker[Session], scenario: Scenario, monkeypatch: pytest.MonkeyPatch
) -> None:
    people, prepared, groq_double = scenario
    actor = people["cliente"]
    gemini = Config.load("reserva-gemini")
    gemini_double = Provider()

    def groq_handler(req: httpx.Request) -> httpx.Response:
        if groq_double.calls:
            return httpx.Response(429, headers={"Retry-After": "10"})
        return groq_double.handle(req)

    def gemini_handler(req: httpx.Request) -> httpx.Response:
        response = gemini_double.handle(req)
        return httpx.Response(
            200, json={**response.json(), "modelVersion": gemini.model}
        )

    key = SecretStr("synthetic-test-key")

    def adapter(config: Config) -> GroqAdapter | GeminiAdapter:
        if config.provider == "groq":
            return GroqAdapter(
                config,
                GroqSettings(api_key=key),
                transport=httpx.MockTransport(groq_handler),
            )
        return GeminiAdapter(
            config,
            GeminiSettings(api_key=key),
            transport=httpx.MockTransport(gemini_handler),
        )

    monkeypatch.setenv("ACADEMIA_LLM_PROFILE", "principal")
    monkeypatch.setenv("ACADEMIA_LLM_DEMO_SINTETICA", "1")
    monkeypatch.setenv("ACADEMIA_LLM_RESERVA_ETAPAS", "GERACAO")
    monkeypatch.setenv("GEMINI_API_KEY", key.get_secret_value())
    monkeypatch.setattr("app.modules.ai.generation.create_adapter", adapter)
    service = GenerationService(sessions, evidence=prepared.evidence)
    req = request()

    result = service.generate(actor, actor.user_id, req)
    assert result.estado == "PUBLICADA" and result.versao_publicada_id, result.motivo
    assert result.triagem and result.triagem.geracao_permitida
    assert result.houve_troca_modelo and result.modelo == gemini.model
    assert {(c.etapa, c.tentativa, c.provedor) for c in result.consumo} == {
        ("TRIAGEM", 1, "groq"),
        ("GERACAO", 1, "groq"),
        ("GERACAO", 2, "gemini"),
    }
    assert sum(c.chamadas_fisicas for c in result.consumo) == 3
    assert service.generate(actor, actor.user_id, req) == result
    assert len(groq_double.calls) == len(gemini_double.calls) == 1
    with sessions.begin() as session:
        assert session.scalar(select(func.count()).select_from(WorkoutVersion)) == 1


@pytest.mark.integration
def test_groq_budget_preserves_ficha_capacity(
    sessions: sessionmaker[Session], authorized_chat: tuple[Actor, Contexts, Sources]
) -> None:
    actor, context, evidence = authorized_chat
    timestamp = datetime(2026, 12, 4, 15, 0, tzinfo=UTC)
    state = PostgresState(sessions, now=lambda: timestamp)

    class LowBudget(Model):
        def complete(
            self,
            messages: list[dict[str, str]],
            stage: Stage,
            output_tokens: int,
            timeout: float,
            on_dispatch: Callable[[], None],
        ) -> Completion:
            result = super().complete(
                messages, stage, output_tokens, timeout, on_dispatch
            )
            return Completion(
                content=result.content,
                quota=ProviderQuotaInfo(
                    tokens_minuto_restantes=2500, renova_tokens_segundos=20
                ),
            )

    gateway = LowBudget([chat(evidence)])
    service = Orchestrator(
        context, evidence, gateway, state, config=Config.load("principal")
    )
    result: RunResult = service.execute(actor, actor.user_id, request("DUVIDA"))
    assert result.estado == "RESPOSTA_PRONTA"
    result = service.execute(actor, actor.user_id, request("DUVIDA"))
    assert result.motivo == "COTA_RESERVADA_PARA_FICHA" and gateway.calls == ["CHAT"]
    assert state.quota_block("groq", "TRIAGEM") is None
    timestamp += timedelta(seconds=21)
    assert state.quota_block("groq", "CHAT") is None
