"""Jornada de acesso com Edge e PostgreSQL, sem processo separado de catraca."""

import os
import secrets
import shutil
import subprocess
from base64 import b64decode
from pathlib import Path
from socket import socket

import pytest
from PIL import Image
from sqlalchemy import Connection

from app.database.connection import create_session_factory
from app.main import create_app
from app.modules.access.biometrics.provider import FaceCandidate
from app.modules.identity.settings import AuthSettings
from tests.acceptance.__main__ import SerializedHTTP
from tests.acceptance.fixtures import seed_people
from tests.access.test_authorization import serve
from tests.access.test_facial_reference import _solid
from tests.access.test_identification import RecognitionDouble
from tests.ai.evaluation.reporting import write_json

ROOT = Path(__file__).resolve().parents[3]


class EnrolledRecognitionDouble(RecognitionDouble):
    def recognize(self, image: bytes) -> list[FaceCandidate]:
        self.candidates = [
            FaceCandidate(subject=subject, similarity=0.99) for subject in self.examples
        ]
        return super().recognize(image)


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv("ACADEMIA_E2E_ACCESS") != "1", reason="Ensaio Edge opt-in"
)
def test_edge_access_journey(
    migration: Connection, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    node = os.environ.get("ACADEMIA_E2E_NODE") or shutil.which("node")
    assert node and subprocess.check_output([node, "--version"], text=True).startswith(
        "v24."
    )
    with socket() as probe:
        probe.bind(("127.0.0.1", 0))
        origin = f"http://127.0.0.1:{probe.getsockname()[1]}"

    password, suffix = secrets.token_urlsafe(24), secrets.token_hex(4)
    sessions = create_session_factory(migration)
    _, users = seed_people(sessions, password, suffix)
    provider = EnrolledRecognitionDouble()
    fixture = tmp_path / "fixture-privada.json"
    write_json(fixture, {"usuarios": users, "sufixo": suffix})
    photo = tmp_path / "sintetica.jpg"
    photo.write_bytes(b64decode(_solid()))
    png = tmp_path / "perfil-sintetico.png"
    with Image.new("RGB", (192, 192), "green") as image:
        image.save(png, "PNG")

    for key in (
        "GROQ_API_KEY",
        "GEMINI_API_KEY",
        "ACADEMIA_TURNSTILE_COMMAND_TOKEN",
        "ACADEMIA_TURNSTILE_CALLBACK_TOKEN",
        "ACADEMIA_TURNSTILE_URL",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ACADEMIA_PROFILE_PHOTOS_DIR", str(tmp_path / "profile-photos"))
    app = create_app(
        identity_sessions=sessions,
        auth_settings=AuthSettings(origin=origin, allow_local_http=True),
        biometrics_provider=provider,
    )
    app.add_middleware(SerializedHTTP)
    with serve(lambda _: app) as backend:
        env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith(
                ("ACADEMIA_", "GROQ_", "GEMINI_", "CLOUDFLARE_", "MP_", "VITE_")
            )
        } | {
            "ACADEMIA_E2E_ORIGIN": origin,
            "ACADEMIA_E2E_API": backend,
            "ACADEMIA_E2E_FIXTURE": str(fixture),
            "ACADEMIA_E2E_PASSWORD": password,
            "ACADEMIA_E2E_CHANNEL": "msedge",
            "ACADEMIA_E2E_OUTPUT": str(tmp_path),
            "ACADEMIA_E2E_ACCESS_PHOTO": str(photo),
            "ACADEMIA_E2E_PROFILE_PNG": str(png),
            "VITE_API_BASE_URL": "/api",
        }
        env["PATH"] = (
            str(Path(node).resolve().parent) + os.pathsep + env.get("PATH", "")
        )
        run = subprocess.run(
            [
                node,
                "node_modules/@playwright/test/cli.js",
                "test",
                "--config",
                "tests/e2e/playwright.access.config.ts",
            ],
            cwd=ROOT / "frontend",
            env=env,
            capture_output=True,
            timeout=160,
        )
    assert run.returncode == 0, run.stdout.decode("utf-8", errors="replace")
    assert provider.calls == 2
    print(run.stdout.decode("utf-8", errors="replace"))
