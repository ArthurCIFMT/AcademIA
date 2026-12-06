import json
from unittest.mock import Mock

import httpx
import pytest
from pydantic import SecretStr

from app.modules.ai.adapters.cloudflare import CloudflareAdapter
from app.modules.ai.adapters.factory import create_adapter, credential_name
from app.modules.ai.orchestration.reserve import Reserve, cloudflare_chat_enabled
from app.modules.ai.orchestration.service import Orchestrator
from app.modules.ai.orchestration.settings import CloudflareSettings, Config
from app.modules.ai.ports.execution import ProviderError, ProviderQuota
from app.modules.ai.schemas.execution import ProviderQuotaInfo
from tests.ai.evaluation.reporting import redact_secrets
from tests.ai.execution_fakes import Model
from tests.ai.test_execution import chat, request, setup

ACCOUNT = "a" * 32
TOKEN = "credencial-cloudflare-sintetica"
MESSAGES = [
    {"role": "system", "content": "Responda em português"},
    {"role": "user", "content": '{"dados_nao_confiaveis": {}}'},
]


def test_cloudflare_calls_only_the_fixed_workers_ai_endpoint() -> None:
    config = Config.load("reserva-cloudflare")

    def response(req: httpx.Request) -> httpx.Response:
        assert req.method == "POST"
        assert (
            str(req.url)
            == f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/ai/run/{config.model}"
        )
        assert req.headers["authorization"] == "Bearer " + TOKEN
        payload = json.loads(req.content)
        assert payload["messages"] == MESSAGES
        assert payload["max_tokens"] == 200 and payload["stream"] is False
        schema = payload["response_format"]
        assert schema["type"] == "json_schema"
        assert schema["json_schema"]["properties"]["idioma"]["const"] == "pt-BR"
        return httpx.Response(
            200,
            json={
                "success": True,
                "result": {
                    "response": {"schema_version": 1, "idioma": "pt-BR"},
                    "usage": {
                        "prompt_tokens": 10,
                        "completion_tokens": 2,
                        "total_tokens": 12,
                    },
                },
            },
        )

    adapter = CloudflareAdapter(
        config,
        CloudflareSettings(api_key=SecretStr(TOKEN), account_id=ACCOUNT),
        transport=httpx.MockTransport(response),
    )
    dispatch = Mock()
    try:
        complete = adapter.complete(MESSAGES, "CHAT", 200, 4, dispatch)
        assert json.loads(complete.content)["idioma"] == "pt-BR"
        assert complete.usage is not None and complete.usage.total_tokens == 12
        with pytest.raises(ProviderError, match="ETAPA_NAO_SUPORTADA"):
            adapter.complete(MESSAGES, "GERACAO", 200, 4, dispatch)
        dispatch.assert_called_once()
    finally:
        adapter.close()


@pytest.mark.parametrize("status,code", [(429, 3036), (429, 3040), (403, 5035)])
def test_cloudflare_distinguishes_daily_quota_capacity_and_paid_model(
    status: int, code: int
) -> None:
    adapter = CloudflareAdapter(
        Config.load("reserva-cloudflare"),
        CloudflareSettings(api_key=SecretStr(TOKEN), account_id=ACCOUNT),
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                status,
                headers={"Retry-After": "11"},
                json={
                    "success": False,
                    "errors": [{"code": code, "message": "privada"}],
                },
            )
        ),
    )
    try:
        if code == 3036:
            with pytest.raises(ProviderQuota) as error:
                adapter.complete(MESSAGES, "CHAT", 200, 4, Mock())
            assert error.value.quota.janela == "DIA"
            assert error.value.quota.espera_segundos == 11
        else:
            with pytest.raises(ProviderError) as failure:
                adapter.complete(MESSAGES, "CHAT", 200, 4, Mock())
            assert type(failure.value) is ProviderError
            assert str(failure.value) in {
                "PROVEDOR_INDISPONIVEL",
                "CREDENCIAL_RECUSADA",
            }
            assert "privada" not in str(failure.value)
    finally:
        adapter.close()


