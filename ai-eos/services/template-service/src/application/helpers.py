"""Shared application-layer helpers."""

import asyncio
import logging
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.core.event_bus import event_bus
from src.domain.models.events import DomainEvent
from src.domain.models.factory import Factory
from src.infrastructure.repositories import FactoryRepository

logger = logging.getLogger(__name__)


def parse_uuid(value: str) -> Optional[UUID]:
    """Convert a string to a UUID, returning None when malformed."""
    try:
        return UUID(str(value))
    except (ValueError, AttributeError, TypeError):
        return None


def resolve_factory(session: Session, factory_id: str) -> Optional[Factory]:
    """Resolve a factory from a path identifier.

    Supports canonical UUIDs. The legacy alias ``"1"`` (used by older
    clients/tests) resolves to the first factory, matching the behavior of
    the previous in-memory implementation.
    """
    repo = FactoryRepository(session)
    parsed = parse_uuid(factory_id)
    if parsed is not None:
        return repo.get(parsed)
    if factory_id == "1":
        return repo.first()
    return None


def publish_event(event: DomainEvent) -> None:
    """Publish a domain event on the bus without blocking the caller."""
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(event_bus.publish(event))
    except RuntimeError:
        # No running event loop (e.g. called from synchronous code paths):
        # publish synchronously.
        asyncio.run(event_bus.publish(event))
