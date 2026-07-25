from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

@dataclass
class DecisionCreated:
    decision_id: UUID
    factory_id: UUID
    title: str
    priority: str
    source: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class DecisionApproved:
    decision_id: UUID
    approved_by: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class DecisionExecuted:
    decision_id: UUID
    executed_at: datetime = datetime.utcnow()

@dataclass
class DecisionClosed:
    decision_id: UUID
    outcome: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class AlertTriggered:
    alert_id: UUID
    rule_id: UUID
    title: str
    severity: str
    factory_id: UUID
    timestamp: datetime = datetime.utcnow()

@dataclass
class AlertAcknowledged:
    alert_id: UUID
    acknowledged_by: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class AlertResolved:
    alert_id: UUID
    resolved_by: str
    notes: Optional[str] = None
    timestamp: datetime = datetime.utcnow()

@dataclass
class TaskCreated:
    task_id: UUID
    decision_id: Optional[UUID]
    title: str
    priority: str
    factory_id: UUID
    timestamp: datetime = datetime.utcnow()

@dataclass
class TaskCompleted:
    task_id: UUID
    completed_by: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class RuleTriggered:
    rule_id: UUID
    factory_id: UUID
    name: str
    timestamp: datetime = datetime.utcnow()

@dataclass
class InsightGenerated:
    insight_id: UUID
    factory_id: UUID
    title: str
    type: str
    confidence: float
    timestamp: datetime = datetime.utcnow()

@dataclass
class RecommendationGenerated:
    recommendation_id: UUID
    factory_id: UUID
    title: str
    confidence: float
    timestamp: datetime = datetime.utcnow()

@dataclass
class ReportGenerated:
    report_id: str
    name: str
    factory_id: UUID
    timestamp: datetime = datetime.utcnow()