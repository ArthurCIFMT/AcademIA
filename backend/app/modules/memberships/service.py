from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import ColumnElement, Select, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.contracts.time import academy_date
from app.events.contracts import AuditEvent
from app.modules.access.biometrics.service import has_confirmed_reference
from app.modules.audit.service import audit_matches, record_audit
from app.modules.memberships.models import Membership, Plan
from app.modules.memberships.schemas import (
    AccessLimits,
    CorrectMembership,
    CreateMembership,
    CreatePlan,
    MembershipHistory,
    MembershipPage,
    MembershipSituation,
    MembershipView,
    PlanFields,
    PlanView,
    UpdatePlan,
)
from app.modules.people.membership_directory import MembershipDirectory


class MembershipError(Exception):
    def __init__(self, status: int) -> None:
        self.status = status


class ReferenceRequired(Exception):
    """A matrícula ainda não pode ser efetivada para este cliente."""


@dataclass(frozen=True)
class ValidMembership:
    id: UUID
    modalidade: str
    limites: AccessLimits


def membership_situation(
    *, start: date, end: date, closed: bool, on: date
) -> MembershipSituation:
    if closed:
        return "ENCERRADA"
    if on < start:
        return "FUTURA"
    if on > end:
        return "VENCIDA"
    return "VIGENTE"


def membership_belongs_to_client(
    db: Session, membership_id: UUID, client_id: UUID
) -> bool:
    return bool(
        db.scalar(
            select(
                select(Membership.id)
                .where(
                    Membership.id == membership_id,
                    Membership.cliente_id == client_id,
                )
                .exists()
            )
        )
    )


def _valid_period(day: date) -> tuple[ColumnElement[bool], ...]:
    return (
        Membership.estado == "ATIVA",
        Membership.inicio <= day,
        Membership.fim >= day,
    )


def enrolled_client_count(db: Session, *, at: datetime) -> int:
    """Clientes distintos com matrícula vigente no dia civil da academia."""
    return (
        db.scalar(
            select(func.count(Membership.cliente_id.distinct())).where(
                *_valid_period(academy_date(at))
            )
        )
        or 0
    )


def valid_membership(
    db: Session, client_id: UUID, *, at: datetime
) -> ValidMembership | None:
    """Porta de validade do MOD-08 para o acesso; não autoriza a passagem."""
    row = db.scalars(
        select(Membership).where(
            Membership.cliente_id == client_id,
            *_valid_period(academy_date(at)),
        )
    ).one_or_none()
    if row is None:
        return None
    return ValidMembership(
        row.id,
        row.modalidade_contratada,
        AccessLimits.model_validate(row.limites_snapshot),
    )


def _plan_values(data: PlanFields) -> dict[str, str | int | bool | Decimal | None]:
    return {
        "nome": data.nome,
        "modalidade": data.modalidade,
        "duracao_dias": data.duracao_dias,
        "limite_acessos": data.limite_acessos,
        "janela_limite": "DIA_CIVIL" if data.limite_acessos is not None else None,
        "ativo": data.ativo,
    }


def _page[T](
    db: Session, query: Select[T], page: int, limit: int
) -> tuple[list[T], int]:
    total = db.scalar(select(func.count()).select_from(query.order_by(None).subquery()))
    items = db.scalars(query.offset((page - 1) * limit).limit(limit))
    return list(items), total or 0


def list_plans(
    db: Session, *, active_only: bool, page: int, limit: int, priced_only: bool = False
) -> MembershipPage[PlanView]:
    query = select(Plan).order_by(Plan.nome, Plan.id)
    if active_only:
        query = query.where(Plan.ativo.is_(True))
    if priced_only:
        query = query.where(Plan.preco_base.is_not(None))
    items, total = _page(db, query, page, limit)
    return MembershipPage(
        itens=[PlanView.model_validate(item) for item in items],
        pagina=page,
        limite=limit,
        total=total,
    )


@dataclass(frozen=True)
class OfferedPlan:
    nome: str
    preco: Decimal


def active_plan_offer(db: Session, plan_id: UUID) -> OfferedPlan | None:
    offer = db.execute(
        select(Plan.nome, Plan.preco_base)
        .where(Plan.id == plan_id, Plan.ativo.is_(True))
        .with_for_update(read=True)
    ).one_or_none()
    if offer is None or offer.preco_base is None:
        return None
    return OfferedPlan(offer.nome, offer.preco_base)


def _audit(
    db: Session,
    actor_id: UUID,
    resource_id: UUID,
    correlation: UUID,
    resource_type: str,
    action: str,
) -> None:
    record_audit(
        db,
        AuditEvent(
            id=uuid4(),
            actor_id=actor_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            correlation_id=correlation,
            occurred_at=datetime.now(UTC),
        ),
    )


