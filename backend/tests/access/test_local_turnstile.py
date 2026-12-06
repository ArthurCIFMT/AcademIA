import os
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Connection, select
from sqlalchemy.schema import CreateSchema, DropSchema

from app.contracts.time import academy_date
from app.database.base import Base
from app.database.connection import (
    check_database,
    create_database_engine,
    create_session_factory,
)
from app.main import create_app
from app.modules.access.attendance.service import (
    LOCAL_ORIGIN,
    attendance_history,
    current_occupancy,
)
from app.modules.access.authorization.service import AccessError, record_passage
from app.modules.access.biometrics.models import FacialReference
from app.modules.access.biometrics.provider import (
    CompreFace,
    CompreFaceSettings,
    FaceCandidate,
)
from app.modules.access.events.models import AccessEvent
from app.modules.access.integrations.turnstile.contracts import AccessSettings
from app.modules.access.local.service import enter, exit_anonymously, next_entry
from app.modules.audit.models import AuditRecord
from app.modules.identity.settings import AuthSettings
from tests.access.test_attendance import create_passage
from tests.access.test_authorization import (
    ATTENDANT,
    NOW,
    PASSWORD,
    identified,
    membership,
    people,
)
from tests.access.test_facial_reference import _sample, _solid
from tests.access.test_identification import (
    RecognitionDouble,
    _require_empty_collection,
)

PATH = "/api/v1/atendimento/catraca"
ORIGIN = "https://academia.example.test"


@pytest.mark.parametrize(
    ("delta", "blocked"), [(0, True), (43199, True), (43200, False), (43201, False)]
)
def test_window_uses_exact_elapsed_time(delta: int, blocked: bool) -> None:
    assert (next_entry(NOW, NOW + timedelta(seconds=delta)) is not None) is blocked
    assert next_entry(None, NOW) is None


