"""Smoke do INF-05. Cria e remove somente os recursos deste ensaio."""

import json
import re
import secrets
import subprocess
import time
from argparse import ArgumentParser
from contextlib import ExitStack
from http.client import HTTPConnection
from http.cookiejar import CookieJar
from os import environ
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPCookieProcessor, Request, build_opener
from uuid import UUID, uuid4

FRONTEND = "academia-frontend:inf05"
BACKEND = "academia-backend:inf05"
POSTGRES = "postgres:17-bookworm"


def docker(*arguments, env=None):
    result = subprocess.run(
        ["docker", *arguments],
        env=env,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"Docker {arguments[0]} falhou: {result.stderr.strip()}")
    return result.stdout.strip()


def remove(*arguments):
    subprocess.run(["docker", *arguments], capture_output=True, check=False)


def wait(check, description, seconds=60):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if check():
                return
        except (OSError, TimeoutError, RuntimeError, URLError):
            pass
        time.sleep(1)
    raise RuntimeError(f"Tempo esgotado ao aguardar {description}.")


def request(browser, origin, path, *, payload=None, headers=None, timeout=8):
    headers = headers or {}
    data = None
    if payload is not None:
        headers = {"Content-Type": "application/json", **headers}
        data = json.dumps(payload).encode()
    try:
        response = browser.open(Request(origin + path, data, headers), timeout=timeout)
    except HTTPError as error:
        response = error
    with response:
        return response.code, response.headers, response.read()


def assert_error(response, expected):
    status, headers, body = response
    assert status == expected, (status, expected)
    assert headers.get_content_type() == "application/json"
    UUID(json.loads(body)["correlation_id"])


def verify_frontend(browser, origin):
    status, headers, html = request(browser, origin, "/")
    assert status == 200 and headers.get_content_type() == "text/html"
    assert headers["Cache-Control"] == "no-cache"
    deep = request(browser, origin, "/area/cliente/treinos")
    assert deep[0] == 200 and deep[2] == html and deep[1]["Cache-Control"] == "no-cache"
    match = re.search(rb'src="(/assets/[^"]+\.js)"', html)
    assert match is not None
    status, headers, _ = request(browser, origin, match[1].decode())
    assert status == 200 and "immutable" in headers["Cache-Control"]
    for path in ("/assets/ausente.js", "/images/ausente.webp", "/arquivo.css", "/api"):
        assert_error(request(browser, origin, path), 404)
    status, headers, photo = request(
        browser, origin, "/images/equipamento-banco-reto.webp"
    )
    assert status == 200 and headers.get_content_type() == "image/webp"
    assert photo.startswith(b"RIFF") and photo[8:12] == b"WEBP"
    assert_error(request(browser, origin, "/api/health"), 502)

    connection = HTTPConnection(origin.removeprefix("http://"), timeout=8)
    try:
        connection.putrequest("POST", "/api/v1/auth/login")
        connection.putheader("Content-Length", str(37 * 1024 * 1024))
        connection.endheaders()
        response = connection.getresponse()
        assert_error((response.status, response.headers, response.read()), 413)
    finally:
        connection.close()


def verify_backend_files(backend):
    docker(
        "exec",
        backend,
        "sh",
        "-ec",
        'test "$(id -u)" = 10001; test -w data; test -w models; test -w uploads; '
        "for path in .env ../.env ../.git ../frontend ../backend/.venv; do "
        'test ! -e "$path"; done; '
        'test -z "$(ls -A data)"; test -z "$(ls -A models)"; '
        'test -z "$(ls -A uploads)"',
    )
    docker(
        "exec",
        backend,
        "python",
        "-c",
        "import hashlib, json; from pathlib import Path; "
        "from app.modules.knowledge.preparation import load_preparation; "
        "from scripts.seed_catalog import load_catalog; "
        "assets = Path('../materiais/rag'); "
        "catalog = json.loads((assets / 'catalogo.json').read_text()); "
        "assert all(hashlib.sha256((assets / doc['arquivo']).read_bytes()).hexdigest() "
        "== doc['sha256'] for doc in catalog['documentos']); "
        "assert load_preparation(Path('..').resolve()) and load_catalog().equipamentos",
    )
    docker(
        "exec",
        backend,
        "python",
        "-c",
        "import torch; assert torch.tensor([1, 2], device='cpu').sum().item() == 3",
    )


def verify_session(browser, origin, email, password):
    payload = {"email": email, "senha": password}
    denied = request(
        browser,
        origin,
        "/api/v1/auth/login",
        payload=payload,
        headers={"Origin": "https://fora.example.test"},
    )
    assert_error(denied, 403)
    status, headers, raw = request(
        browser,
        origin,
        "/api/v1/auth/login",
        payload=payload,
        headers={"Origin": origin},
    )
    assert status == 200 and headers["Cache-Control"] == "no-store", status
    cookies = headers.get_all("Set-Cookie")
    assert len(cookies) == 2 and all("HttpOnly" in cookie for cookie in cookies)
    session = json.loads(raw)
    status, _, raw = request(browser, origin, "/api/v1/auth/session")
    assert status == 200 and json.loads(raw)["user_id"] == session["user_id"]
    assert_error(
        request(
            browser,
            origin,
            "/api/v1/auth/logout",
            payload={},
            headers={"Origin": origin},
        ),
        403,
    )
    logout = request(
        browser,
        origin,
        "/api/v1/auth/logout",
        payload={},
        headers={"Origin": origin, "X-CSRF-Token": session["csrf_token"]},
    )
    assert logout[0] == 204
    assert_error(request(browser, origin, "/api/v1/auth/session"), 401)
    return session["user_id"]


