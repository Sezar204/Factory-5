import asyncio
import logging
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime
from uuid import uuid4

from src.domain.models.events import DomainEvent, OutboxEvent, InboxEvent

logger = logging.getLogger(__name__)


class EventBus:
    """Event bus for publishing and handling domain events."""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._outbox: List[OutboxEvent] = []
        self._inbox: List[InboxEvent] = []
        self._is_processing_outbox = False

    def register(self, event_type: str, handler: Callable) -> None:
        """Register a handler for an event type."""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
        logger.info(f"Handler registered for {event_type}")

    def unregister(self, event_type: str, handler: Callable) -> None:
        """Unregister a handler."""
        if event_type in self._handlers:
            try:
                self._handlers[event_type].remove(handler)
            except ValueError:
                pass

    async def publish(self, event: DomainEvent) -> None:
        """Publish an event to the bus."""
        # Store in outbox
        outbox_event = OutboxEvent(
            event_type=event.event_type,
            aggregate_id=event.aggregate_id,
            aggregate_type=event.aggregate_type,
            payload=event.payload,
            correlation_id=event.correlation_id,
            causation_id=event.causation_id,
        )
        self._outbox.append(outbox_event)
        logger.info(f"Event stored in outbox: {event.event_type} ({event.id})")

        # Process immediately
        await self._process_event(event)

    async def _process_event(self, event: DomainEvent) -> None:
        """Process an event with registered handlers."""
        if event.event_type in self._handlers:
            for handler in self._handlers[event.event_type]:
                try:
                    await handler(event)
                except Exception as e:
                    logger.error(f"Error in handler for {event.event_type}: {e}")

    async def process_outbox(self) -> List[OutboxEvent]:
        """Process all events in the outbox."""
        if self._is_processing_outbox:
            return []

        self._is_processing_outbox = True
        processed = []

        try:
            # Get unprocessed events
            unprocessed = [e for e in self._outbox if e.processed_at is None]

            for event in unprocessed:
                try:
                    # Convert to DomainEvent and process
                    domain_event = DomainEvent(
                        id=event.id,
                        event_type=event.event_type,
                        aggregate_id=event.aggregate_id,
                        aggregate_type=event.aggregate_type,
                        payload=event.payload,
                        correlation_id=event.correlation_id,
                        causation_id=event.causation_id,
                    )
                    await self._process_event(domain_event)

                    # Mark as processed
                    event.processed_at = datetime.utcnow()
                    processed.append(event)
                    logger.info(f"Outbox event processed: {event.event_type} ({event.id})")

                except Exception as e:
                    event.retry_count += 1
                    event.error_message = str(e)
                    logger.error(f"Failed to process outbox event {event.id}: {e}")

        finally:
            self._is_processing_outbox = False

        return processed

    def receive(self, event: InboxEvent) -> None:
        """Receive an event (from external system)."""
        # Check if already processed
        for e in self._inbox:
            if e.id == event.id:
                logger.info(f"Duplicate event received: {event.id}")
                return

        self._inbox.append(event)
        logger.info(f"Event received in inbox: {event.event_type} ({event.id})")

    def get_outbox_events(self, unprocessed_only: bool = True) -> List[OutboxEvent]:
        """Get outbox events."""
        if unprocessed_only:
            return [e for e in self._outbox if e.processed_at is None]
        return self._outbox.copy()

    def get_inbox_events(self) -> List[InboxEvent]:
        """Get inbox events."""
        return self._inbox.copy()

    def clear_outbox(self, processed: bool = True) -> None:
        """Clear processed outbox events."""
        if processed:
            self._outbox = [e for e in self._outbox if e.processed_at is None]
        else:
            self._outbox = []


# Global event bus instance
event_bus = EventBus()