@pytest.mark.integration
def test_local_routes_link_entry_and_leave_anonymous_exit(
    migration: Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    sessions = create_session_factory(migration)
    provider = RecognitionDouble()
    subject = str(uuid4())
    provider.candidates = [FaceCandidate(subject=subject, similarity=0.99)]
    now = datetime.now(NOW.tzinfo)
    with sessions.begin() as db:
        attendant, client = people(db)
        membership(db, attendant, client, academy_date(now), modality="Natação")
        db.add(
            FacialReference(
                id=uuid4(),
                cliente_id=client,
                subject_externo=subject,
                image_id=str(uuid4()),
                estado="ATIVA",
                cadastrada_por=attendant,
                criada_em=now,
            )
        )
    app = create_app(
        identity_sessions=sessions,
        auth_settings=AuthSettings(origin=ORIGIN),
        biometrics_provider=provider,
    )
    assert PATH + "/entradas" in app.openapi()["paths"]
    with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as api:
        assert (
            api.post(PATH + "/saidas", json={"evento_id": str(uuid4())}).status_code
            == 401
        )

        def login(email: str) -> dict[str, str]:
            api.cookies.clear()
            auth = api.post(
                "/api/v1/auth/login", json={"email": email, "senha": PASSWORD}
            )
            assert auth.status_code == 200
            return {"X-CSRF-Token": auth.json()["csrf_token"]}

        client_headers = login("cliente-acs03@example.test")
        assert (
            api.post(
                PATH + "/saidas",
                json={"evento_id": str(uuid4())},
                headers=client_headers,
            ).status_code
            == 403
        )
        headers = login(ATTENDANT)
        departure = {"evento_id": str(uuid4())}
        assert api.post(PATH + "/saidas", json=departure).status_code == 403
        zero = api.post(PATH + "/saidas", json=departure, headers=headers).json()
        assert zero["resultado"] == "LOTACAO_ZERO" and zero["passagem_id"] is None

        provider.unavailable = True
        unavailable = api.post(
            PATH + "/entradas",
            json={"evento_id": str(uuid4()), "imagem_base64": _solid()},
            headers=headers,
        )
        assert unavailable.json()["resultado"] == "FALHA_PROVEDOR"
        assert unavailable.json()["total_presentes"] == 0
        provider.unavailable = False
        entry = {"evento_id": str(uuid4()), "imagem_base64": _solid()}
        allowed = api.post(PATH + "/entradas", json=entry, headers=headers)
        assert (
            allowed.status_code == 201
            and allowed.json()["resultado"] == "ENTRADA_PERMITIDA"
        )
        assert allowed.json()["cliente_nome"] == "Cliente"
        assert (
            api.post(PATH + "/entradas", json=entry, headers=headers).json()
            == allowed.json()
        )
        assert api.get("/api/v1/acesso/lotacao").json() == {"total_presentes": 1}
        exit_result = api.post(PATH + "/saidas", json=departure, headers=headers)
        assert (
            exit_result.status_code == 201
            and exit_result.json()["total_presentes"] == 0
        )
        assert (
            api.post(PATH + "/saidas", json=departure, headers=headers).json()
            == exit_result.json()
        )
        again = api.post(
            PATH + "/entradas",
            json={**entry, "evento_id": str(uuid4())},
            headers=headers,
        )
        assert again.json()["resultado"] == "INTERVALO_12_HORAS"
        fallback = api.post(
            PATH + f"/entradas/{unavailable.json()['falha_id']}/manual",
            json={
                "cliente_id": str(client),
                "motivo": "Identidade conferida pelo atendimento",
                "identidade_confirmada": True,
            },
            headers=headers,
        )
        assert fallback.status_code == 200
        assert fallback.json()["resultado"] == "INTERVALO_12_HORAS"
        assert fallback.json()["total_presentes"] == 0
        history = api.get(f"/api/v1/clientes/{client}/frequencia").json()["itens"]
        assert len(history) == 1 and history[0]["saida_em"] is None
        assert history[0]["saida_nao_identificada"] is True

    with sessions.begin() as db:
        rows = list(
            db.scalars(select(AccessEvent).where(AccessEvent.origem == LOCAL_ORIGIN))
        )
        assert {row.direcao: row.cliente_id for row in rows} == {
            "ENTRADA": client,
            "SAIDA": None,
        }
        audit = db.scalars(
            select(AuditRecord).where(AuditRecord.acao == "acesso.saida_local")
        ).one()
        assert audit.ator_id == attendant


@pytest.mark.integration
def test_legacy_balance_is_preserved_once_and_pending_callback_cannot_double_count(
    migration: Connection,
) -> None:
    sessions = create_session_factory(migration)
    with sessions.begin() as db:
        attendant, client = people(db)
        legacy = create_passage(db, client, NOW, entering=True)
        pending = create_passage(db, client, NOW, entering=False)
        assert record_passage(db, legacy, lambda: NOW)
        assert current_occupancy(db) == 1
        exit_anonymously(db, uuid4(), actor_id=attendant, correlation=uuid4(), now=NOW)
        assert not record_passage(db, legacy, lambda: NOW)
        with pytest.raises(AccessError, match="409"):
            record_passage(db, pending, lambda: NOW)
        assert current_occupancy(db) == 0
        history = attendance_history(db, client, NOW, NOW + timedelta(days=1))
        assert history.total == 1 and history.visits[0].exited_at is None


@pytest.mark.integration
def test_concurrent_entry_and_exit_protect_the_limit_and_never_underflow() -> None:
    engine = create_database_engine("test")
    schema = "acs08_" + uuid4().hex
    with engine.begin() as connection:
        check_database(connection, "test")
        connection.execute(CreateSchema(schema))
    try:
        scoped = engine.execution_options(schema_translate_map={"academia": schema})
        with scoped.begin() as connection:
            Base.metadata.create_all(connection)
        sessions = create_session_factory(scoped)
        with sessions.begin() as db:
            attendant, client = people(db)
            membership(db, attendant, client, academy_date(NOW))
            first = identified(db, client, NOW)
            second = identified(db, client, NOW)
        barrier = Barrier(2)

        def confirm(index: int) -> str:
            with sessions.begin() as db:
                key = (first, second)[index]
                identity = db.get_one(AccessEvent, key)
                barrier.wait(timeout=10)
                return enter(
                    db,
                    identity,
                    key,
                    actor_id=attendant,
                    correlation=uuid4(),
                    settings=AccessSettings(),
                    now=NOW,
                )[0].resultado

        def leave(_: int) -> str:
            with sessions.begin() as db:
                barrier.wait(timeout=10)
                return exit_anonymously(
                    db, uuid4(), actor_id=attendant, correlation=uuid4(), now=NOW
                )[0].resultado

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(confirm, range(2))) == [
                "ENTRADA_PERMITIDA",
                "INTERVALO_12_HORAS",
            ]
            assert sorted(pool.map(leave, range(2))) == [
                "LOTACAO_ZERO",
                "SAIDA_PERMITIDA",
            ]
        with sessions.begin() as db:
            assert current_occupancy(db) == 0
    finally:
        try:
            with engine.begin() as connection:
                connection.execute(DropSchema(schema, cascade=True))
        finally:
            engine.dispose()


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv("ACADEMIA_TEST_COMPREFACE") != "1", reason="CompreFace isolado opt-in"
)
def test_real_local_entry_links_synthetic_face_to_its_client(
    migration: Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    config = CompreFaceSettings()
    _require_empty_collection(config)
    provider = CompreFace(config)
    subject = str(uuid4())
    enrolled = _sample((0.253, 0.002, 0.493, 0.487))
    capture = _sample((0.758, 0.002, 0.998, 0.487))
    sessions = create_session_factory(migration)
    image_id = provider.add_example(subject, b64decode(enrolled))
    now = datetime.now(NOW.tzinfo)
    try:
        with sessions.begin() as db:
            attendant, client = people(db)
            membership(db, attendant, client, academy_date(now), modality="Natação")
            db.add(
                FacialReference(
                    id=uuid4(),
                    cliente_id=client,
                    subject_externo=subject,
                    image_id=str(image_id),
                    estado="ATIVA",
                    cadastrada_por=attendant,
                    criada_em=now,
                )
            )
        app = create_app(
            identity_sessions=sessions,
            auth_settings=AuthSettings(origin=ORIGIN),
            biometrics_provider=provider,
        )
        with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as api:
            auth = api.post(
                "/api/v1/auth/login", json={"email": ATTENDANT, "senha": PASSWORD}
            )
            assert auth.status_code == 200
            response = api.post(
                PATH + "/entradas",
                headers={"X-CSRF-Token": auth.json()["csrf_token"]},
                json={"evento_id": str(uuid4()), "imagem_base64": capture},
            )
            assert response.status_code == 201, response.json()["resultado"]
            assert response.json()["total_presentes"] == 1
        with sessions.begin() as db:
            row = db.scalars(
                select(AccessEvent).where(AccessEvent.origem == LOCAL_ORIGIN)
            ).one()
            assert row.cliente_id == client and row.direcao == "ENTRADA"
    finally:
        provider.delete_example(subject, image_id)
