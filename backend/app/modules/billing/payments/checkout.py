from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.contracts.time import UtcTimestamp, academy_date
from app.events.contracts import AuditEvent
from app.modules.audit.service import record_audit
from app.modules.billing.charges.schemas import Page
from app.modules.billing.money import Amount
from app.modules.billing.payments.models import Payment
from app.modules.billing.payments.service import PaymentError
from app.modules.memberships.service import active_plan_offer
from app.modules.people.membership_directory import MembershipDirectory

SimulationState = Literal["CONFIRMADO", "PENDENTE", "RECUSADO"]
_ORIGIN = "SIMULACAO"


class RegisterPlanPayment(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    solicitacao_id: UUID
    plano_id: UUID
    valor: Amount
    pago_em: date

    @field_validator("valor")
    @classmethod
    def positive_value(cls, value: str) -> str:
        if Decimal(value) <= 0:
            raise ValueError("Informe um valor positivo.")
        return value


class SimulatedReceipt(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    plano_id: UUID
    plano_nome_snapshot: str
    valor: Decimal
    estado: SimulationState
    simulado_em: UtcTimestamp
    confirmado_em: UtcTimestamp | None
    pago_em: date | None
    simulado: Literal[True] = True


class AttendantPlanReceipt(SimulatedReceipt):
    cliente_id: UUID
    registrado_por_id: UUID


def own_purchase(db: Session, client_id: UUID, purchase_id: UUID) -> SimulatedReceipt:
    row = db.scalar(
        select(Payment).where(
            Payment.cliente_id == client_id,
            Payment.origem == _ORIGIN,
            Payment.id == purchase_id,
        )
    )
    if row is None:
        raise PaymentError(404)
    return SimulatedReceipt.model_validate(row)


def purchase_history(
    db: Session, client_id: UUID, *, page: int, limit: int
) -> Page[SimulatedReceipt]:
    own = (Payment.cliente_id == client_id, Payment.origem == _ORIGIN)
    total = db.scalar(select(func.count()).select_from(Payment).where(*own)) or 0
    rows = db.scalars(
        select(Payment)
        .where(*own)
        .order_by(Payment.simulado_em.desc(), Payment.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )
    return Page(
        itens=[SimulatedReceipt.model_validate(row) for row in rows],
        pagina=page,
        limite=limit,
        total=total,
    )


def _replay(
    row: Payment, client_id: UUID, data: RegisterPlanPayment, actor_id: UUID
) -> tuple[AttendantPlanReceipt, bool]:
    if (
        row.origem != _ORIGIN
        or row.cliente_id != client_id
        or row.plano_id != data.plano_id
        or row.registrado_por_id != actor_id
        or row.estado != "CONFIRMADO"
        or row.pago_em != data.pago_em
        or row.valor != Decimal(data.valor)
    ):
        raise PaymentError(409)
    return AttendantPlanReceipt.model_validate(row), False


def register_plan_payment(
    db: Session,
    client_id: UUID,
    data: RegisterPlanPayment,
    *,
    actor_id: UUID,
    correlation: UUID,
    now: datetime,
) -> tuple[AttendantPlanReceipt, bool]:
    directory = MembershipDirectory(db)
    directory.lock_people(client_id, actor_id)
    if not directory.attendant_is_active(actor_id):
        raise PaymentError(403)
    if not directory.client_exists(client_id):
        raise PaymentError(404)
    existing = db.get(Payment, data.solicitacao_id)
    if existing is not None:
        return _replay(existing, client_id, data, actor_id)
    if not directory.client_is_eligible(client_id):
        raise PaymentError(409)
    if data.pago_em > academy_date(now):
        raise PaymentError(422)
    offer = active_plan_offer(db, data.plano_id)
    if offer is None:
        raise PaymentError(409)
    row = db.scalar(
        insert(Payment)
        .values(
            id=data.solicitacao_id,
            origem=_ORIGIN,
            cliente_id=client_id,
            plano_id=data.plano_id,
            plano_nome_snapshot=offer.nome,
            valor=Decimal(data.valor),
            estado="CONFIRMADO",
            simulado_em=now,
            confirmado_em=now,
            pago_em=data.pago_em,
            registrado_por_id=actor_id,
        )
        .on_conflict_do_nothing(index_elements=[Payment.id])
        .returning(Payment)
    )
    if row is None:
        return _replay(
            db.get_one(Payment, data.solicitacao_id), client_id, data, actor_id
        )
    record_audit(
        db,
        AuditEvent(
            id=uuid4(),
            actor_id=actor_id,
            correlation_id=correlation,
            action="pagamento.plano_registrado",
            resource_type="pagamento",
            resource_id=row.id,
            occurred_at=now,
        ),
    )
    return AttendantPlanReceipt.model_validate(row), True
