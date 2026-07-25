from src.core.event_bus import event_bus, DomainEvent
from src.core.rules_engine import rules_engine
import logging

logger = logging.getLogger(__name__)

async def decision_approved_handler(event: DomainEvent):
    """Saga: When decision is approved, create tasks."""
    logger.info(f"Decision {event.payload['decision_id']} approved. Creating tasks...")
    # Get decision details from payload
    # Create tasks based on decision
    
    # Example: Create task
    task = {
        "id": "task-" + str(uuid4()),
        "decision_id": event.payload.get("decision_id"),
        "title": f"Execute decision: {event.payload.get('title')}",
        "status": "created",
        "priority": event.payload.get("priority", "medium"),
        "created_at": datetime.utcnow().isoformat(),
    }
    # Save task
    # Publish TaskCreated event
    logger.info(f"Task created: {task['id']}")

async def alert_triggered_handler(event: DomainEvent):
    """Saga: When alert is triggered, create notification and optionally task."""
    logger.info(f"Alert {event.payload['alert_id']} triggered. Processing...")
    # Create notification
    # Check severity
    if event.payload.get("severity") in ["high", "critical"]:
        # Create task for high severity alerts
        logger.info(f"High severity alert, creating task...")

async def rule_triggered_handler(event: DomainEvent):
    """Saga: When rule triggers, evaluate actions."""
    logger.info(f"Rule {event.payload['rule_id']} triggered. Executing actions...")
    # Execute rule actions

# Register handlers with event bus
event_bus.register("DecisionApproved", decision_approved_handler)
event_bus.register("AlertTriggered", alert_triggered_handler)
event_bus.register("RuleTriggered", rule_triggered_handler)