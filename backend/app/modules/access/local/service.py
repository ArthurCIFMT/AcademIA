from datetime import datetime, timedelta
from hashlib import sha256
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.contracts.time import UtcTimestamp
from app.events.contracts import AuditEvent
from app.modules.access.attendance.service import (
    LEGACY_ORIGIN,
    LOCAL_ORIGIN,
    PASSAGE_TYPE,
    current_occupancy,
    lock_passages,
)
from app.modules.access.authorization.contracts import DecisionReason
from app.modules.access.authorization.service import AccessError, entry_usage, evaluate
from app.modules.access.events.contracts import Direction, IdentificationStatus
from app.modules.access.events.models import AccessEvent
from app.modules.access.integrations.turnstile.contracts import AccessSettings
from app.modules.audit.service import record_audit
from app.modules.identity.models import Role
from app.modules.identity.roles import effective_roles
from app.modules.memberships.service import valid_membership
from app.modules.people.assignment_directory import AssignmentDirectory
from app.modules.people.membership_directory import MembershipDirectory

LocalReason = (
    DecisionReason
    | IdentificationStatus
    | Literal["INTERVALO_12_HORAS", "LOTACAO_ZERO"]
)


class LocalOperation(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    evento_id: UUID


class LocalReceipt(BaseModel):
    schema_version: Literal[1] = 1
    resultado: LocalReason
    total_presentes: int = Field(ge=0)
    passagem_id: UUID | None = None
    cliente_nome: str | None = None
    falha_id: UUID | None = None
    proxima_entrada_em: UtcTimestamp | None = None


def next_entry(last: datetime | None, now: datetime) -> datetime | None:
    if last is None:
        return None
    deadline = last + timedelta(hours=12)
    return deadline if now < deadline else None


def _previous(db: Session, key: UUID, fingerprint: str) -> AccessEvent | None:
    row = db.scalar(
        select(AccessEvent).where(
            AccessEvent.origem == LOCAL_ORIGIN, AccessEvent.event_id_externo == str(key)
        )
    )
    if row is not None and row.payload_hash != fingerprint:
        raise AccessError(409)
    return row


def _record(
    db: Session,
    *,
    key: UUID,
    fingerprint: str,
    client_id: UUID | None,
    direction: Direction,
    now: datetime,
    actor_id: UUID,
    correlation: UUID,
) -> AccessEvent:
    row = AccessEvent(
        id=uuid4(),
        origem=LOCAL_ORIGIN,
        event_id_externo=str(key),
        cliente_id=client_id,
        tipo=PASSAGE_TYPE,
        ocorrido_em=now,
        payload_hash=fingerprint,
        direcao=direction,
    )
    db.add(row)
    db.flush()
    record_audit(
        db,
        AuditEvent(
            id=uuid4(),
            actor_id=actor_id,
            resource_type="evento_acesso",
            action="acesso.entrada_local"
            if direction == "ENTRADA"
            else "acesso.saida_local",
            resource_id=row.id,
            correlation_id=correlation,
            occurred_at=now,
        ),
    )
    return row


def enter(
    db: Session,
    identification: AccessEvent,
    key: UUID,
    *,
    actor_id: UUID,
    correlation: UUID,
    settings: AccessSettings,
    now: datetime,
) -> tuple[LocalReceipt, bool]:
    client_id = identification.cliente_id
    fingerprint = sha256(f"{actor_id}:entrada:{identification.id}".encode()).hexdigest()
    lock_passages(db)
    directory = MembershipDirectory(db)
    if client_id is None:
        raise AccessError(409)
    directory.lock_people(client_id, actor_id)
    if not directory.attendant_is_active(actor_id):
        raise AccessError(403)
    person = AssignmentDirectory(db).clients([client_id]).get(client_id)
    name = person.nome if person else None
    existing = _previous(db, key, fingerprint)
    if existing is not None:
        return LocalReceipt(
            resultado="ENTRADA_PERMITIDA",
            passagem_id=existing.id,
            total_presentes=current_occupancy(db),
            cliente_nome=name,
        ), False

    enabled = Role.CLIENTE in effective_roles(db, client_id)
    membership = valid_membership(db, client_id, at=now) if enabled else None
    usage = (
        entry_usage(db, client_id, now, include_pending=False)
        if (membership is not None and membership.limites.limite_acessos is not None)
        else 0
    )
    reason = evaluate(
        recognized=identification.direcao == "ENTRADA"
        and identification.resultado_identificacao == "IDENTIFICADO",
        recent=timedelta()
        <= now - identification.ocorrido_em
        <= timedelta(seconds=settings.access_identification_max_age_seconds),
        is_exit=False,
        enabled=enabled,
        membership=membership,
        point=settings.access_modalidade_ponto,
        used=usage,
    )
    if reason not in ("ENTRADA_PERMITIDA", "LIMITE_DIARIO"):
        return LocalReceipt(
            resultado=reason,
            total_presentes=current_occupancy(db),
            cliente_nome=name,
        ), False

    last = db.scalar(
        select(func.max(AccessEvent.ocorrido_em)).where(
            AccessEvent.cliente_id == client_id,
            AccessEvent.direcao == "ENTRADA",
            AccessEvent.tipo == PASSAGE_TYPE,
            AccessEvent.origem.in_((LOCAL_ORIGIN, LEGACY_ORIGIN)),
        )
    )
    deadline = next_entry(last if isinstance(last, datetime) else None, now)
    if deadline is not None:
        return LocalReceipt(
            resultado="INTERVALO_12_HORAS",
            total_presentes=current_occupancy(db),
            cliente_nome=name,
            proxima_entrada_em=deadline,
        ), False

    if reason == "LIMITE_DIARIO":
        return LocalReceipt(
            resultado=reason, total_presentes=current_occupancy(db), cliente_nome=name
        ), False

    row = _record(
        db,
        key=key,
        fingerprint=fingerprint,
        client_id=client_id,
        direction="ENTRADA",
        now=now,
        actor_id=actor_id,
        correlation=correlation,
    )
    return LocalReceipt(
        resultado="ENTRADA_PERMITIDA",
        passagem_id=row.id,
        total_presentes=current_occupancy(db),
        cliente_nome=name,
    ), True


def exit_anonymously(
    db: Session,
    key: UUID,
    *,
    actor_id: UUID,
    correlation: UUID,
    now: datetime,
) -> tuple[LocalReceipt, bool]:
    fingerprint = sha256(f"{actor_id}:saida".encode()).hexdigest()
    lock_passages(db)
    directory = MembershipDirectory(db)
    directory.lock_people(actor_id, actor_id)
    if not directory.attendant_is_active(actor_id):
        raise AccessError(403)
    total = current_occupancy(db)
    existing = _previous(db, key, fingerprint)
    if existing is not None:
        return LocalReceipt(
            resultado="SAIDA_PERMITIDA",
            total_presentes=total,
            passagem_id=existing.id,
        ), False
    if total == 0:
        return LocalReceipt(resultado="LOTACAO_ZERO", total_presentes=0), False
    row = _record(
        db,
        key=key,
        fingerprint=fingerprint,
        client_id=None,
        direction="SAIDA",
        now=now,
        actor_id=actor_id,
        correlation=correlation,
    )
    return LocalReceipt(
        resultado="SAIDA_PERMITIDA",
        total_presentes=total - 1,
        passagem_id=row.id,
    ), True
