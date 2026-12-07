"""Valida uma instalação Compose nova, com ambiente e projeto sintéticos."""

import argparse
import json
import re
import secrets
from http.cookiejar import CookieJar
from os import environ
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener
from uuid import uuid4

from verificar_imagens import assert_error, docker, request, verify_upload_in_edge

MAINTENANCE = "infra/docker/compose.manutencao.yaml"
ADMIN = "admin-inf06@example.test"
CLIENT = "cliente-inf06@example.test"


def settings(command, maintenance):
    args = (*command, "-f", MAINTENANCE) if maintenance else command
    docker(*args, "--profile", "simulador", "config", "--quiet")
    config = json.loads(
        docker(*args, "--profile", "simulador", "config", "--format", "json")
    )
    ports = {
        service: info["ports"]
        for service, info in config["services"].items()
        if info.get("ports")
    }
    expected = {"frontend", "mailpit", "compreface-fe"} if maintenance else {"frontend"}
    assert ports.keys() == expected
    assert all(
        len(mappings) == 1 and mappings[0]["host_ip"] == "127.0.0.1"
        for mappings in ports.values()
    )
    assert all(
        network.get("internal")
        for name, network in config["networks"].items()
        if name not in {"web", "manutencao-mail", "manutencao-facial"}
    )
    for service in config["services"].values():
        assert not service.get("privileged") and not service.get("network_mode")
        assert ":latest" not in service["image"]
        assert not any(
            "docker.sock" in str(volume) for volume in service.get("volumes", [])
        )
    return {
        service: f"http://127.0.0.1:{mapping[0]['published']}"
        for service, mapping in ports.items()
    }


def sign_in(browser, origin, email, password):
    status, headers, body = request(
        browser,
        origin,
        "/api/v1/auth/login",
        payload={"email": email, "senha": password},
        headers={"Origin": origin},
    )
    assert status == 200, status
    assert headers["Cache-Control"] == "no-store"
    claims = json.loads(body)
    return claims["user_id"], {"Origin": origin, "X-CSRF-Token": claims["csrf_token"]}


def read_invitation(browser, address, origin):
    query = urlencode({"query": f"to:{CLIENT}"})
    status, _, raw = request(browser, address, "/api/v1/search?" + query)
    assert status == 200
    messages = json.loads(raw)["messages"]
    assert len(messages) == 1
    message = request(browser, address, f"/api/v1/message/{messages[0]['ID']}")
    assert message[0] == 200
    text = json.loads(message[2])["Text"]
    pattern = re.escape(origin) + r"/primeiro-acesso#token=([A-Za-z0-9_-]{43})"
    token = re.search(pattern, text)
    assert token is not None
    return token[1]