def verify_upload_in_edge(origin, email, password):
    result = subprocess.run(
        ["node", str(Path(__file__).with_name("verificar_upload.cjs"))],
        env={
            **environ,
            "ACADEMIA_SMOKE_ORIGIN": origin,
            "ACADEMIA_SMOKE_EMAIL": email,
            "ACADEMIA_SMOKE_PASSWORD": password,
        },
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.replace(password, "[senha]"))
    print(result.stdout.strip(), flush=True)


def smoke(edge=False):
    prefix = "academia-inf05-" + uuid4().hex[:12]
    network, web, backend, database = (
        prefix + "-" + s for s in ("net", "web", "api", "db")
    )
    admin_email = "inf05-smoke@example.test"
    password = secrets.token_urlsafe(32)
    database_password = secrets.token_urlsafe(32)
    with ExitStack() as cleanup:
        docker("network", "create", network)
        cleanup.callback(remove, "network", "rm", network)
        docker(
            "run",
            "-d",
            "--name",
            web,
            "--network",
            network,
            "-p",
            "127.0.0.1::8080",
            FRONTEND,
        )
        cleanup.callback(remove, "rm", "-fv", web)
        port = docker("port", web, "8080/tcp")
        origin = "http://" + port
        browser = build_opener(HTTPCookieProcessor(CookieJar()))
        wait(lambda: request(browser, origin, "/")[0] == 200, "o Nginx")
        assert docker("exec", web, "id", "-u") == "101"
        docker("exec", web, "nginx", "-t")
        verify_frontend(browser, origin)
        print(
            "Web aprovado: cache, rota profunda, ativos, limite e 502 JSON.", flush=True
        )

        db_env = {**environ, "POSTGRES_PASSWORD": database_password}
        docker(
            "run",
            "-d",
            "--name",
            database,
            "--network",
            network,
            "--network-alias",
            "db",
            "-e",
            "POSTGRES_DB=academia_dev",
            "-e",
            "POSTGRES_USER=academia_dev_app",
            "-e",
            "POSTGRES_PASSWORD",
            POSTGRES,
            env=db_env,
        )
        cleanup.callback(remove, "rm", "-fv", database)
        wait(
            lambda: docker(
                "exec",
                database,
                "pg_isready",
                "-h",
                "127.0.0.1",
                "-U",
                "academia_dev_app",
                "-d",
                "academia_dev",
            ),
            "o PostgreSQL",
        )
        api_env = {
            **environ,
            "ACADEMIA_DATABASE_URL": f"postgresql+psycopg://academia_dev_app:{database_password}@db:5432/academia_dev",
            "ACADEMIA_AUTH_ORIGIN": origin,
            "ACADEMIA_AUTH_ALLOW_LOCAL_HTTP": "true",
        }
        docker(
            "run",
            "-d",
            "--name",
            backend,
            "--network",
            network,
            "--network-alias",
            "backend",
            "-e",
            "ACADEMIA_DATABASE_URL",
            "-e",
            "ACADEMIA_AUTH_ORIGIN",
            "-e",
            "ACADEMIA_AUTH_ALLOW_LOCAL_HTTP",
            BACKEND,
            env=api_env,
        )
        cleanup.callback(remove, "rm", "-fv", backend)
        wait(
            lambda: request(browser, origin, "/api/health")[0] == 200, "a API no proxy"
        )
        status, _, raw = request(browser, origin, "/api/openapi.json")
        assert (
            status == 200
            and "/api/v1/treinos/clientes/{client_id}/sessoes"
            in json.loads(raw)["paths"]
        )
        assert_error(request(browser, origin, "/api/v1/rota-desconhecida"), 404)
        assert (
            docker(
                "exec",
                database,
                "psql",
                "-U",
                "academia_dev_app",
                "-d",
                "academia_dev",
                "-tAc",
                "SELECT to_regclass('public.alembic_version') IS NULL",
            )
            == "t"
        )
        verify_backend_files(backend)

        docker(
            "exec",
            backend,
            "alembic",
            "-c",
            "../database/alembic.ini",
            "upgrade",
            "head",
        )
        assert "0032" in docker(
            "exec", backend, "alembic", "-c", "../database/alembic.ini", "current"
        )
        docker(
            "exec",
            "-e",
            "ACADEMIA_BOOTSTRAP_SENHA",
            "-e",
            "ACADEMIA_BOOTSTRAP_EMAIL=" + admin_email,
            "-e",
            "ACADEMIA_BOOTSTRAP_NOME=Administrador Sintetico",
            "-e",
            "ACADEMIA_BOOTSTRAP_DATA_ADMISSAO=2026-01-01",
            backend,
            "python",
            "-m",
            "scripts.bootstrap_admin",
            env={**environ, "ACADEMIA_BOOTSTRAP_SENHA": password},
        )
        actor = verify_session(browser, origin, admin_email, password)
        docker(
            "exec", backend, "python", "-m", "scripts.seed_catalog", "--actor", actor
        )
        status, _, raw = request(browser, origin, "/api/v1/equipamentos")
        assert status == 200 and json.loads(raw)["total"] == 16
        if edge:
            verify_upload_in_edge(origin, admin_email, password)
        print(
            "API aprovada: saúde, OpenAPI, CPU, insumos, migration explícita, sessão/CSRF e seed.",
            flush=True,
        )
        for image in (FRONTEND, BACKEND, POSTGRES):
            print(
                image,
                docker(
                    "image",
                    "inspect",
                    image,
                    "--format",
                    "{{.Os}}/{{.Architecture}} {{.Size}} bytes",
                ),
            )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--edge", action="store_true", help="Verifica o upload no Edge")
    smoke(parser.parse_args().edge)
