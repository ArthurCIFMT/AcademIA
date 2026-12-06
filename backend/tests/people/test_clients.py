import re
from base64 import b64encode
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, date, datetime
from email.message import EmailMessage
from io import BytesIO
from os import environ
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import pytest
from alembic import command
from alembic.config import Config
from PIL import Image, PngImagePlugin
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.database.connection import (
    check_database,
    create_database_engine,
    create_session_factory,
)
from app.main import create_app
from app.modules.access.biometrics.models import FacialReference
from app.modules.audit.models import AuditRecord
from app.modules.identity.accounts import create_account
from app.modules.identity.bootstrap import bootstrap_admin
from app.modules.identity.models import AccessToken, AccountState, Role, User, UserRole
from app.modules.identity.passwords import Passwords
from app.modules.identity.service import digest, utc_now
from app.modules.identity.settings import AuthSettings
from app.modules.notifications.email import EmailDelivery
from app.modules.notifications.models import DeliveryState
from app.modules.people import clients, invitations
from app.modules.people.clients import CreateClient, UpdateClient
from app.modules.people.profiles import ClientProfile, EmployeeProfile

_ORIGIN = "https://academia.example.test"
_CLIENTS = "/api/v1/clientes"
_ADMIN = "admin@example.test"
_ATTENDANT = "atendente@example.test"
_PASSWORD = "senha-sintetica-pes02"
_BIRTH = "1990-01-01"
_SYNTHETIC_CPF = "01234567890"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def sessions() -> Iterator[sessionmaker[Session]]:
    engine = create_database_engine("test")
    try:
        with engine.connect() as connection:
            outer = connection.begin()
            try:
                check_database(connection, "test")
                config = Config(
                    str(
                        Path(__file__).resolve().parents[3] / "database" / "alembic.ini"
                    )
                )
                config.attributes.update(connection=connection, database_target="test")
                command.upgrade(config, "head")
                yield create_session_factory(connection)
            finally:
                outer.rollback()
    finally:
        engine.dispose()