def smoke(project, env_file, *, edge=False, rag=False):
    assert re.fullmatch(r"academia-inf06-teste(?:-[a-z0-9]+)?", project), (
        "Use um projeto isolado de teste."
    )
    command = (
        "compose",
        "-p",
        project,
        "--env-file",
        str(env_file),
        "-f",
        "compose.yaml",
    )
    settings(command, False)
    origins = settings(command, True)
    admin = (*command, "-f", MAINTENANCE)

    def compose(*args, env=None):
        return docker(*admin, *args, env=env)

    def run(*args, env=None):
        return compose("run", "--rm", "--no-deps", "-T", *args, env=env)

    def db_scalar(query):
        return compose(
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "postgres",
            "-d",
            "academia_dev",
            "-tAc",
            query,
        )

    def api(cookies=True):
        return (
            build_opener(HTTPCookieProcessor(CookieJar()))
            if cookies
            else build_opener()
        )

    browser = api()
    origin = origins["frontend"]
    compose("up", "-d", "--no-build", "--wait", "--wait-timeout", "300")
    assert request(browser, origin, "/api/health")[0] == 200
    assert request(browser, origins["compreface-fe"], "/core/healthcheck")[0] == 200
    assert request(browser, origins["mailpit"], "/readyz")[0] == 200
    assert db_scalar("SELECT to_regclass('public.alembic_version') IS NULL") == "t"
    assert (
        db_scalar(
            "SELECT NOT (rolsuper OR rolcreatedb OR rolcreaterole) FROM pg_roles WHERE rolname = 'academia_dev_app'"
        )
        == "t"
    )

    migration = (
        "backend",
        "alembic",
        "-c",
        "../database/alembic.ini",
        "upgrade",
        "head",
    )
    run(*migration)
    run(*migration)
    assert db_scalar("SELECT version_num FROM alembic_version").startswith("0032")
    password = secrets.token_urlsafe(32)
    env = {**environ, "ACADEMIA_BOOTSTRAP_SENHA": password}
    bootstrap = (
        "-e",
        "ACADEMIA_BOOTSTRAP_SENHA",
        "-e",
        "ACADEMIA_BOOTSTRAP_EMAIL=" + ADMIN,
        "-e",
        "ACADEMIA_BOOTSTRAP_NOME=Administrador Sintetico",
        "-e",
        "ACADEMIA_BOOTSTRAP_DATA_ADMISSAO=2026-01-01",
        "backend",
        "python",
        "-m",
        "scripts.bootstrap_admin",
    )
    run(*bootstrap, env=env)
    run(*bootstrap, env=env)
    actor, headers = sign_in(browser, origin, ADMIN, password)
    seed = ("backend", "python", "-m", "scripts.seed_catalog", "--actor", actor)
    run(*seed)
    run(*seed)
    initial_catalog = request(browser, origin, "/api/v1/equipamentos")
    assert initial_catalog[0] == 200 and json.loads(initial_catalog[2])["total"] == 16

    if rag:
        compose("stop", "backend")
        run("backend", "python", "-m", "app.modules.knowledge.embeddings.provision")
        run(
            "backend",
            "python",
            "-c",
            "from app.modules.knowledge.embeddings.provision import verify; "
            "from app.modules.knowledge.embeddings.settings import EmbeddingSettings; "
            "verify(EmbeddingSettings(), full=True)",
        )
        prepare = (
            "backend",
            "python",
            "-m",
            "scripts.prepare_knowledge",
            "--actor",
            actor,
        )
        initial = json.loads(run(*prepare).splitlines()[-1])
        repeated = json.loads(run(*prepare).splitlines()[-1])
        assert initial["status"] == repeated["status"] == "OK"
        assert initial["importacao"]["versoes_novas"] == 37
        assert repeated["importacao"]["versoes_novas"] == 0
        assert len(initial["ingestoes"]) == len(repeated["ingestoes"]) == 24
        compose(
            "up",
            "-d",
            "--no-build",
            "--wait",
            "--wait-timeout",
            "300",
            "backend",
            "frontend",
        )
        print("E5 verificado e 24 ingestões preparadas duas vezes.", flush=True)

    created = request(
        browser,
        origin,
        "/api/v1/clientes",
        payload={
            "email": CLIENT,
            "nome": "Cliente Sintético",
            "data_nascimento": "1995-03-10",
        },
        headers=headers,
    )
    assert created[0] == 201, created[0]
    assert json.loads(created[2])["convite"]["estado"] == "ENVIADO"
    token = read_invitation(browser, origins["mailpit"], origin)
    customer = api()
    customer_password = secrets.token_urlsafe(32)
    status, _, _ = request(
        customer,
        origin,
        "/api/v1/auth/first-access",
        payload={"token": token, "senha": customer_password},
        headers={"Origin": origin},
    )
    assert status == 204, status
    customer_id, csrf = sign_in(customer, origin, CLIENT, customer_password)
    assert_error(request(customer, origin, "/api/v1/clientes"), 403)

    if rag:
        status, _, body = request(
            customer,
            origin,
            "/api/v1/ia/chat",
            payload={
                "solicitacao_id": str(uuid4()),
                "mensagem": "Como faço a rosca bíceps?",
            },
            headers=csrf,
            timeout=110,
        )
        assert status == 200, status
        answer = json.loads(body)
        assert (
            answer["estado"] == "FALHA" and answer["motivo"] == "CREDENCIAL_AUSENTE"
        ), answer["motivo"]
        assert answer["resposta"] is None
        assert request(customer, origin, "/api/v1/auth/session")[0] == 200
        print(
            "Chat sem chave falhou de forma controlada e preservou a sessão.",
            flush=True,
        )

    if edge:
        verify_upload_in_edge(origin, ADMIN, password)

    compose(
        "up", "-d", "--no-build", "--force-recreate", "--wait", "--wait-timeout", "300"
    )
    assert read_invitation(browser, origins["mailpit"], origin) == token
    assert sign_in(api(), origin, CLIENT, customer_password)[0] == customer_id
    assert sign_in(api(), origin, ADMIN, password)[0] == actor
    assert request(browser, origin, "/api/v1/equipamentos")[0] == 200
    print(
        "Compose aprovado: rede, sessão, convites, idempotência e persistência.",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default="academia-inf06-teste")
    parser.add_argument("--env-file", required=True, type=Path)
    parser.add_argument("--edge", action="store_true")
    parser.add_argument("--rag", action="store_true")
    parsed = parser.parse_args()
    smoke(parsed.project, parsed.env_file.resolve(), edge=parsed.edge, rag=parsed.rag)