def create_plan(
    db: Session, data: CreatePlan, *, actor_id: UUID, correlation: UUID
) -> PlanView:
    values = _plan_values(data)
    values["preco_base"] = (
        Decimal(data.preco_base) if data.preco_base is not None else None
    )
    row = db.scalar(
        insert(Plan)
        .values(id=data.solicitacao_id, revision=1, **values)
        .on_conflict_do_nothing(index_elements=[Plan.id])
        .returning(Plan)
    )
    if row is None:
        existing = db.get_one(Plan, data.solicitacao_id)
        if any(getattr(existing, key) != value for key, value in values.items()):
            raise MembershipError(409)
        return PlanView.model_validate(existing)
    _audit(db, actor_id, row.id, correlation, "plano", "plano.criado")
    return PlanView.model_validate(row)


def update_plan(
    db: Session, plan_id: UUID, data: UpdatePlan, *, actor_id: UUID, correlation: UUID
) -> PlanView:
    row = db.get(Plan, plan_id, with_for_update=True)
    if row is None:
        raise MembershipError(404)
    if row.revision != data.revisao:
        raise MembershipError(409)
    values = _plan_values(data)
    if "preco_base" in data.model_fields_set:
        values["preco_base"] = (
            Decimal(data.preco_base) if data.preco_base is not None else None
        )
    if any(getattr(row, key) != value for key, value in values.items()):
        for key, value in values.items():
            setattr(row, key, value)
        row.revision += 1
        _audit(db, actor_id, row.id, correlation, "plano", "plano.atualizado")
    return PlanView.model_validate(row)


def _membership_view(
    row: Membership, today: date, plan_name: str | None
) -> MembershipView:
    return MembershipView(
        id=row.id,
        cliente_id=row.cliente_id,
        plano_id=row.plano_id,
        plano_nome=plan_name,
        atendente_id=row.atendente_id,
        inicio=row.inicio,
        fim=row.fim,
        estado=row.estado,
        situacao=membership_situation(
            start=row.inicio, end=row.fim, closed=row.estado == "ENCERRADA", on=today
        ),
        modalidade_contratada=row.modalidade_contratada,
        limites_snapshot=AccessLimits.model_validate(row.limites_snapshot),
    )


def _latest_active_end(db: Session, client_id: UUID) -> date | None:
    result = db.scalar(
        select(func.max(Membership.fim)).where(
            Membership.cliente_id == client_id,
            Membership.estado == "ATIVA",
        )
    )
    return result if isinstance(result, date) else None


def _plan_name(db: Session, plan_id: UUID) -> str | None:
    return db.scalar(select(Plan.nome).where(Plan.id == plan_id))


def _end_date(start: date, duration: int) -> date:
    try:
        return start + timedelta(days=duration - 1)
    except OverflowError:
        raise MembershipError(422) from None


def list_memberships(
    db: Session, client_id: UUID, *, now: datetime, page: int, limit: int
) -> MembershipHistory:
    if not MembershipDirectory(db).client_exists(client_id):
        raise MembershipError(404)
    query = (
        select(Membership)
        .where(Membership.cliente_id == client_id)
        .order_by(Membership.inicio.desc(), Membership.id)
    )
    items, total = _page(db, query, page, limit)
    today = academy_date(now)
    plan_ids = {item.plano_id for item in items}
    names = {
        plan_id: name
        for plan_id, name in db.execute(
            select(Plan.id, Plan.nome).where(Plan.id.in_(plan_ids))
        )
    }
    return MembershipHistory(
        itens=[
            _membership_view(item, today, names.get(item.plano_id)) for item in items
        ],
        pagina=page,
        limite=limit,
        total=total,
        ultimo_fim=_latest_active_end(db, client_id),
    )


