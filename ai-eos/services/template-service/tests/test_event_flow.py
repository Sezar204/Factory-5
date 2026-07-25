import pytest
import asyncio
from uuid import uuid4
from datetime import datetime

from src.core.event_bus import event_bus
from src.core.event_handlers import *
from src.domain.models.events import (
    DecisionCreatedEvent,
    DecisionApprovedEvent,
    DecisionRejectedEvent,
    DecisionClosedEvent,
    AlertTriggeredEvent,
    TaskCreatedEvent,
    ImportCompletedEvent,
    OperationalModelUpdatedEvent,
)


@pytest.mark.asyncio
async def test_decision_flow():
    """Test the full decision lifecycle with events."""
    
    # Reset event bus
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    
    # Register handlers
    from src.core.event_handlers import handle_decision_approved, handle_decision_rejected
    event_bus.register("decision.approved", handle_decision_approved)
    event_bus.register("decision.rejected", handle_decision_rejected)
    
    decision_id = str(uuid4())
    factory_id = "1"
    
    print("\n" + "="*60)
    print("🔬 TEST: Decision Flow with Events")
    print("="*60)
    
    # 1. Create Decision
    print("\n📋 1. Creating Decision...")
    create_event = DecisionCreatedEvent(
        decision_id=decision_id,
        factory_id=factory_id,
        title="Increase Production by 15%",
        priority="p2",
        source="ai"
    )
    await event_bus.publish(create_event)
    
    # Check outbox
    outbox = event_bus.get_outbox_events()
    print(f"   ✅ Event stored in outbox: {len(outbox)} events")
    assert len(outbox) == 1
    assert outbox[0].event_type == "decision.created"
    
    # 2. Approve Decision
    print("\n✅ 2. Approving Decision...")
    approve_event = DecisionApprovedEvent(
        decision_id=decision_id,
        factory_id=factory_id,
        approved_by="admin"
    )
    await event_bus.publish(approve_event)
    
    # Process outbox
    processed = await event_bus.process_outbox()
    print(f"   ✅ Processed {len(processed)} events from outbox")
    assert len(processed) > 0
    
    # Check that DecisionApproved event was processed
    approved_events = [e for e in processed if e.event_type == "decision.approved"]
    assert len(approved_events) == 1
    
    print("\n" + "="*60)
    print("✅ Test Passed: Decision flow with events works!")
    print("="*60)


@pytest.mark.asyncio
async def test_alert_flow():
    """Test the alert flow with events."""
    
    print("\n" + "="*60)
    print("🔬 TEST: Alert Flow with Events")
    print("="*60)
    
    # Reset event bus
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    
    # Register handler
    from src.core.event_handlers import handle_alert_triggered
    event_bus.register("alert.triggered", handle_alert_triggered)
    
    alert_id = str(uuid4())
    factory_id = "1"
    rule_id = str(uuid4())
    
    print("\n🔔 1. Triggering Alert...")
    alert_event = AlertTriggeredEvent(
        alert_id=alert_id,
        factory_id=factory_id,
        rule_id=rule_id,
        title="Critical Inventory Alert",
        severity="high"
    )
    await event_bus.publish(alert_event)
    
    # Process outbox
    processed = await event_bus.process_outbox()
    print(f"   ✅ Processed {len(processed)} events")
    
    # Check that AlertTriggered event was processed
    alert_events = [e for e in processed if e.event_type == "alert.triggered"]
    assert len(alert_events) == 1
    
    print("\n" + "="*60)
    print("✅ Test Passed: Alert flow with events works!")
    print("="*60)


@pytest.mark.asyncio
async def test_import_flow():
    """Test the import flow with events."""
    
    print("\n" + "="*60)
    print("🔬 TEST: Import Flow with Events")
    print("="*60)
    
    # Reset event bus
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    
    # Register handlers
    from src.core.event_handlers import handle_import_completed, handle_operational_model_updated
    event_bus.register("import.completed", handle_import_completed)
    event_bus.register("operational_model.updated", handle_operational_model_updated)
    
    import_batch_id = str(uuid4())
    factory_id = "1"
    
    print("\n📥 1. Completing Import...")
    import_event = ImportCompletedEvent(
        import_batch_id=import_batch_id,
        factory_id=factory_id,
        records_imported=150
    )
    await event_bus.publish(import_event)
    
    # Process outbox
    processed = await event_bus.process_outbox()
    print(f"   ✅ Processed {len(processed)} events")
    
    # Check that ImportCompleted event was processed
    import_events = [e for e in processed if e.event_type == "import.completed"]
    assert len(import_events) == 1
    
    # Check that OperationalModelUpdated event was triggered
    operational_events = [e for e in processed if e.event_type == "operational_model.updated"]
    assert len(operational_events) >= 1
    
    print("\n" + "="*60)
    print("✅ Test Passed: Import flow with events works!")
    print("="*60)


@pytest.mark.asyncio
async def test_outbox_inbox():
    """Test outbox/inbox reliability."""
    
    print("\n" + "="*60)
    print("🔬 TEST: Outbox/Inbox Reliability")
    print("="*60)
    
    # Reset event bus
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    
    # Register handler
    async def test_handler(event):
        print(f"   ✅ Received event: {event.event_type}")
    
    event_bus.register("test.event", test_handler)
    
    # Create test events
    print("\n📦 1. Creating Outbox Events...")
    for i in range(5):
        event = DecisionCreatedEvent(
            decision_id=str(uuid4()),
            factory_id="1",
            title=f"Test Decision {i+1}",
            priority="p2",
            source="user"
        )
        await event_bus.publish(event)
    
    # Get outbox events
    outbox = event_bus.get_outbox_events()
    print(f"   ✅ {len(outbox)} events in outbox")
    
    # Process outbox
    print("\n📤 2. Processing Outbox...")
    processed = await event_bus.process_outbox()
    print(f"   ✅ Processed {len(processed)} events")
    
    # Check that all events were processed
    assert len(processed) == 5
    
    print("\n" + "="*60)
    print("✅ Test Passed: Outbox/Inbox reliability works!")
    print("="*60)


if __name__ == "__main__":
    print("\n" + "🚀"*30)
    print("RUNNING EVENT FLOW TESTS")
    print("🚀"*30 + "\n")
    
    # Run tests
    asyncio.run(test_decision_flow())
    asyncio.run(test_alert_flow())
    asyncio.run(test_import_flow())
    asyncio.run(test_outbox_inbox())
    
    print("\n" + "🎉"*30)
    print("ALL TESTS PASSED!")
    print("🎉"*30 + "\n")