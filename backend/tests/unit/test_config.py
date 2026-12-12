from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import normalize_database_url
from app.core.database import create_database_engine


def test_database_url_accepts_neon_scheme_and_requires_ssl() -> None:
    url = normalize_database_url("postgres://user:pass@ep-test.neon.tech/inventory")

    assert url.startswith("postgresql+psycopg://")
    assert "sslmode=require" in url


def test_database_url_keeps_local_connection_unpooled_only_in_serverless() -> None:
    local_url = "postgresql+psycopg://user:pass@localhost:5432/inventory"
    serverless_engine = create_database_engine(local_url, serverless=True)
    local_engine = create_database_engine(local_url, serverless=False)
    try:
        assert isinstance(serverless_engine.pool, NullPool)
        assert isinstance(local_engine.pool, QueuePool)
    finally:
        serverless_engine.dispose()
        local_engine.dispose()
