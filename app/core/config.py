"""Cấu hình đọc từ biến môi trường / file .env (pydantic-settings)."""

from functools import lru_cache
from typing import Literal
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Tham số kiểu libpq (Neon, Render... hay kèm theo) mà asyncpg không hiểu.
_LIBPQ_ONLY_PARAMS = {"sslmode", "channel_binding"}


def normalize_database_url(url: str) -> str:
    """Cho phép dán thẳng connection string của Neon vào DATABASE_URL.

    - `postgres://` / `postgresql://` -> `postgresql+asyncpg://`
    - `sslmode=require` -> `ssl=require` (asyncpg không nhận `sslmode`)
    - bỏ `channel_binding` (asyncpg không hỗ trợ tham số này)
    """
    parts = urlsplit(url)
    scheme = parts.scheme
    if scheme in ("postgres", "postgresql"):
        scheme = "postgresql+asyncpg"
    if scheme != "postgresql+asyncpg":
        return url  # vd. sqlite+aiosqlite trong test: giữ nguyên

    params = dict(parse_qsl(parts.query))
    sslmode = params.get("sslmode")
    query = {k: v for k, v in params.items() if k not in _LIBPQ_ONLY_PARAMS}
    if sslmode and sslmode != "disable" and "ssl" not in query:
        query["ssl"] = sslmode
    return urlunsplit(parts._replace(scheme=scheme, query=urlencode(query)))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI Interview Coach"
    database_url: str = "postgresql+asyncpg://coach:coach@localhost:5432/coach"

    jwt_secret: str = "dev-only-secret-change-me-in-production-0123456789"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    llm_provider: Literal["anthropic", "gemini", "fake"] = "fake"
    llm_model: str = "claude-opus-5-5"
    anthropic_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    gemini_api_key: str | None = None

    max_sessions_per_day: int = 10

    @field_validator("database_url")
    @classmethod
    def _normalize_database_url(cls, v: str) -> str:
        return normalize_database_url(v)


@lru_cache
def get_settings() -> Settings:
    return Settings()
