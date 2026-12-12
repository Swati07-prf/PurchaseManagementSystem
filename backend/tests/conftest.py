import os
from collections.abc import Generator
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import Session, sessionmaker

from alembic import command
from app.core.config import settings
from app.core.database import get_db
from app.main import app
from app.models import Base

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _test_database_url() -> URL:
    value = os.getenv("TEST_DATABASE_URL") or settings.test_database_url
    if not value:
        raise RuntimeError(
            "Set TEST_DATABASE_URL to a PostgreSQL URL for the dedicated inventory_test database."
        )
    url = make_url(value)
    if not url.drivername.startswith("postgresql") or url.database != "inventory_test":
        raise RuntimeError("Tests require PostgreSQL and the dedicated inventory_test database.")
    return url


@pytest.fixture(scope="session")
def test_engine():
    url = _test_database_url()
    admin_engine = create_engine(url.set(database="postgres"))
    with admin_engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        exists = connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": url.database},
        )
        if not exists:
            connection.exec_driver_sql("CREATE DATABASE inventory_test")
    admin_engine.dispose()

    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.attributes["database_url"] = url.render_as_string(hide_password=False)
    command.upgrade(config, "head")
    engine = create_engine(url, pool_pre_ping=True, pool_size=20, max_overflow=0)
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def reset_test_schema(test_engine) -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.attributes["database_url"] = _test_database_url().render_as_string(hide_password=False)
    Base.metadata.drop_all(bind=test_engine)
    with test_engine.begin() as connection:
        connection.execute(text("DELETE FROM alembic_version"))
    command.upgrade(config, "head")


@pytest.fixture
def client(test_engine) -> Generator[TestClient, None, None]:
    sessions = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

    def override_get_db() -> Generator[Session, None, None]:
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
