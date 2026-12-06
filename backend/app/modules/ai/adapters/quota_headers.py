import math
import re
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import httpx

from app.modules.ai.schemas.execution import ProviderQuotaInfo


def _count(value: str | None) -> int | None:
    if value and re.fullmatch(r"[0-9]{1,10}", value):
        return int(value)
    return None


def _duration(value: str | None) -> int | None:
    if not value or len(value) > 60:
        return None
    number = _count(value)
    if number is not None:
        return min(number, 172800)
    if re.fullmatch(r"(?:[0-9]{1,8}(?:\.[0-9]{1,6})?(?:ms|s|m|h|d))+", value):
        multiplier = {"ms": 0.001, "s": 1, "m": 60, "h": 3600, "d": 86400}
        parts = re.findall(r"([0-9]+(?:\.[0-9]+)?)(ms|s|m|h|d)", value)
        return min(math.ceil(sum(float(n) * multiplier[u] for n, u in parts)), 172800)
    try:
        retry_date = parsedate_to_datetime(value)
        if retry_date.tzinfo is not None:
            wait = math.ceil((retry_date - datetime.now(UTC)).total_seconds())
            return min(max(wait, 0), 172800)
    except (ValueError, OverflowError, TypeError):
        pass
    return None


def quota_headers(
    headers: httpx.Headers, *, groq: bool = False, rejected: bool = False
) -> ProviderQuotaInfo:
    remaining_tokens = (
        _count(headers.get("x-ratelimit-remaining-tokens")) if groq else None
    )
    remaining_requests = (
        _count(headers.get("x-ratelimit-remaining-requests")) if groq else None
    )
    return ProviderQuotaInfo(
        janela=(
            "DIA"
            if rejected and remaining_requests == 0
            else "MINUTO"
            if rejected and remaining_tokens == 0
            else "DESCONHECIDA"
        ),
        espera_segundos=_duration(headers.get("retry-after")),
        tokens_minuto_restantes=remaining_tokens,
        pedidos_dia_restantes=remaining_requests,
        renova_tokens_segundos=_duration(headers.get("x-ratelimit-reset-tokens"))
        if groq
        else None,
        renova_pedidos_segundos=_duration(headers.get("x-ratelimit-reset-requests"))
        if groq
        else None,
    )


def rejected_quota(
    response: httpx.Response, *, groq: bool = False
) -> ProviderQuotaInfo:
    info = quota_headers(response.headers, groq=groq, rejected=True)
    # Só um prefixo limitado do erro informa a classificação. O corpo jamais é salvo.
    try:
        body = next(response.iter_bytes(chunk_size=4096), b"").lower()
    except httpx.HTTPError:
        return info
    if not groq and info.espera_segundos is None:
        retry = re.search(rb'"retryDelay"\s*:\s*"([0-9.]{1,16}s)"', body, re.IGNORECASE)
        if retry:
            info = info.model_copy(
                update={"espera_segundos": _duration(retry[1].decode("ascii"))}
            )
    day = re.search(
        rb"\b(?:tpd|rpd|tokens per day|requests per day)\b|perdayperproject", body
    )
    minute = re.search(
        rb"\b(?:tpm|rpm|itpm|otpm|tokens per minute|requests per minute)\b"
        rb"|perminuteperproject",
        body,
    )
    if day and not minute:
        return info.model_copy(update={"janela": "DIA"})
    if minute and not day:
        return info.model_copy(update={"janela": "MINUTO"})
    return info
