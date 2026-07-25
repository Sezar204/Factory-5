import logging
from datetime import datetime
from uuid import uuid4

from src.core.event_bus import event_bus
from src.domain.models.events import (
    DecisionApprovedEvent,
    DecisionRejectedEvent,
    AlertTriggeredEvent,
    TaskCreatedEvent,
    RuleTriggeredEvent,
    InsightGeneratedEvent,
    RecommendationGeneratedEvent,
    ImportCompletedEvent,
    OperationalModelUpdatedEvent,
)

logger = logging.getLogger(__name__)


async def handle_decision_approved(event: DecisionApprovedEvent):
    """Saga: When decision is approved, create tasks."""
    logger.info(f"📋 Decision {event.payload['decision_id']} approved. Creating tasks...")

    # Here you would create tasks based on the decision
    # This is a simplified example

    # Create a task for the decision
    task_id = str(uuid4())
    logger.info(f"  ✅ Task created: {task_id} for decision {event.payload['decision_id']}")

    # Publish TaskCreated event
    from src.domain.models.events import TaskCreatedEvent
    task_event = TaskCreatedEvent(
        task_id=task_id,
        factory_id=event.payload['factory_id'],
        decision_id=event.payload['decision_id'],
        title=f"Execute: {event.payload.get('title', 'Decision')}",
        priority=event.payload.get('priority', 'p3'),
    )
    await event_bus.publish(task_event)


async def handle_decision_rejected(event: DecisionRejectedEvent):
    """Saga: When decision is rejected, log and notify."""
    logger.info(f"❌ Decision {event.payload['decision_id']} rejected. Reason: {event.payload.get('reason', 'No reason provided')}")


async def handle_alert_triggered(event: AlertTriggeredEvent):
    """Saga: When alert is triggered, create notification."""
    logger.info(f"🔔 Alert {event.payload['alert_id']} triggered: {event.payload['title']}")

    # If high severity, create task
    if event.payload.get('severity') in ['high', 'critical']:
        logger.info(f"  ⚠️ High severity alert, creating task...")
        # Create task for high severity alert


async def handle_task_created(event: TaskCreatedEvent):
    """Saga: When task is created, notify assignee."""
    logger.info(f"📌 Task created: {event.payload['title']} (Priority: {event.payload.get('priority', 'medium')})")


async def handle_rule_triggered(event: RuleTriggeredEvent):
    """Saga: When rule triggers, execute actions."""
    logger.info(f"⚡ Rule triggered: {event.payload['name']} for factory {event.payload['factory_id']}")


async def handle_insight_generated(event: InsightGeneratedEvent):
    """Saga: When insight is generated, process it."""
    logger.info(f"💡 Insight generated: {event.payload['title']} (Confidence: {event.payload.get('confidence', 0)}%)")


async def handle_recommendation_generated(event: RecommendationGeneratedEvent):
    """Saga: When recommendation is generated, notify user."""
    logger.info(f"💡 Recommendation generated: {event.payload['title']} (Confidence: {event.payload.get('confidence', 0)}%)")


async def handle_import_completed(event: ImportCompletedEvent):
    """Saga: When import completes, update operational model."""
    logger.info(f"📥 Import completed: {event.payload['records_imported']} records for factory {event.payload['factory_id']}")

    # Trigger operational model update
    operational_event = OperationalModelUpdatedEvent(
        factory_id=event.payload['factory_id'],
        version=1
    )
    await event_bus.publish(operational_event)


async def handle_operational_model_updated(event: OperationalModelUpdatedEvent):
    """Saga: When operational model updates, notify analytics."""
    logger.info(f"🧠 Operational model updated for factory {event.payload['factory_id']} (Version: {event.payload.get('version', 1)})")


# Register all handlers with the event bus
event_bus.register("decision.approved", handle_decision_approved)
event_bus.register("decision.rejected", handle_decision_rejected)
event_bus.register("alert.triggered", handle_alert_triggered)
event_bus.register("task.created", handle_task_created)
event_bus.register("rule.triggered", handle_rule_triggered)
event_bus.register("insight.generated", handle_insight_generated)
event_bus.register("recommendation.generated", handle_recommendation_generated)
event_bus.register("import.completed", handle_import_completed)
event_bus.register("operational_model.updated", handle_operational_model_updated)

logger.info("✅ Event handlers registered successfully")