@pytest.fixture
async def api(
    sessions: sessionmaker[Session], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> AsyncIterator[httpx.AsyncClient]:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    monkeypatch.setenv("ACADEMIA_PROFILE_PHOTOS_DIR", str(tmp_path / "profile-photos"))
    passwords = Passwords()
    today = date(2026, 1, 1)
    now = utc_now()
    with sessions.begin() as db:
        bootstrap_admin(
            db,
            email=_ADMIN,
            name="Admin sintético",
            hired_on=today,
            password=_PASSWORD,
            passwords=passwords,
            now=now,
        )
        user_id = create_account(
            db,
            _ATTENDANT,
            state=AccountState.ATIVO,
            password_hash=passwords.hash(_PASSWORD),
            now=now,
        )
        db.add_all(
            [
                EmployeeProfile(
                    usuario_id=user_id,
                    nome="Atendente sintético",
                    cargo="Atendente",
                    data_admissao=today,
                    ativo=True,
                ),
                UserRole(id=uuid4(), usuario_id=user_id, papel=Role.ATENDENTE),
            ]
        )
    app = create_app(
        identity_sessions=sessions, auth_settings=AuthSettings(origin=_ORIGIN)
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url=_ORIGIN,
        headers={"Origin": _ORIGIN},
    ) as client:
        yield client


async def _login(api: httpx.AsyncClient, email: str) -> dict[str, str]:
    response = await api.post(
        "/api/v1/auth/login", json={"email": email, "senha": _PASSWORD}
    )
    assert response.status_code == 200
    return {"X-CSRF-Token": response.json()["csrf_token"]}


@pytest.mark.integration
@pytest.mark.anyio
async def test_own_address_is_optional_and_private(api: httpx.AsyncClient) -> None:
    route = "/api/v1/meu-perfil"
    assert (await api.get(route)).status_code == 401
    staff = await _login(api, _ATTENDANT)
    initial = await api.get(route)
    assert initial.headers["cache-control"] == "no-store"
    assert initial.json()["endereco"] is None
    assert (
        await api.patch(f"{route}/endereco", json={"endereco": "A"})
    ).status_code == 403
    assert (
        await api.patch(
            f"{route}/endereco", headers=staff, json={"endereco": "A", "email": _ADMIN}
        )
    ).status_code == 422
    assert (
        await api.patch(
            f"{route}/endereco", headers=staff, json={"endereco": "  Rua de teste  "}
        )
    ).json()["endereco"] == "Rua de teste"
    assert (await api.get(route)).json()["endereco"] == "Rua de teste"
    await _login(api, _ADMIN)
    assert (await api.get(route)).json()["endereco"] is None
    staff = await _login(api, _ATTENDANT)
    assert (await api.get(route)).json()["endereco"] == "Rua de teste"
    assert (
        await api.patch(f"{route}/endereco", headers=staff, json={"endereco": None})
    ).json()["endereco"] is None


def synthetic_profile_image(color: str, format_: str = "PNG") -> bytes:
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Description", "Dados de teste que precisam ser descartados")
    with BytesIO() as out, Image.new("RGB", (520, 380), color) as image:
        image.save(out, format=format_, pnginfo=metadata)
        return out.getvalue()


@pytest.mark.integration
@pytest.mark.anyio
async def test_custom_profile_photo_is_private_and_independent(
    api: httpx.AsyncClient, sessions: sessionmaker[Session], tmp_path: Path
) -> None:
    route = "/api/v1/meu-perfil/foto"
    email = "foto-propria@example.test"
    reference = synthetic_profile_image("blue", "JPEG")
    with sessions.begin() as db:
        client = create_account(
            db,
            email,
            state=AccountState.ATIVO,
            password_hash=Passwords().hash(_PASSWORD),
            now=utc_now(),
        )
        attendant = db.scalars(select(User.id).where(User.email == _ATTENDANT)).one()
        db.add_all(
            [
                ClientProfile(
                    usuario_id=client,
                    nome="Cliente sintético",
                    ativo=True,
                    data_nascimento=date(1990, 1, 1),
                ),
                UserRole(id=uuid4(), usuario_id=client, papel=Role.CLIENTE),
            ]
        )
        db.flush()
        reference_id = uuid4()
        db.add(
            FacialReference(
                id=reference_id,
                cliente_id=client,
                subject_externo=str(uuid4()),
                image_id=str(uuid4()),
                estado="ATIVA",
                cadastrada_por=attendant,
                criada_em=utc_now(),
                foto_perfil=reference,
            )
        )

    payload = {"imagem_base64": b64encode(synthetic_profile_image("green")).decode()}
    assert (await api.get(route)).status_code == 401
    assert (await api.post(route, json=payload)).status_code == 401
    csrf = await _login(api, email)
    assert (await api.get(route)).content == reference
    assert (await api.post(route, json=payload)).status_code == 403
    forged = {**payload, "usuario_id": str(attendant)}
    assert (await api.post(route, json=forged, headers=csrf)).status_code == 422
    saved = await api.post(route, json=payload, headers=csrf)
    assert saved.status_code == 204 and saved.content == b""
    assert (await api.get("/api/v1/meu-perfil")).json()["foto_disponivel"] is True
    current = await api.get(route)
    assert current.headers["cache-control"] == "no-store"
    assert current.headers["content-type"] == "image/jpeg"
    assert current.content != reference
    with Image.open(BytesIO(current.content)) as image:
        assert image.format == "JPEG" and max(image.size) == 192
        assert "Description" not in image.info and not image.getexif()
    rejected = await api.post(route, headers=csrf, json={"imagem_base64": "?"})
    assert (
        rejected.status_code == 422
        and (await api.get(route)).content == current.content
    )
    large = {"imagem_base64": "A" * (6 * 1024 * 1024)}
    assert (await api.post(route, headers=csrf, json=large)).status_code == 413
    with sessions.begin() as db:
        original = db.get_one(FacialReference, reference_id)
        assert original.foto_perfil == reference and original.estado == "ATIVA"

    csrf_staff = await _login(api, _ATTENDANT)
    assert (await api.get(route)).status_code == 404
    assert (await api.get(f"{route}/{client}")).status_code == 404
    assert (await api.post(route, headers=csrf_staff, json=payload)).status_code == 204
    assert (await api.get("/api/v1/meu-perfil")).json()["foto_disponivel"] is True
    await _login(api, _ADMIN)
    assert (await api.get(route)).status_code == 404
    assert (await api.get(route, params={"usuario_id": str(client)})).status_code == 404

    csrf = await _login(api, email)
    assert (await api.get(route)).content == current.content
    different = {"imagem_base64": b64encode(synthetic_profile_image("red")).decode()}
    assert (await api.post(route, headers=csrf, json=different)).status_code == 204
    assert (await api.get(route)).content != current.content
    private_files = {path.name for path in (tmp_path / "profile-photos").iterdir()}
    assert private_files == {f"{client}.jpg", f"{attendant}.jpg"}


def _form(email: str) -> dict[str, object]:
    return {"email": email, "nome": "Pessoa Sintética", "data_nascimento": _BIRTH}


async def _read_mail(email: str) -> str:
    async with httpx.AsyncClient(
        base_url="http://127.0.0.1:8025", timeout=5, trust_env=False
    ) as sink:
        response = await sink.get("/api/v1/search", params={"query": f"to:{email}"})
        response.raise_for_status()
        messages = response.json()["messages"]
        assert len(messages) == 1
        message = await sink.get(f"/api/v1/message/{messages[0]['ID']}")
        message.raise_for_status()
    token = re.search(
        rf"{re.escape(_ORIGIN)}/primeiro-acesso#token=([A-Za-z0-9_-]{{43}})",
        message.json()["Text"],
    )
    assert token is not None
    return token.group(1)


def test_validation_and_openapi(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    openapi = create_app().openapi()
    paths = openapi["paths"]
    schemas = openapi["components"]["schemas"]
    assert "cpf" in schemas["ClientDetail"]["properties"]
    assert "instrutor_responsavel" in schemas["ClientDetail"]["properties"]
    assert "cpf" not in schemas["ClientSummary"]["properties"]
    assert "cpf" not in schemas["CreateClient"]["required"]
    assert "201" in paths[_CLIENTS]["post"]["responses"]
    assert "429" in paths[_CLIENTS + "/{user_id}/convite"]["post"]["responses"]
    data = CreateClient.model_validate({**_form("a@example.test"), "telefone": " "})
    assert data.telefone is None
    with pytest.raises(ValueError):
        CreateClient.model_validate(
            {**_form("a@example.test"), "data_nascimento": "2099-01-01"}
        )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, None),
        (" ", None),
        (_SYNTHETIC_CPF, _SYNTHETIC_CPF),
        (" 012.345.678-90 ", _SYNTHETIC_CPF),
    ],
)
def test_optional_cpf_is_normalized(raw: str | None, expected: str | None) -> None:
    assert (
        CreateClient.model_validate({**_form("cpf@example.test"), "cpf": raw}).cpf
        == expected
    )


