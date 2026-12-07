import argparse
import subprocess
import sys
from datetime import date
from getpass import getpass

from pydantic import SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import create_database_engine, create_session_factory
from app.modules.identity.bootstrap import bootstrap_admin
from app.modules.identity.passwords import Passwords
from app.modules.identity.service import utc_now


class BootstrapSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ACADEMIA_BOOTSTRAP_", hide_input_in_errors=True
    )

    email: str
    nome: str
    data_admissao: date
    senha: SecretStr | None = None


def main() -> int:
    parser = argparse.ArgumentParser(description="Cadastra o primeiro administrador.")
    parser.add_argument(
        "--catalogo", action="store_true", help="Carrega o catálogo de demonstração."
    )
    parser.add_argument(
        "--rag", action="store_true", help="Prepara o RAG com a API parada."
    )
    args = parser.parse_args()

    try:
        settings = BootstrapSettings()
    except ValidationError:
        print(
            "Configure e-mail, nome e data de admissão do bootstrap.", file=sys.stderr
        )
        return 1

    if settings.senha is None and not sys.stdin.isatty():
        print("Use um terminal ou forneça a senha pelo ambiente.", file=sys.stderr)
        return 1

    try:
        password = (
            settings.senha.get_secret_value()
            if settings.senha is not None
            else getpass("Senha do administrador: ")
        )
        engine = create_database_engine("dev")
        try:
            sessions = create_session_factory(engine)
            with sessions.begin() as session:
                user_id = bootstrap_admin(
                    session,
                    email=settings.email,
                    name=settings.nome,
                    hired_on=settings.data_admissao,
                    password=password,
                    passwords=Passwords(),
                    now=utc_now(),
                )
        finally:
            engine.dispose()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("Bootstrap cancelado.", file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print(
            "Falha no PostgreSQL. Verifique a conexão e as migrations.", file=sys.stderr
        )
        return 1

    print("Administrador inicial disponível.")
    steps = []
    if args.catalogo:
        steps.append(
            (
                "Carregando o catálogo.",
                ["scripts.seed_catalog", "--actor", str(user_id)],
            )
        )
    if args.rag:
        steps.extend(
            [
                (
                    "Preparando os pesos E5.",
                    ["app.modules.knowledge.embeddings.provision"],
                ),
                (
                    "Indexando o corpus. Esta etapa pode levar alguns minutos.",
                    ["scripts.prepare_knowledge", "--actor", str(user_id)],
                ),
            ]
        )
    for message, step in steps:
        print(message, flush=True)
        result = subprocess.run([sys.executable, "-m", *step], check=False)
        if result.returncode:
            # A conta já foi persistida. O instalador pode subir o sistema.
            return 10
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
