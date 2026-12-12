from collections.abc import Generator
from os import getenv

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings


def create_database_engine(database_url: str, *, serverless: bool = False) -> Engine:
    if serverless:
        return create_engine(database_url, poolclass=NullPool, pool_pre_ping=True)
    return create_engine(database_url, pool_pre_ping=True, pool_size=20, max_overflow=0)


engine = create_database_engine(settings.database_url, serverless=bool(getenv("VERCEL")))
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session
