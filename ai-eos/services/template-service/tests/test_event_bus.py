import pytest
import asyncio
from src.core.event_bus import event_bus
from src.domain.models.events import (
    DecisionCreatedEvent,
    AlertTriggeredEvent,
    TaskCreatedEvent,
)


async def test_event_bus():
    """Test event bus functionality."""
    received_events = []

    async def test_handler(event):
        received_events.append(event.event_type)

    # Register test handler
    event_bus.register("test.event", test_handler)

    # Create test event
    event = DecisionCreatedEvent(
        decision_id="test-123",
        factory_id="factory-1",
        title="Test Decision",
        priority="p2",
        source="user"
    )

    # Publish event
    await event_bus.publish(event)

    # Check that event was received
    assert "test.event" in [e.event_type for e in event_bus.get_outbox_events()]

    # Process outbox
    processed = await event_bus.process_outbox()

    # Check that event was processed
    assert len(processed) > 0