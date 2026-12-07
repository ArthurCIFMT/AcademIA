FROM ghcr.io/astral-sh/uv:0.13.13@sha256:b22461f453ec935bce4a4c3f81f6a0b108868936a28d19ba268187a561bb27af AS uv
FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS dependencies
WORKDIR /opt/academia/backend
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    UV_LINK_MODE=copy
COPY backend/pyproject.toml backend/uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project

FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS runtime
ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UVICORN_HOST=0.0.0.0 \
    UVICORN_PORT=8000 \
    ACADEMIA_APP_NAME=AcademIA
WORKDIR /opt/academia/backend
RUN groupadd --gid 10001 academia \
    && useradd --uid 10001 --gid 10001 --no-create-home --home-dir /opt/academia/backend/data academia \
    && install -d -o 10001 -g 10001 data models uploads
COPY --from=dependencies /opt/venv /opt/venv
COPY backend/app ./app
COPY backend/scripts ./scripts
COPY simulators/turnstile/ ../simulators/turnstile/
COPY database/ ../database/
COPY docs/requisitos/schemas/ ../docs/requisitos/schemas/
COPY docs/testes/ ../docs/testes/
COPY materiais/rag/ ../materiais/rag/
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=4s --start-period=10s \
    CMD ["python", "-c", "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ['UVICORN_PORT'] + '/health', timeout=3).close()"]
CMD ["uvicorn", "app.main:create_app", "--factory", "--workers", "1", "--no-access-log"]
