"""Database engine and session management.

The engine is built from ``settings.database_url`` (``DATABASE_URL`` env var).
SQLite is used for local development/tests; PostgreSQL in production via the
same URL setting.
"""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from src.core.config import settings

_connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args=_connect_args,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding a scoped database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_all_tables() -> None:
    """Create all tables.

    Used for local development and tests. Production deployments should use
    Alembic migrations (see ``alembic/``).
    """
    # Ensure ORM models are imported/registered before create_all.
    from src.infrastructure import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