@pytest.mark.parametrize(
    "invalid", ["01234567891", "11111111111", "012-345-678.90", "abc"]
)
def test_invalid_cpf_is_rejected(invalid: str) -> None:
    with pytest.raises(ValueError, match="Informe um CPF válido"):
        CreateClient.model_validate({**_form("cpf@example.test"), "cpf": invalid})


@pytest.mark.parametrize(
    ("birth", "valid"),
    [
        ("1926-11-21", False),
        ("1926-11-22", True),
        ("2026-11-21", True),
        ("2026-11-22", False),
    ],
)
def test_birth_date_boundary_for_creation_and_update(
    monkeypatch: pytest.MonkeyPatch, birth: str, valid: bool
) -> None:
    # Em São Paulo ainda é 21/11, embora a data UTC já tenha mudado.
    monkeypatch.setattr(
        clients, "utc_now", lambda: datetime(2026, 11, 22, 1, tzinfo=UTC)
    )
    data = {"nome": "Pessoa sintética", "data_nascimento": birth}
    inputs = (
        (CreateClient, {**data, "email": "limite@example.test"}),
        (UpdateClient, {**data, "revisao": 1, "ativo": True}),
    )
    for schema, payload in inputs:
        if valid:
            assert schema.model_validate(payload).data_nascimento.isoformat() == birth
        else:
            with pytest.raises(ValueError, match="menos de 100 anos"):
                schema.model_validate(payload)


