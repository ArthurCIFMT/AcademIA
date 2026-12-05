from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Connection, func, inspect, select
from sqlalchemy.exc import IntegrityError

from app.database.connection import create_session_factory
from app.main import create_app
from app.modules.access.biometrics.models import FacialReference
from app.modules.audit.models import AuditRecord
from app.modules.billing.payments.models import Payment
from app.modules.identity.models import AccountState, User
from app.modules.identity.settings import AuthSettings
from app.modules.memberships.models import Membership
from tests.access.conftest import migration as migration
from tests.dashboard.test_dashboard import ORIGIN, PASSWORD, seed_people

ROUTE = "/api/v1/cliente/compra-simulada"
PLANS = "/api/v1/admin/planos"
REGISTER = "/api/v1/atendimento/clientes/{client}/pagamentos-plano"
PLAN_FIELDS = {
    "nome": "Mensal",
    "duracao_dias": 30,
    "modalidade": "Musculação",
    "ativo": True,
}


def test_checkout_openapi_registers_canonical_routes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    contract = create_app().openapi()
    paths = contract["paths"]
    assert set(paths[ROUTE]) == {"get"}
    assert "get" in paths[ROUTE + "/{purchase_id}"]
    assert "post" in paths[REGISTER.replace("{client}", "{client_id}")]
    assert set(
        contract["components"]["schemas"]["RegisterPlanPayment"]["required"]
    ) == {
        "solicitacao_id",
        "plano_id",
        "valor",
        "pago_em",
    }


