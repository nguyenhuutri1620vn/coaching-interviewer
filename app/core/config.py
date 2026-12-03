"""Cấu hình đọc từ biến môi trường / file .env (pydantic-settings)."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI Interview Coach"
    database_url: str = "postgresql+asyncpg://coach:coach@localhost:5432/coach"

    jwt_secret: str = "dev-only-secret-change-me-in-production-0123456789"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    llm_provider: Literal["anthropic", "fake"] = "fake"
    llm_model: str = "claude-opus-5-5"
    anthropic_api_key: str | None = None

    max_sessions_per_day: int = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()
