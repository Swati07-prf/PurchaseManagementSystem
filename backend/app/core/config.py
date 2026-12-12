from os import getenv
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

ROOT_DIR = Path(__file__).resolve().parents[3]


def normalize_database_url(value: str, *, serverless: bool = False) -> str:
    url = make_url(value)
    if url.drivername in {"postgres", "postgresql"}:
        url = url.set(drivername="postgresql+psycopg")
    elif url.drivername == "postgresql+psycopg2":
        url = url.set(drivername="postgresql+psycopg")

    is_neon = bool(url.host and url.host.endswith(".neon.tech"))
    if serverless or is_neon:
        query = dict(url.query)
        query["sslmode"] = "require"
        url = url.set(query=query)
    return url.render_as_string(hide_password=False)


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://inventory:inventory@localhost:5432/inventory"
    test_database_url: str | None = None
    cors_origins: str = "http://localhost:5173"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
settings.database_url = normalize_database_url(
    settings.database_url,
    serverless=bool(getenv("VERCEL")),
)


def allowed_origins() -> list[str]:
    return [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
