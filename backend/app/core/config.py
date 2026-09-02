"""Environment-driven application settings."""
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "NEXUS"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = True

    # Database: defaults to a local SQLite file so the backend runs with zero
    # external infrastructure. Set DATABASE_URL to a postgresql+asyncpg://
    # URL (see docker-compose.yml) once Postgres is available.
    database_url: str = "sqlite+aiosqlite:///./nexus.db"

    # Auth
    secret_key: str = Field(default="dev-secret-change-me")
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"
    session_cookie_name: str = "nexus_session"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000"]

    # AI provider
    ai_provider: Literal["ollama", "openai"] = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    # Redis (optional — only used if explicitly configured)
    redis_url: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
