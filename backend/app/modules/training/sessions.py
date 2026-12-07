from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Select, func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.events.contracts import AuditEvent
from app.modules.audit.service import audit_matches, record_audit
from app.modules.identity.service import utc_now
from app.modules.training.publication import _read_access
from app.modules.training.session_models import (
    SessionExercise,
    SessionExerciseRevision,
    TrainingSession,
)
from app.modules.training.session_schemas import (
    SaveSessionExercise,
    SessionDetail,
    SessionExerciseView,
    SessionHistory,
    SessionSummary,
    StartSession,
)
from app.modules.training.workout_models import WorkoutDay, WorkoutVersion
from app.modules.training.workouts import WorkoutError
from app.policies.access import Actor

RECORD_ACTION = "workout.session_exercise_saved"
RECORD_REASON = "actual_values"


def _summary(row: TrainingSession, version: WorkoutVersion) -> SessionSummary:
    return SessionSummary(
        id=row.id,
        versao_id=row.versao_id,
        versao_numero=version.numero,
        origem="IA" if version.origem == "IA" else "MANUAL",
        dia_ordem=row.dia_ordem,
        dia_titulo=row.dia_titulo,
        iniciada_em=row.iniciada_em,
    )


def _view(
    item: SessionExercise, revision: SessionExerciseRevision | None
) -> SessionExerciseView:
    return SessionExerciseView(
        ordem=item.ordem,
        exercicio_nome=item.exercicio_nome,
        revisao=revision.revisao if revision else 0,
        carga_kg=format(revision.carga_kg, ".2f")
        if revision and revision.carga_kg is not None
        else None,
        repeticoes=revision.repeticoes if revision else None,
        feito=revision.feito if revision else False,
    )


def _session_query(client_id: UUID) -> Select[TrainingSession, WorkoutVersion]:
    return (
        select(TrainingSession, WorkoutVersion)
        .join(WorkoutVersion, WorkoutVersion.id == TrainingSession.versao_id)
        .where(TrainingSession.cliente_id == client_id)
    )


def _find(
    db: Session, client_id: UUID, session_id: UUID
) -> tuple[TrainingSession, WorkoutVersion]:
    row = db.execute(
        _session_query(client_id).where(TrainingSession.id == session_id)
    ).one_or_none()
    if row is None:
        raise WorkoutError(404)
    training_session, version = row
    return training_session, version


def _latest(
    item_id: UUID | InstrumentedAttribute[UUID],
) -> Select[SessionExerciseRevision]:
    return (
        select(SessionExerciseRevision)
        .where(SessionExerciseRevision.item_id == item_id)
        .order_by(SessionExerciseRevision.revisao.desc())
        .limit(1)
    )


def _detail(
    db: Session, row: TrainingSession, version: WorkoutVersion
) -> SessionDetail:
    latest_id = (
        _latest(SessionExercise.id)
        .with_only_columns(SessionExerciseRevision.id)
        .correlate(SessionExercise)
        .scalar_subquery()
    )
    items = db.execute(
        select(SessionExercise, SessionExerciseRevision)
        .outerjoin(SessionExerciseRevision, SessionExerciseRevision.id == latest_id)
        .where(SessionExercise.sessao_id == row.id)
        .order_by(SessionExercise.ordem)
    )
    return SessionDetail(
        **_summary(row, version).model_dump(),
        itens=[_view(item, revision) for item, revision in items],
    )


