from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import httpx
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, func, inspect, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateSchema, DropSchema

from app.database.base import Base
from app.database.connection import (
    check_database,
    create_database_engine,
    create_session_factory,
)
from app.main import create_app
from app.modules.audit.models import AuditRecord
from app.modules.identity.models import Role
from app.modules.identity.settings import AuthSettings
from app.modules.training.models import Exercise
from app.modules.training.publication import record_opinion
from app.modules.training.session_models import SessionExerciseRevision, TrainingSession
from app.modules.training.session_schemas import SaveSessionExercise, StartSession
from app.modules.training.sessions import read_session, save_exercise, start_session
from app.modules.training.workouts import WorkoutError
from app.policies.access import Actor
from tests.training.test_catalog import (
    _BODYWEIGHT,
    _ORIGIN,
    draft_and_publish,
    login,
    opinion_input,
    workout_people,
)
from tests.training.test_catalog import anyio_backend as anyio_backend
from tests.training.test_catalog import migration as migration
from tests.training.test_catalog import sessions as sessions


def values(**changes: object) -> SaveSessionExercise:
    return SaveSessionExercise.model_validate(
        {
            "solicitacao_id": uuid4(),
            "revisao": 0,
            "carga_kg": "0.00",
            "repeticoes": None,
            "feito": True,
            **changes,
        }
    )


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("carga_kg", "-1"),
        ("carga_kg", "1000000"),
        ("carga_kg", "0.001"),
        ("carga_kg", "NaN"),
        ("carga_kg", "Infinity"),
        ("carga_kg", 10),
        ("repeticoes", -1),
        ("repeticoes", 0),
        ("repeticoes", 3.5),
        ("repeticoes", 10001),
        ("repeticoes", True),
        ("feito", 1),
    ],
)
def test_session_limits(field: str, invalid: object) -> None:
    with pytest.raises(ValueError):
        values(**{field: invalid})


def test_optional_and_maximal_fields() -> None:
    assert values(carga_kg=None).carga_kg is None
    assert values(carga_kg="999999.99", repeticoes=10000).repeticoes == 10000
    assert values().carga_kg == "0.00"


@pytest.mark.database
def test_session_migration_roundtrip(migration: tuple[Connection, Config]) -> None:
    connection, config = migration
    command.upgrade(config, "0031")
    assert not inspect(connection).has_table("sessao_treino", schema="academia")
    command.upgrade(config, "0032")
    command.check(config)
    command.downgrade(config, "0031")
    assert not inspect(connection).has_table("item_sessao_treino", schema="academia")
    assert inspect(connection).has_table("item_ficha", schema="academia")
    command.upgrade(config, "0032")
    command.check(config)


@pytest.mark.integration
@pytest.mark.anyio
async def test_session_http_isolation_replay_and_history(
    sessions: sessionmaker[Session],
) -> None:
    actors, coach, snapshot = workout_people(sessions)
    client = actors[Role.CLIENTE]
    with sessions.begin() as db:
        published = draft_and_publish(db, coach, client, snapshot)
    app = create_app(
        identity_sessions=sessions, auth_settings=AuthSettings(origin=_ORIGIN)
    )
    transport = httpx.ASGITransport(app=app)

    def browser() -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=transport, base_url=_ORIGIN, headers={"Origin": _ORIGIN}
        )

    root = f"/api/v1/treinos/clientes/{client}"
    base = root + "/sessoes"
    async with browser() as own, browser() as trainer, browser() as admin:
        assert (await own.get(base)).status_code == 401
        own_csrf = await login(own, Role.CLIENTE)
        coach_csrf = await login(trainer, Role.INSTRUTOR)
        await login(admin, Role.ADMINISTRADOR)

        body = StartSession(
            solicitacao_id=uuid4(), versao_id=published.ficha.id, dia_ordem=1
        ).model_dump(mode="json")
        assert (await own.post(base, json=body)).status_code == 403
        assert (
            await own.post(base, headers=own_csrf, json={**body, "dia_ordem": 2})
        ).status_code == 404
        created = await own.post(base, headers=own_csrf, json=body)
        assert (
            created.status_code == 201
            and created.headers["cache-control"] == "no-store"
        )
        entry = created.json()
        assert entry["itens"][0]["revisao"] == 0 and entry["origem"] == "MANUAL"
        replay = await own.post(base, headers=own_csrf, json=body)
        assert replay.json() == entry
        second = await own.post(
            base, headers=own_csrf, json={**body, "solicitacao_id": str(uuid4())}
        )
        assert second.status_code == 201 and second.json()["id"] != entry["id"]

        path = base + "/" + entry["id"]
        item = path + "/itens/1"
        payload = values(repeticoes=7).model_dump(mode="json")
        assert (await admin.get(path)).status_code == 403
        assert (
            await own.get(base.replace(str(client), str(uuid4())))
        ).status_code == 403
        assert (
            await trainer.put(path + "/itens/2", headers=coach_csrf, json=payload)
        ).status_code == 404
        saved = await own.put(item, headers=own_csrf, json=payload)
        assert saved.status_code == 200
        assert saved.json()["carga_kg"] == "0.00" and saved.json()["feito"]
        invalid = await own.put(
            item, headers=own_csrf, json={**payload, "carga_kg": "-1"}
        )
        assert invalid.status_code == 422
        assert (await own.get(path)).json()["itens"][0] == saved.json()
        updated = await trainer.put(
            item,
            headers=coach_csrf,
            json=values(
                revisao=1,
                carga_kg=None,
                repeticoes=9,
                feito=False,
            ).model_dump(mode="json"),
        )
        assert updated.json()["revisao"] == 2 and not updated.json()["feito"]
        assert (
            await own.put(item, headers=own_csrf, json=payload)
        ).json() == updated.json()
        assert (
            await trainer.put(
                item, headers=coach_csrf, json=values().model_dump(mode="json")
            )
        ).status_code == 409
        assert (await own.get(base)).json()["total"] == 2

        with sessions.begin() as db:
            first = published.ficha.id
            record_opinion(
                db, coach, client, first, opinion_input("REJEITADO"), uuid4()
            )
            current = draft_and_publish(db, coach, client, snapshot, first)
            record_opinion(
                db, coach, client, current.ficha.id, opinion_input("REJEITADO"), uuid4()
            )
            revisions = db.scalars(
                select(SessionExerciseRevision).order_by(
                    SessionExerciseRevision.revisao
                )
            ).all()
            assert len(revisions) == 2
            assert [revision.repeticoes for revision in revisions] == [7, 9]
            assert [
                db.get_one(AuditRecord, revision.id).ator_id for revision in revisions
            ] == [client, coach.user_id]
        assert (
            await own.get(root + f"/publicadas/{first}/exportacao")
        ).status_code == 404
        assert (await own.get(path)).json()["itens"][0] == updated.json()
        assert (await own.post(base, headers=own_csrf, json=body)).json()[
            "id"
        ] == entry["id"]
        assert (
            await own.post(
                base, headers=own_csrf, json={**body, "solicitacao_id": str(uuid4())}
            )
        ).status_code == 404


