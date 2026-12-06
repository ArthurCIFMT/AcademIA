"""Cria adaptadores de uma chamada para o perfil selecionado pelo orquestrador."""

from app.modules.ai.adapters.cloudflare import CloudflareAdapter
from app.modules.ai.adapters.gemini import GeminiAdapter
from app.modules.ai.adapters.groq import GroqAdapter
from app.modules.ai.orchestration.settings import Config, GeminiSettings, GroqSettings


def credential_name(config: Config) -> str:
    return {
        "cloudflare": "CLOUDFLARE_API_TOKEN",
        "gemini": "GEMINI_API_KEY",
        "groq": "GROQ_API_KEY",
    }[config.provider]


def create_adapter(config: Config) -> GroqAdapter | GeminiAdapter | CloudflareAdapter:
    if config.provider == "cloudflare":
        return CloudflareAdapter(config)
    if config.provider == "gemini":
        return GeminiAdapter(config, GeminiSettings())
    return GroqAdapter(config, GroqSettings())
