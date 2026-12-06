import json
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from math import ceil
from threading import BoundedSemaphore

import httpx
from pydantic import ValidationError

from app.modules.ai.adapters.quota_headers import quota_headers
from app.modules.ai.adapters.structured import structured_format
from app.modules.ai.orchestration.settings import CloudflareSettings, Config
from app.modules.ai.ports.execution import ProviderError, ProviderQuota
from app.modules.ai.schemas.execution import Completion, Stage, Usage
from app.modules.ai.schemas.parsing import parse_object

_SLOT = BoundedSemaphore(1)


class CloudflareAdapter:
    def __init__(
        self,
        config: Config,
        settings: CloudflareSettings | None = None,
        *,
        transport: httpx.BaseTransport | None = None,
        clock: Callable[[], float] = time.perf_counter,
    ) -> None:
        if config.provider != "cloudflare":
            raise ValueError("Perfil inválido para Workers AI.")
        self.config = config
        self.settings = settings or CloudflareSettings()
        self.clock = clock
        self.client = httpx.Client(
            transport=transport
            or httpx.HTTPTransport(proxy=self.settings.proxy_endpoint(), retries=0),
            trust_env=False,
            follow_redirects=False,
        )

    def close(self) -> None:
        self.client.close()

    def complete(
        self,
        messages: list[dict[str, str]],
        stage: Stage,
        output_tokens: int,
        timeout: float,
        on_dispatch: Callable[[], None],
    ) -> Completion:
        if stage != "CHAT":
            raise ProviderError("ETAPA_NAO_SUPORTADA")
        if not self.settings.configured():
            raise ProviderError("CREDENCIAL_AUSENTE")
        limit, seconds = self.config.stage_limits(stage)
        if not 0 < output_tokens <= limit or not 0 < timeout <= seconds:
            raise ProviderError("LIMITE_INCOMPATIVEL")
        try:
            endpoint = self.settings.endpoint(self.config)
            schema, transport_messages = structured_format(stage, messages)
            wrapped = schema["json_schema"]
            if not isinstance(wrapped, dict):
                raise ValueError("Schema de transporte inválido.")
        except (ValueError, KeyError, TypeError):
            raise ProviderError("CONFIGURACAO_SCHEMA_INVALIDA") from None
        started = self.clock()
        if not _SLOT.acquire(timeout=timeout):
            raise ProviderError("TIMEOUT")
        try:
            remaining = timeout - (self.clock() - started)
            if remaining <= 0:
                raise ProviderError("TIMEOUT")
            on_dispatch()
            with self.client.stream(
                "POST",
                endpoint,
                headers={
                    "Authorization": "Bearer "
                    + self.settings.api_key.get_secret_value()
                },
                json={
                    "messages": transport_messages,
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": wrapped["schema"],
                    },
                    "temperature": self.config.temperature,
                    "max_tokens": output_tokens,
                    "stream": False,
                },
                timeout=httpx.Timeout(remaining, connect=min(5, remaining)),
            ) as response:
                if response.status_code in {401, 403}:
                    raise ProviderError("CREDENCIAL_RECUSADA")
                if response.status_code == 400:
                    raise ProviderError("REQUISICAO_PROVEDOR_RECUSADA")
                if response.status_code not in {200, 429}:
                    raise ProviderError("PROVEDOR_INDISPONIVEL")
                content = bytearray()
                for piece in response.iter_bytes():
                    content.extend(piece)
                    if len(content) > self.settings.max_response_bytes:
                        raise ProviderError("SAIDA_EXCEDIDA")
                    if self.clock() - started >= timeout:
                        raise ProviderError("TIMEOUT")
                if self.clock() - started >= timeout:
                    raise ProviderError("TIMEOUT")
                data = parse_object(content.decode("utf-8"))
                quota = quota_headers(response.headers)
                if response.status_code == 429:
                    errors = data.get("errors")
                    if not isinstance(errors, list) or not any(
                        isinstance(error, dict) and error.get("code") == 3036
                        for error in errors
                    ):
                        raise ProviderError("PROVEDOR_INDISPONIVEL")
                    now = datetime.now(UTC)
                    reset = now.replace(
                        hour=0, minute=0, second=0, microsecond=0
                    ) + timedelta(days=1)
                    raise ProviderQuota(
                        quota.model_copy(
                            update={
                                "janela": "DIA",
                                "espera_segundos": quota.espera_segundos
                                if quota.espera_segundos is not None
                                else ceil((reset - now).total_seconds()),
                            }
                        )
                    )
            result = data["result"]
            if data.get("success") is not True or not isinstance(result, dict):
                raise ValueError("Retorno inválido do Workers AI.")
            if result.get("finish_reason") not in {None, "stop"}:
                raise ProviderError("SAIDA_INTERROMPIDA")
            answer = result["response"]
            if isinstance(answer, dict):
                answer = json.dumps(answer, ensure_ascii=False, separators=(",", ":"))
            if not isinstance(answer, str):
                raise ValueError("Resposta ausente do Workers AI.")
            if self.settings.api_key.get_secret_value() in answer:
                raise ProviderError("RESPOSTA_PROVEDOR_INVALIDA")
            usage = result.get("usage")
            parsed_usage = None
            if usage is not None:
                if not isinstance(usage, dict):
                    raise ValueError("Consumo inválido.")
                parsed_usage = Usage.model_validate(
                    {
                        key: usage[key]
                        for key in (
                            "prompt_tokens",
                            "completion_tokens",
                            "total_tokens",
                        )
                    }
                )
            if parsed_usage and parsed_usage.completion_tokens > output_tokens:
                raise ProviderError("CONSUMO_EXCEDIDO")
            return Completion(content=answer, usage=parsed_usage, quota=quota)
        except httpx.TimeoutException:
            raise ProviderError("TIMEOUT") from None
        except httpx.TransportError:
            raise ProviderError("TRANSPORTE_INDISPONIVEL") from None
        except (KeyError, TypeError, ValueError, ValidationError):
            raise ProviderError("RESPOSTA_PROVEDOR_INVALIDA") from None
        finally:
            _SLOT.release()