@pytest.mark.integration
@pytest.mark.anyio
async def test_attendant_registration_search_and_first_login(
    api: httpx.AsyncClient, sessions: sessionmaker[Session]
) -> None:
    if environ.get("ACADEMIA_TEST_MAILPIT") != "1":
        pytest.skip("Inicie o Mailpit e habilite ACADEMIA_TEST_MAILPIT=1.")
    email = f"pes02-{uuid4()}@example.test"
    assert (await api.get(_CLIENTS)).status_code == 401
    headers = await _login(api, _ATTENDANT)
    assert (await api.post(_CLIENTS, json=_form(email))).status_code == 403
    created = await api.post(_CLIENTS, json=_form(email.upper()), headers=headers)
    assert created.status_code == 201
    detail = created.json()
    assert detail["email"] == email and detail["estado_conta"] == "CONVIDADO"
    assert detail["convite"]["estado"] == "ENVIADO"
    user_id = UUID(detail["id"])
    url = f"{_CLIENTS}/{user_id}"
    assert (await api.get(url)).json() == detail

    for search in ("  SINTÉTICA  ", email.upper()):
        response = await api.get(_CLIENTS, params={"busca": search, "limite": 1})
        assert response.status_code == 200 and response.json()["total"] == 1
        assert response.json()["itens"][0]["id"] == str(user_id)
    literal = await api.get(_CLIENTS, params={"busca": "%"})
    assert literal.json()["itens"] == []
    assert (
        await api.post(_CLIENTS, json=_form(email), headers=headers)
    ).status_code == 409

    token = await _read_mail(email)
    with sessions.begin() as db:
        row = db.scalar(select(AccessToken).where(AccessToken.usuario_id == user_id))
        assert row is not None and row.hash == digest(token)
        assert db.scalar(select(func.count()).select_from(ClientProfile)) == 1
    api.cookies.clear()
    activation = {"token": token, "senha": _PASSWORD}
    assert (
        await api.post("/api/v1/auth/first-access", json=activation)
    ).status_code == 204
    assert (
        await api.post("/api/v1/auth/first-access", json=activation)
    ).status_code == 401
    await _login(api, email)
    assert (await api.get("/api/v1/auth/session")).json()["roles"] == ["CLIENTE"]
    assert (await api.get(_CLIENTS)).status_code == 403
    assert (await api.get(url)).status_code == 403
    assert (await api.get(f"{_CLIENTS}/{uuid4()}")).status_code == 403