def session_history(
    db: Session, actor: Actor, client_id: UUID, page: int, limit: int
) -> SessionHistory:
    _read_access(db, actor, client_id)
    total = db.scalar(
        select(func.count())
        .select_from(TrainingSession)
        .where(TrainingSession.cliente_id == client_id)
    )
    rows = db.execute(
        _session_query(client_id)
        .order_by(TrainingSession.iniciada_em.desc(), TrainingSession.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )
    return SessionHistory(
        itens=[_summary(row, version) for row, version in rows],
        pagina=page,
        limite=limit,
        total=total or 0,
    )


def read_session(
    db: Session, actor: Actor, client_id: UUID, session_id: UUID
) -> SessionDetail:
    _read_access(db, actor, client_id)
    return _detail(db, *_find(db, client_id, session_id))


def start_session(
    db: Session, actor: Actor, client_id: UUID, data: StartSession, correlation: UUID
) -> SessionDetail:
    _read_access(db, actor, client_id)
    replay = db.execute(
        _session_query(client_id).where(
            TrainingSession.solicitacao_id == data.solicitacao_id
        )
    ).one_or_none()
    if replay is not None:
        row, replay_version = replay
        if (row.versao_id, row.dia_ordem, row.iniciada_por) != (
            data.versao_id,
            data.dia_ordem,
            actor.user_id,
        ):
            raise WorkoutError(409)
        return _detail(db, row, replay_version)

    version = db.scalar(
        select(WorkoutVersion)
        .where(
            WorkoutVersion.id == data.versao_id, WorkoutVersion.cliente_id == client_id
        )
        .with_for_update()
    )
    if version is None or version.estado_publicacao not in ("PUBLICADO", "SUBSTITUIDO"):
        raise WorkoutError(404)
    day = db.scalar(
        select(WorkoutDay).where(
            WorkoutDay.versao_id == version.id, WorkoutDay.ordem == data.dia_ordem
        )
    )
    if day is None or not day.itens:
        raise WorkoutError(404)

    now = utc_now()
    row = TrainingSession(
        id=uuid4(),
        cliente_id=client_id,
        versao_id=version.id,
        solicitacao_id=data.solicitacao_id,
        dia_ordem=day.ordem,
        dia_titulo=day.titulo,
        iniciada_por=actor.user_id,
        iniciada_em=now,
    )
    db.add(row)
    db.flush()
    db.add_all(
        SessionExercise(
            id=uuid4(),
            sessao_id=row.id,
            ordem=item.ordem,
            exercicio_nome=str(item.exercicio_snapshot["nome"]),
        )
        for item in day.itens
    )
    record_audit(
        db,
        AuditEvent(
            id=uuid4(),
            actor_id=actor.user_id,
            action="workout.session_started",
            resource_type="sessao_treino",
            resource_id=row.id,
            correlation_id=correlation,
            occurred_at=now,
        ),
    )
    db.flush()
    return _detail(db, row, version)


def save_exercise(
    db: Session,
    actor: Actor,
    client_id: UUID,
    session_id: UUID,
    position: int,
    data: SaveSessionExercise,
    correlation: UUID,
) -> SessionExerciseView:
    _read_access(db, actor, client_id)
    item = db.scalar(
        select(SessionExercise)
        .join(TrainingSession, TrainingSession.id == SessionExercise.sessao_id)
        .where(
            TrainingSession.cliente_id == client_id,
            TrainingSession.id == session_id,
            SessionExercise.ordem == position,
        )
        .with_for_update(of=SessionExercise)
    )
    if item is None:
        raise WorkoutError(404)
    latest = db.scalar(_latest(item.id))
    load = Decimal(data.carga_kg) if data.carga_kg is not None else None
    replay = db.scalar(
        select(SessionExerciseRevision).where(
            SessionExerciseRevision.item_id == item.id,
            SessionExerciseRevision.solicitacao_id == data.solicitacao_id,
        )
    )
    if replay is not None:
        if (replay.revisao, replay.carga_kg, replay.repeticoes, replay.feito) != (
            data.revisao + 1,
            load,
            data.repeticoes,
            data.feito,
        ) or not audit_matches(
            db,
            replay.id,
            action=RECORD_ACTION,
            actor_id=actor.user_id,
            resource_id=item.id,
            reason_code=RECORD_REASON,
        ):
            raise WorkoutError(409)
        return _view(item, latest)

    if data.revisao != (latest.revisao if latest else 0):
        raise WorkoutError(409)
    revision = SessionExerciseRevision(
        id=uuid4(),
        item_id=item.id,
        solicitacao_id=data.solicitacao_id,
        revisao=data.revisao + 1,
        carga_kg=load,
        repeticoes=data.repeticoes,
        feito=data.feito,
    )
    db.add(revision)
    record_audit(
        db,
        AuditEvent(
            id=revision.id,
            actor_id=actor.user_id,
            action=RECORD_ACTION,
            resource_type="item_sessao_treino",
            resource_id=item.id,
            reason_code=RECORD_REASON,
            correlation_id=correlation,
            occurred_at=utc_now(),
        ),
    )
    return _view(item, revision)
