import os
from dataclasses import dataclass

from app.modules.ai.orchestration.settings import CloudflareSettings, Config
from app.modules.ai.ports.execution import LLMPort
from app.modules.ai.schemas.execution import Stage


@dataclass(frozen=True)
class Reserve:
    config: Config
    model: LLMPort
    stages: frozenset[Stage]

    def can_start(self, stage: Stage) -> bool:
        return stage in self.stages and (stage != "TRIAGEM" or "GERACAO" in self.stages)


def demo_reserve_stages(primary: Config) -> frozenset[Stage]:
    # A lista é habilitada pela operação após a qualificação independente AI-06.
    if (
        primary.provider != "groq"
        or primary.model != "openai/gpt-oss-120b"
        or os.environ.get("ACADEMIA_LLM_DEMO_SINTETICA") != "1"
        or not os.environ.get("GEMINI_API_KEY", "").strip()
    ):
        return frozenset()
    raw = {
        value.strip()
        for value in os.environ.get("ACADEMIA_LLM_RESERVA_ETAPAS", "").split(",")
        if value.strip()
    }
    allowed: tuple[Stage, ...] = ("CHAT", "TRIAGEM", "GERACAO")
    if not raw.issubset(allowed):
        raise ValueError("Etapa de reserva de LLM desconhecida.")
    return frozenset(stage for stage in allowed if stage in raw)


def cloudflare_chat_enabled(primary: Config) -> bool:
    return (
        primary.provider == "groq"
        and primary.model == "openai/gpt-oss-120b"
        and os.environ.get("ACADEMIA_LLM_DEMO_SINTETICA") == "1"
        and os.environ.get("ACADEMIA_LLM_CLOUDFLARE_CHAT_APROVADO") == "1"
        and CloudflareSettings().configured()
    )
