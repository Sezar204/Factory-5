from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class DomainEvent(BaseModel):
    """Base domain event."""
    id: UUID = Field(default_factory=uuid4)
    event_type: str
    aggregate_id: str
    aggregate_type: str
    payload: Dict[str, Any]
    occurred_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    user_id: Optional[str] = None


class OutboxEvent(BaseModel):
    """Outbox event for reliable publishing."""
    id: UUID = Field(default_factory=uuid4)
    event_type: str
    aggregate_id: str
    aggregate_type: str
    payload: Dict[str, Any]
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    retry_count: int = 0
    error_message: Optional[str] = None


class InboxEvent(BaseModel):
    """Inbox event for duplicate detection."""
    id: UUID = Field(default_factory=uuid4)
    event_type: str
    aggregate_id: str
    payload: Dict[str, Any]
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    received_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    processed: bool = False


# ==== Domain Events ====

class DecisionCreatedEvent(DomainEvent):
    def __init__(self, decision_id: str, factory_id: str, title: str, priority: str, source: str, user_id: Optional[str] = None):
        super().__init__(
            event_type="decision.created",
            aggregate_id=decision_id,
            aggregate_type="decision",
            payload={
                "decision_id": decision_id,
                "factory_id": factory_id,
                "title": title,
                "priority": priority,
                "source": source,
                "user_id": user_id
            },
            user_id=user_id
        )


class DecisionApprovedEvent(DomainEvent):
    def __init__(self, decision_id: str, factory_id: str, approved_by: str):
        super().__init__(
            event_type="decision.approved",
            aggregate_id=decision_id,
            aggregate_type="decision",
            payload={
                "decision_id": decision_id,
                "factory_id": factory_id,
                "approved_by": approved_by
            },
            user_id=approved_by
        )


class DecisionRejectedEvent(DomainEvent):
    def __init__(self, decision_id: str, factory_id: str, rejected_by: str, reason: str):
        super().__init__(
            event_type="decision.rejected",
            aggregate_id=decision_id,
            aggregate_type="decision",
            payload={
                "decision_id": decision_id,
                "factory_id": factory_id,
                "rejected_by": rejected_by,
                "reason": reason
            },
            user_id=rejected_by
        )


class DecisionClosedEvent(DomainEvent):
    def __init__(self, decision_id: str, factory_id: str, outcome: str):
        super().__init__(
            event_type="decision.closed",
            aggregate_id=decision_id,
            aggregate_type="decision",
            payload={
                "decision_id": decision_id,
                "factory_id": factory_id,
                "outcome": outcome
            }
        )


class AlertTriggeredEvent(DomainEvent):
    def __init__(self, alert_id: str, factory_id: str, rule_id: str, title: str, severity: str):
        super().__init__(
            event_type="alert.triggered",
            aggregate_id=alert_id,
            aggregate_type="alert",
            payload={
                "alert_id": alert_id,
                "factory_id": factory_id,
                "rule_id": rule_id,
                "title": title,
                "severity": severity
            }
        )


class AlertAcknowledgedEvent(DomainEvent):
    def __init__(self, alert_id: str, factory_id: str, acknowledged_by: str):
        super().__init__(
            event_type="alert.acknowledged",
            aggregate_id=alert_id,
            aggregate_type="alert",
            payload={
                "alert_id": alert_id,
                "factory_id": factory_id,
                "acknowledged_by": acknowledged_by
            },
            user_id=acknowledged_by
        )


class AlertResolvedEvent(DomainEvent):
    def __init__(self, alert_id: str, factory_id: str, resolved_by: str, notes: Optional[str] = None):
        super().__init__(
            event_type="alert.resolved",
            aggregate_id=alert_id,
            aggregate_type="alert",
            payload={
                "alert_id": alert_id,
                "factory_id": factory_id,
                "resolved_by": resolved_by,
                "notes": notes
            },
            user_id=resolved_by
        )


class TaskCreatedEvent(DomainEvent):
    def __init__(self, task_id: str, factory_id: str, decision_id: Optional[str], title: str, priority: str):
        super().__init__(
            event_type="task.created",
            aggregate_id=task_id,
            aggregate_type="task",
            payload={
                "task_id": task_id,
                "factory_id": factory_id,
                "decision_id": decision_id,
                "title": title,
                "priority": priority
            }
        )


class TaskCompletedEvent(DomainEvent):
    def __init__(self, task_id: str, factory_id: str, completed_by: str):
        super().__init__(
            event_type="task.completed",
            aggregate_id=task_id,
            aggregate_type="task",
            payload={
                "task_id": task_id,
                "factory_id": factory_id,
                "completed_by": completed_by
            },
            user_id=completed_by
        )


class RuleTriggeredEvent(DomainEvent):
    def __init__(self, rule_id: str, factory_id: str, name: str, context: Dict[str, Any]):
        super().__init__(
            event_type="rule.triggered",
            aggregate_id=rule_id,
            aggregate_type="rule",
            payload={
                "rule_id": rule_id,
                "factory_id": factory_id,
                "name": name,
                "context": context
            }
        )


class InsightGeneratedEvent(DomainEvent):
    def __init__(self, insight_id: str, factory_id: str, title: str, insight_type: str, confidence: float):
        super().__init__(
            event_type="insight.generated",
            aggregate_id=insight_id,
            aggregate_type="insight",
            payload={
                "insight_id": insight_id,
                "factory_id": factory_id,
                "title": title,
                "type": insight_type,
                "confidence": confidence
            }
        )


class RecommendationGeneratedEvent(DomainEvent):
    def __init__(self, recommendation_id: str, factory_id: str, title: str, confidence: float):
        super().__init__(
            event_type="recommendation.generated",
            aggregate_id=recommendation_id,
            aggregate_type="recommendation",
            payload={
                "recommendation_id": recommendation_id,
                "factory_id": factory_id,
                "title": title,
                "confidence": confidence
            }
        )


class ReportGeneratedEvent(DomainEvent):
    def __init__(self, report_id: str, factory_id: str, name: str, report_type: str):
        super().__init__(
            event_type="report.generated",
            aggregate_id=report_id,
            aggregate_type="report",
            payload={
                "report_id": report_id,
                "factory_id": factory_id,
                "name": name,
                "type": report_type
            }
        )


class ImportCompletedEvent(DomainEvent):
    def __init__(self, import_batch_id: str, factory_id: str, records_imported: int):
        super().__init__(
            event_type="import.completed",
            aggregate_id=import_batch_id,
            aggregate_type="import_batch",
            payload={
                "import_batch_id": import_batch_id,
                "factory_id": factory_id,
                "records_imported": records_imported
            }
        )


class OperationalModelUpdatedEvent(DomainEvent):
    def __init__(self, factory_id: str, version: int):
        super().__init__(
            event_type="operational_model.updated",
            aggregate_id=factory_id,
            aggregate_type="operational_model",
            payload={
                "factory_id": factory_id,
                "version": version
            }
        )