@pytest.mark.integration
def test_attendant_records_plan_payment_and_owner_reads_legacy_and_new_receipts(
    migration: Connection, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ACADEMIA_APP_NAME", "AcademIA")
    sessions = create_session_factory(migration)
    with sessions.begin() as db:
        people = seed_people(db)
        db.get_one(User, people["convidado"]).estado = AccountState.ATIVO
    app = create_app(
        identity_sessions=sessions,
        auth_settings=AuthSettings(origin=ORIGIN),
    )
    with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as http:

        def login(name: str) -> dict[str, str]:
            http.cookies.clear()
            signed = http.post(
                "/api/v1/auth/login",
                json={"email": f"{name}@example.test", "senha": PASSWORD},
            )
            assert signed.status_code == 200
            return {"X-CSRF-Token": signed.json()["csrf_token"]}

        assert http.get(ROUTE).status_code == 401
        endpoint = REGISTER.format(client=people["cliente"])
        assert http.post(endpoint, json={}).status_code == 401
        admin = login("admin")
        plans = [
            http.post(
                PLANS,
                headers=admin,
                json={
                    **PLAN_FIELDS,
                    "solicitacao_id": str(uuid4()),
                    "preco_base": price,
                    "ativo": active,
                },
            )
            for price, active in (("129.90", True), (None, True), ("70", False))
        ]
        assert all(plan.status_code == 201 for plan in plans)
        plan_id, unpriced, inactive = (plan.json()["id"] for plan in plans)
        receipt_id = uuid4()
        legacy_id = uuid4()
        with sessions.begin() as db:
            db.add(
                Payment(
                    id=legacy_id,
                    origem="SIMULACAO",
                    cliente_id=people["cliente"],
                    plano_id=UUID(plan_id),
                    plano_nome_snapshot="Preço anterior",
                    valor=Decimal("79"),
                    estado="PENDENTE",
                    simulado_em=datetime(2025, 10, 1, tzinfo=UTC),
                )
            )
        data = {
            "solicitacao_id": str(receipt_id),
            "plano_id": plan_id,
            "valor": "125.50",
            "pago_em": "2025-10-01",
        }
        assert http.post(endpoint, headers=admin, json=data).status_code == 403
        customer = login("cliente")
        assert http.post(endpoint, headers=customer, json=data).status_code == 403
        assert http.post(ROUTE, headers=customer, json=data).status_code == 405
        assert http.get(ROUTE + "/" + str(legacy_id)).json()["estado"] == "PENDENTE"

        attendant = login("atendente")
        catalog = http.get(endpoint + "/planos")
        assert catalog.headers["cache-control"] == "no-store"
        assert [item["id"] for item in catalog.json()["itens"]] == [plan_id]
        assert http.post(endpoint, json=data).status_code == 403
        for invalid in ("-1", "0", "1.001", "10000000000"):
            assert (
                http.post(
                    endpoint, headers=attendant, json={**data, "valor": invalid}
                ).status_code
                == 422
            )
        assert (
            http.post(
                endpoint, headers=attendant, json={**data, "pago_em": "9999-01-01"}
            ).status_code
            == 422
        )
        for unavailable in (inactive, unpriced):
            assert (
                http.post(
                    endpoint, headers=attendant, json={**data, "plano_id": unavailable}
                ).status_code
                == 409
            )
        disabled = REGISTER.format(client=people["perfil-inativo"])
        assert http.post(disabled, headers=attendant, json=data).status_code == 409

        registered = http.post(endpoint, headers=attendant, json=data)
        assert registered.status_code == 201
        receipt = registered.json()
        assert receipt["id"] == str(receipt_id)
        assert receipt["estado"] == "CONFIRMADO"
        assert receipt["plano_nome_snapshot"] == "Mensal"
        assert receipt["valor"] == "125.50" and receipt["simulado"] is True
        assert receipt["pago_em"] == data["pago_em"]
        assert receipt["cliente_id"] == str(people["cliente"])
        assert receipt["registrado_por_id"] == str(people["atendente"])
        replay = http.post(endpoint, headers=attendant, json=data)
        assert replay.status_code == 200 and replay.json() == receipt
        assert (
            http.post(
                endpoint, headers=attendant, json={**data, "valor": "12"}
            ).status_code
            == 409
        )
        other = REGISTER.format(client=people["convidado"])
        assert http.post(other, headers=attendant, json=data).status_code == 409
        latest = endpoint.removesuffix("/pagamentos-plano") + "/ultima-compra-simulada"
        assert http.get(latest).json()["estado"] == "CONFIRMADO"

        admin = login("admin")
        changed = http.put(
            f"{PLANS}/{plan_id}",
            headers=admin,
            json={
                **PLAN_FIELDS,
                "nome": "Novo nome",
                "preco_base": "180",
                "ativo": False,
                "revisao": 1,
            },
        )
        assert changed.status_code == 200
        attendant = login("atendente")
        assert http.post(endpoint, headers=attendant, json=data).json() == receipt
        assert http.get(endpoint + "/planos").json()["itens"] == []

        login("cliente")
        history = http.get(ROUTE)
        assert history.headers["cache-control"] == "no-store"
        assert [item["id"] for item in history.json()["itens"]] == [
            str(receipt_id),
            str(legacy_id),
        ]
        detail = http.get(ROUTE + "/" + str(receipt_id)).json()
        assert detail["plano_nome_snapshot"] == "Mensal"
        assert "registrado_por_id" not in detail
        assert http.get(latest).status_code == 403
        assert http.get("/api/v1/cliente/cobrancas").json()["total"] == 0
        login("convidado")
        assert http.get(ROUTE).json()["itens"] == []
        assert http.get(ROUTE + "/" + str(receipt_id)).status_code == 404
        assert http.get(ROUTE + "/" + str(legacy_id)).status_code == 404

    with sessions.begin() as db:
        assert db.scalar(select(func.count()).select_from(Membership)) == 0
        assert db.scalar(select(func.count()).select_from(FacialReference)) == 0
        recorded = db.scalars(
            select(Payment).where(Payment.origem == "SIMULACAO")
        ).all()
        assert len(recorded) == 2
        assert sum(item.valor for item in recorded if item.confirmado_em) == Decimal(
            "125.50"
        )
        audit = db.scalars(
            select(AuditRecord).where(AuditRecord.acao == "pagamento.plano_registrado")
        ).one()
        assert audit.ator_id == people["atendente"] and audit.recurso_id == receipt_id
        with pytest.raises(IntegrityError), db.begin_nested():
            row = next(item for item in recorded if item.estado == "PENDENTE")
            row.confirmado_em = row.simulado_em
            db.flush()


@pytest.mark.database
def test_checkout_schema_roundtrip_with_no_simulations(migration: Connection) -> None:
    root = Path(__file__).resolve().parents[3]
    cfg = Config(str(root / "database/alembic.ini"))
    cfg.attributes.update(connection=migration, database_target="test")
    command.downgrade(cfg, "0026")
    before = inspect(migration).get_columns("pagamento", schema="academia")
    assert "simulado_em" not in {column["name"] for column in before}
    command.upgrade(cfg, "0027")
    after = inspect(migration).get_columns("pagamento", schema="academia")
    assert {"simulado_em", "plano_nome_snapshot"} <= {
        column["name"] for column in after
    }