@pytest.mark.integration
def test_concurrent_replays_and_edits() -> None:
    engine = create_database_engine("test")
    schema = "trn05_" + uuid4().hex
    try:
        with engine.begin() as connection:
            check_database(connection, "test")
            connection.execute(CreateSchema(schema))
        try:
            scoped = engine.execution_options(schema_translate_map={"academia": schema})
            Base.metadata.create_all(scoped)
            factory = create_session_factory(scoped)
            actors, coach, snapshot = workout_people(factory)
            client = actors[Role.CLIENTE]
            owner = Actor(client, frozenset({Role.CLIENTE}))
            with factory.begin() as db:
                db.add(
                    Exercise(
                        id=_BODYWEIGHT,
                        nome="Exercício sintético",
                        nome_normalizado="exercício sintético",
                        descricao="Movimento de teste",
                        grupo_muscular="Grupo",
                        ativo=True,
                        dispensa_equipamento=True,
                        revision=1,
                    )
                )
                db.flush()
                version = draft_and_publish(db, coach, client, snapshot).ficha.id
            body = StartSession(solicitacao_id=uuid4(), versao_id=version, dia_ordem=1)
            barrier = Barrier(2)

            def start(_: int) -> str:
                barrier.wait(timeout=10)
                with factory.begin() as db:
                    return str(start_session(db, owner, client, body, uuid4()).id)

            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(start, range(2)))
            assert len(set(results)) == 1

            with factory.begin() as db:
                assert db.scalar(select(func.count()).select_from(TrainingSession)) == 1
                row = db.scalar(select(TrainingSession))
                assert row is not None
                session_id = row.id

            def edit(actor: Actor) -> int:
                barrier.wait(timeout=10)
                try:
                    with factory.begin() as db:
                        save_exercise(
                            db,
                            actor,
                            client,
                            session_id,
                            1,
                            values(repeticoes=7),
                            uuid4(),
                        )
                    return 200
                except WorkoutError as failure:
                    return failure.status

            with ThreadPoolExecutor(max_workers=2) as pool:
                assert sorted(pool.map(edit, [owner, coach])) == [200, 409]
            with factory.begin() as db:
                assert read_session(db, owner, client, session_id).itens[0].revisao == 1
        finally:
            with engine.begin() as connection:
                connection.execute(DropSchema(schema, cascade=True))
    finally:
        engine.dispose()


@pytest.mark.integration
def test_sessions_survive_retention_limit_and_inactive_exercise(
    sessions: sessionmaker[Session],
) -> None:
    actors, coach, snapshot = workout_people(sessions)
    client = actors[Role.CLIENTE]
    owner = Actor(client, frozenset({Role.CLIENTE}))
    with sessions.begin() as db:
        first = draft_and_publish(db, coach, client, snapshot)
        data = StartSession(
            solicitacao_id=uuid4(), versao_id=first.ficha.id, dia_ordem=1
        )
        logged = start_session(db, owner, client, data, uuid4())
        save_exercise(db, owner, client, logged.id, 1, values(repeticoes=6), uuid4())
        current = first
        for _ in range(15):
            current = draft_and_publish(db, coach, client, snapshot, current.ficha.id)
        exercise = db.get_one(Exercise, _BODYWEIGHT)
        exercise.ativo = False
        db.flush()
        assert current.ficha.numero == 16
        old = read_session(db, coach, client, logged.id)
        assert old.versao_numero == 1
        assert old.itens[0].exercicio_nome == logged.itens[0].exercicio_nome
        assert old.itens[0].repeticoes == 6 and old.itens[0].feito
        with pytest.raises(WorkoutError) as expired:
            start_session(
                db,
                owner,
                client,
                data.model_copy(update={"solicitacao_id": uuid4()}),
                uuid4(),
            )
        assert expired.value.status == 404