@pytest.mark.integration
@pytest.mark.anyio
async def test_inactivation_preserves_employee_role_and_history(
    api: httpx.AsyncClient,
    sessions: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    headers = await _login(api, _ADMIN)
    inactive = "inativo@example.test"
    with sessions.begin() as db:
        create_account(
            db, inactive, state=AccountState.INATIVO, password_hash="", now=utc_now()
        )
    assert (
        await api.post(_CLIENTS, json=_form(inactive), headers=headers)
    ).status_code == 409
    invalid = {**_form("invalido@example.test"), "nome": " "}
    assert (await api.post(_CLIENTS, json=invalid, headers=headers)).status_code == 422
    conflict = await api.post(_CLIENTS, json=_form(_ATTENDANT), headers=headers)
    assert conflict.status_code == 409
    linked = await api.post(
        _CLIENTS,
        json={**_form(_ATTENDANT), "vincular_existente": True},
        headers=headers,
    )
    assert linked.status_code == 201 and linked.json()["convite"] is None
    row = linked.json()
    url = f"{_CLIENTS}/{row['id']}"
    with monkeypatch.context() as clock:
        # 1º de janeiro às 02:59 UTC ainda é 31 de dezembro em São Paulo.
        clock.setattr(
            clients, "utc_now", lambda: datetime(2026, 1, 1, 2, 59, tzinfo=UTC)
        )
        assert (await api.get(url)).json()["idade"] == 35
        clock.setattr(clients, "utc_now", lambda: datetime(2026, 1, 1, 3, tzinfo=UTC))
        detail = (await api.get(url)).json()
        listing = (await api.get(_CLIENTS)).json()["itens"][0]
        assert detail["idade"] == listing["idade"] == 36
        assert detail["revisao"] == listing["revisao"] == row["revisao"]
        assert "data_nascimento" not in listing
    with sessions.begin() as db:
        db.get_one(ClientProfile, UUID(row["id"])).data_nascimento = date(1913, 1, 1)
    legacy = (await api.get(url)).json()
    assert legacy["data_nascimento"] == "1913-01-01"
    assert legacy["idade"] is None
    assert (await api.get(_CLIENTS)).json()["itens"][0]["idade"] is None
    api.cookies.clear()
    headers = await _login(api, _ATTENDANT)
    assert (await api.get("/api/v1/auth/session")).json()["roles"] == [
        "ATENDENTE",
        "CLIENTE",
    ]
    data = {
        "nome": "Nome atualizado",
        "data_nascimento": _BIRTH,
        "telefone": "555-0100",
        "ativo": False,
        "revisao": row["revisao"],
    }
    denied = await api.put(
        url, json={**data, "email": "outro@example.test"}, headers=headers
    )
    assert denied.status_code == 422
    saved = await api.put(url, json=data, headers=headers)
    assert saved.status_code == 200 and saved.json()["ativo"] is False
    assert isinstance(saved.json()["idade"], int)
    assert (await api.get(url)).json()["telefone"] == "555-0100"
    assert (await api.put(url, json=data, headers=headers)).status_code == 409
    assert (await api.get("/api/v1/auth/session")).json()["roles"] == ["ATENDENTE"]

    user_id = UUID(row["id"])
    with sessions.begin() as db:
        account = db.get(User, user_id)
        assert account is not None and account.email == _ATTENDANT
        assert db.scalar(select(func.count()).select_from(User)) == 3
        history = db.scalars(
            select(AuditRecord.acao).where(AuditRecord.recurso_id == user_id)
        )
        assert set(history) == {"client.created", "client.deactivated"}


class CaptureMail:
    def __init__(self) -> None:
        self.state = DeliveryState.FALHOU
        self.bodies: list[str] = []

    def deliver(self, message: EmailMessage) -> DeliveryState:
        self.bodies.append(str(message.get_content()))
        return self.state


@pytest.mark.integration
@pytest.mark.anyio
async def test_cpf_persists_and_duplicate_creation_rolls_back(
    api: httpx.AsyncClient,
    sessions: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sink = CaptureMail()
    monkeypatch.setattr(
        invitations,
        "local_email_delivery",
        lambda factory: EmailDelivery(factory, sink, "academia@example.test"),
    )
    headers = await _login(api, _ATTENDANT)
    email = "cpf@example.test"
    created = await api.post(
        _CLIENTS, json={**_form(email), "cpf": "012.345.678-90"}, headers=headers
    )
    assert created.status_code == 201
    detail = created.json()
    url = f"{_CLIENTS}/{detail['id']}"
    assert detail["cpf"] == (await api.get(url)).json()["cpf"] == _SYNTHETIC_CPF
    assert "cpf" not in (await api.get(_CLIENTS)).json()["itens"][0]

    other_email = "duplicado@example.test"
    duplicate = {**_form(other_email), "cpf": _SYNTHETIC_CPF}
    conflict = await api.post(_CLIENTS, json=duplicate, headers=headers)
    assert conflict.status_code == 409 and _SYNTHETIC_CPF not in conflict.text
    with sessions.begin() as db:
        assert db.scalar(select(User.id).where(User.email == other_email)) is None
    assert len(sink.bodies) == 1 and _SYNTHETIC_CPF not in sink.bodies[0]

    second = await api.post(_CLIENTS, json=_form(other_email), headers=headers)
    assert second.status_code == 201 and second.json()["cpf"] is None
    other_url = f"{_CLIENTS}/{second.json()['id']}"
    edit = {"nome": "Nome novo", "data_nascimento": _BIRTH, "ativo": True}
    conflict = await api.put(
        other_url,
        json={**edit, "revisao": second.json()["revisao"], "cpf": _SYNTHETIC_CPF},
        headers=headers,
    )
    assert (
        conflict.status_code == 409
        and (await api.get(other_url)).json() == second.json()
    )
    saved = await api.put(
        url, json={**edit, "revisao": detail["revisao"]}, headers=headers
    )
    assert saved.status_code == 200 and saved.json()["cpf"] == _SYNTHETIC_CPF
    cleared = await api.put(
        url,
        json={**edit, "revisao": saved.json()["revisao"], "cpf": None},
        headers=headers,
    )
    assert cleared.status_code == 200 and (await api.get(url)).json()["cpf"] is None


@pytest.mark.integration
@pytest.mark.anyio
async def test_failed_invite_can_be_reissued_with_new_token(
    api: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    sink = CaptureMail()
    monkeypatch.setattr(
        invitations,
        "local_email_delivery",
        lambda factory: EmailDelivery(factory, sink, "academia@example.test"),
    )
    headers = await _login(api, _ADMIN)
    created = await api.post(
        _CLIENTS, json=_form("retry@example.test"), headers=headers
    )
    assert (
        created.status_code == 201 and created.json()["convite"]["estado"] == "FALHOU"
    )
    row = created.json()
    url = f"{_CLIENTS}/{row['id']}/convite"
    sink.state = DeliveryState.ENVIADO
    data = {"revisao": row["revisao"]}
    sent = await api.post(url, json=data, headers=headers)
    assert sent.status_code == 200 and sent.json()["convite"]["estado"] == "ENVIADO"
    assert (await api.post(url, json=data, headers=headers)).status_code == 409
    assert len(sink.bodies) == 2
    for body, expected in zip(sink.bodies, (401, 204), strict=True):
        match = re.search(r"#token=([A-Za-z0-9_-]{43})", body)
        assert match is not None
        confirmed = await api.post(
            "/api/v1/auth/first-access",
            json={"token": match.group(1), "senha": _PASSWORD},
        )
        assert confirmed.status_code == expected
