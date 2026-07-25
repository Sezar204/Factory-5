"""Shared API-layer dependencies.

Re-exports the database session dependency and provides factory resolution.
"""

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from src.application.helpers import resolve_factory
from src.domain.models.factory import Factory
from src.infrastructure.database import get_db

__all__ = ["get_db", "get_factory", "Session", "Depends"]


def get_factory(factory_id: str, db: Session = Depends(get_db)) -> Factory:
    """Resolve the ``{factory_id}`` path parameter to a Factory or 404."""
    factory = resolve_factory(db, factory_id)
    if factory is None:
        raise HTTPException(status_code=404, detail="Factory not found")
    return factory