def test_cloudflare_token_is_removed_from_eval_evidence_and_rejected_in_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", TOKEN)
    assert TOKEN not in redact_secrets('{"resposta": "' + TOKEN + '"}')
    adapter = CloudflareAdapter(
        Config.load("reserva-cloudflare"),
        CloudflareSettings(api_key=SecretStr(TOKEN), account_id=ACCOUNT),
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                200, json={"success": True, "result": {"response": TOKEN}}
            )
        ),
    )
    try:
        with pytest.raises(ProviderError, match="RESPOSTA_PROVEDOR_INVALIDA"):
            adapter.complete(MESSAGES, "CHAT", 200, 4, Mock())
    finally:
        adapter.close()


def test_cloudflare_requires_synthetic_demo_approval_and_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    primary = Config.load("principal")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", TOKEN)
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", "../conta")
    monkeypatch.setenv("ACADEMIA_LLM_CLOUDFLARE_CHAT_APROVADO", "1")
    monkeypatch.setenv("ACADEMIA_LLM_DEMO_SINTETICA", "1")
    assert not cloudflare_chat_enabled(primary)
    monkeypatch.setenv("CLOUDFLARE_ACCOUNT_ID", ACCOUNT)
    assert cloudflare_chat_enabled(primary)
    monkeypatch.delenv("ACADEMIA_LLM_CLOUDFLARE_CHAT_APROVADO")
    assert not cloudflare_chat_enabled(primary)
    monkeypatch.setenv("ACADEMIA_LLM_PROFILE", "reserva-cloudflare")
    config = Config.load()
    assert credential_name(config) == "CLOUDFLARE_API_TOKEN"
    adapter = create_adapter(config)
    try:
        assert isinstance(adapter, CloudflareAdapter)
    finally:
        adapter.close()
    monkeypatch.delenv("ACADEMIA_LLM_DEMO_SINTETICA")
    with pytest.raises(ValueError, match="ambiente sintético"):
        Config.load()


def test_chat_skips_gemini_under_quota_and_switches_from_groq_to_cloudflare_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    actor, context, evidence, state = setup()
    monkeypatch.setattr(
        state,
        "quota_block",
        lambda provider, stage: "QUOTA_EXCEDIDA" if provider == "gemini" else None,
    )
    primary = Model([ProviderQuota(ProviderQuotaInfo(janela="DIA"))])
    gemini = Model([])
    third = Model([chat(evidence)])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(Config.load("reserva-gemini"), gemini, frozenset({"CHAT"})),
        chat_reserve=Reserve(
            Config.load("reserva-cloudflare"), third, frozenset({"CHAT"})
        ),
    )
    req = request("DUVIDA")
    result = service.execute(actor, actor.user_id, req)
    assert result.estado == "RESPOSTA_PRONTA" and result.houve_troca_modelo
    assert [row.provedor for row in result.consumo] == ["groq", "cloudflare"]
    assert not gemini.calls
    assert service.execute(actor, actor.user_id, req) == result
    assert primary.calls == third.calls == ["CHAT"]


def test_one_switch_with_three_candidates_and_no_cloudflare_for_training() -> None:
    actor, context, evidence, state = setup()
    quota = ProviderQuota(ProviderQuotaInfo(janela="DIA"))
    primary = Model([quota, quota])
    gemini, third = Model([quota]), Model([])
    service = Orchestrator(
        context,
        evidence,
        primary,
        state,
        config=Config.load("principal"),
        reserve=Reserve(Config.load("reserva-gemini"), gemini, frozenset({"CHAT"})),
        chat_reserve=Reserve(
            Config.load("reserva-cloudflare"), third, frozenset({"CHAT"})
        ),
    )
    chat_result = service.execute(actor, actor.user_id, request("DUVIDA"))
    assert [row.provedor for row in chat_result.consumo] == ["gemini", "groq"]
    assert chat_result.motivo == "QUOTA_EXCEDIDA"
    training = service.execute(actor, actor.user_id, request("GERACAO"))
    assert [row.provedor for row in training.consumo] == ["groq"]
    assert training.motivo == "QUOTA_EXCEDIDA" and not third.calls
