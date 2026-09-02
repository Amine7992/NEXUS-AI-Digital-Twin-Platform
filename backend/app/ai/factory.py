"""Resolves the configured AIProvider so callers never branch on vendor."""
from functools import lru_cache

from app.ai.base import AIProvider
from app.core.config import get_settings


@lru_cache
def get_ai_provider() -> AIProvider:
    settings = get_settings()

    if settings.ai_provider == "ollama":
        from app.ai.ollama_provider import OllamaProvider

        return OllamaProvider(base_url=settings.ollama_base_url, model=settings.ollama_model)

    if settings.ai_provider == "openai":
        from app.ai.openai_provider import OpenAIProvider

        return OpenAIProvider(api_key=settings.openai_api_key or "", model=settings.openai_model)

    raise ValueError(f"Unknown AI provider: {settings.ai_provider}")
