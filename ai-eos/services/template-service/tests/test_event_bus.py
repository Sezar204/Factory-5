import pytest
import asyncio
from src.core.event_bus import event_bus
from src.domain.models.events import (
    DecisionCreatedEvent,
    AlertTriggeredEvent,
    TaskCreatedEvent,
)


@pytest.mark.asyncio
async def test_event_bus():
    """Test event bus functionality."""
    received_events = []

    async def test_handler(event):
        received_events.append(event.event_type)

    # Register test handler for the event type we are about to publish
    event_bus.register("decision.created", test_handler)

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

    # Check that the event was stored in the outbox
    assert "decision.created" in [e.event_type for e in event_bus.get_outbox_events()]

    # Process outbox
    processed = await event_bus.process_outbox()

    # Check that events were processed
    assert len(processed) > 0

    # Check that the registered handler actually received the event
    assert "decision.created" in received_events