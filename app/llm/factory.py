from functools import lru_cache

from app.core.config import get_settings
from app.llm.anthropic_client import AnthropicLLM
from app.llm.base import LLMClient
from app.llm.fake import FakeLLM


@lru_cache
def get_llm() -> LLMClient:
    """Dependency của FastAPI. Trong test sẽ override bằng FakeLLM."""
    settings = get_settings()
    if settings.llm_provider == "anthropic":
        return AnthropicLLM(model=settings.llm_model, api_key=settings.anthropic_api_key)
    return FakeLLM()