def enroll(
    db: Session,
    client_id: UUID,
    data: CreateMembership,
    *,
    attendant_id: UUID,
    correlation: UUID,
    now: datetime,
) -> MembershipView:
    directory = MembershipDirectory(db)
    directory.lock_people(client_id, attendant_id)
    if not directory.attendant_is_active(attendant_id):
        raise MembershipError(403)
    if not directory.client_exists(client_id):
        raise MembershipError(404)

    today = academy_date(now)
    existing = db.get(Membership, data.solicitacao_id)
    if existing is not None:
        if (
            existing.cliente_id != client_id
            or existing.atendente_id != attendant_id
            or existing.plano_id != data.plano_id
            or existing.inicio != data.inicio
        ):
            raise MembershipError(409)
        return _membership_view(existing, today, _plan_name(db, existing.plano_id))

    if not directory.client_is_eligible(client_id):
        raise MembershipError(409)
    if not has_confirmed_reference(db, client_id):
        raise ReferenceRequired
    plan = db.get(Plan, data.plano_id, with_for_update={"read": True})
    if plan is None:
        raise MembershipError(404)
    if not plan.ativo:
        raise MembershipError(409)
    if plan.revision != data.plano_revisao:
        raise MembershipError(409)

    latest_end = _latest_active_end(db, client_id)
    if latest_end is not None and data.inicio <= latest_end:
        raise MembershipError(409)
    end = _end_date(data.inicio, plan.duracao_dias)

    row = db.scalar(
        insert(Membership)
        .values(
            id=data.solicitacao_id,
            cliente_id=client_id,
            plano_id=plan.id,
            atendente_id=attendant_id,
            inicio=data.inicio,
            fim=end,
            estado="ATIVA",
            modalidade_contratada=plan.modalidade,
            limites_snapshot={
                "limite_acessos": plan.limite_acessos,
                "janela_limite": plan.janela_limite,
            },
        )
        .on_conflict_do_nothing(index_elements=[Membership.id])
        .returning(Membership)
    )
    if row is None:
        raise MembershipError(409)
    action = "matricula.criada" if latest_end is None else "matricula.renovada"
    _audit(db, attendant_id, row.id, correlation, "matricula", action)
    return _membership_view(row, today, plan.nome)


def correct_membership(
    db: Session,
    client_id: UUID,
    original_id: UUID,
    data: CorrectMembership,
    *,
    attendant_id: UUID,
    correlation: UUID,
    now: datetime,
) -> MembershipView:
    directory = MembershipDirectory(db)
    directory.lock_people(client_id, attendant_id)
    if not directory.attendant_is_active(attendant_id):
        raise MembershipError(403)
    original = db.get(Membership, original_id, with_for_update=True)
    if original is None or original.cliente_id != client_id:
        raise MembershipError(404)
    today = academy_date(now)
    event_id = uuid5(
        NAMESPACE_URL, f"academia:matricula:correcao:{data.solicitacao_id}"
    )
    action = "matricula.corrigida"
    target_plan = data.plano_id or original.plano_id
    existing = db.get(Membership, data.solicitacao_id)
    if existing is not None:
        if (
            existing.cliente_id != client_id
            or existing.plano_id != target_plan
            or existing.inicio != data.inicio
            or not audit_matches(
                db,
                event_id,
                action=action,
                actor_id=attendant_id,
                resource_id=original_id,
                reason_code=data.motivo,
            )
        ):
            raise MembershipError(409)
        return _membership_view(existing, today, _plan_name(db, target_plan))
    if original.estado != "ATIVA":
        raise MembershipError(409)
    if target_plan == original.plano_id and data.inicio == original.inicio:
        raise MembershipError(422)

    duration = (original.fim - original.inicio).days + 1
    modality = original.modalidade_contratada
    limits = original.limites_snapshot
    if target_plan != original.plano_id:
        plan = db.get(Plan, target_plan, with_for_update={"read": True})
        if plan is None or not plan.ativo or plan.revision != data.plano_revisao:
            raise MembershipError(409)
        duration = plan.duracao_dias
        modality = plan.modalidade
        limits = {
            "limite_acessos": plan.limite_acessos,
            "janela_limite": plan.janela_limite,
        }
    end = _end_date(data.inicio, duration)
    if end >= today:
        if original.fim < today or not directory.client_is_eligible(client_id):
            raise MembershipError(409)
        if not has_confirmed_reference(db, client_id):
            raise ReferenceRequired
    conflict = db.scalar(
        select(
            select(Membership.id)
            .where(
                Membership.cliente_id == client_id,
                Membership.estado == "ATIVA",
                Membership.id != original_id,
                Membership.inicio <= end,
                Membership.fim >= data.inicio,
            )
            .exists()
        )
    )
    if conflict:
        raise MembershipError(409)
    row = db.scalar(
        insert(Membership)
        .values(
            id=data.solicitacao_id,
            cliente_id=client_id,
            plano_id=target_plan,
            atendente_id=attendant_id,
            inicio=data.inicio,
            fim=end,
            estado="ATIVA",
            modalidade_contratada=modality,
            limites_snapshot=limits,
        )
        .on_conflict_do_nothing(index_elements=[Membership.id])
        .returning(Membership)
    )
    if row is None:
        raise MembershipError(409)
    original.estado = "ENCERRADA"
    record_audit(
        db,
        AuditEvent(
            id=event_id,
            actor_id=attendant_id,
            correlation_id=correlation,
            action=action,
            resource_type="matricula",
            resource_id=original_id,
            reason_code=data.motivo,
            occurred_at=now,
        ),
    )
    return _membership_view(row, today, _plan_name(db, target_plan))
