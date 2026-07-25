from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from enum import Enum

# ============================================================
# Import Event Bus
# ============================================================
from src.core.event_bus import event_bus
from src.domain.models.events import (
    DecisionCreatedEvent,
    DecisionApprovedEvent,
    DecisionRejectedEvent,
    DecisionClosedEvent,
)


class DecisionStatus(str, Enum):
    DETECTED = "detected"
    ANALYZED = "analyzed"
    GENERATED = "generated"
    REVIEWED = "reviewed"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTING = "executing"
    COMPLETED = "completed"
    EVALUATED = "evaluated"
    CLOSED = "closed"


class DecisionPriority(str, Enum):
    P1 = "p1"  # Critical
    P2 = "p2"  # High
    P3 = "p3"  # Medium
    P4 = "p4"  # Low


class DecisionSource(str, Enum):
    AI = "ai"
    RULE = "rule"
    USER = "user"
    IMPORTED = "imported"
    EXTERNAL = "external"
    EMERGENCY = "emergency"


class RecommendationStatus(str, Enum):
    GENERATED = "generated"
    REVIEWED = "reviewed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"
    SUPERSEDED = "superseded"


class TaskStatus(str, Enum):
    CREATED = "created"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    VERIFIED = "verified"


class Evidence(BaseModel):
    """Evidence supporting a decision."""
    id: UUID = Field(default_factory=uuid4)
    type: str  # insight, rule, data, report
    reference_id: str
    description: str
    confidence: float = Field(ge=0, le=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Explanation(BaseModel):
    """Explanation for a recommendation or decision."""
    why: str
    evidence: List[UUID] = []
    applied_rules: List[UUID] = []
    applied_policies: List[UUID] = []
    confidence: float = Field(ge=0, le=100)
    alternatives_considered: List[str] = []
    assumptions: List[str] = []
    reasoning_engine_version: str = "1.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class Decision(BaseModel):
    """Decision aggregate root."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    version: int = 1
    
    # Basic info
    title: str
    description: str
    priority: DecisionPriority = DecisionPriority.P3
    status: DecisionStatus = DecisionStatus.DETECTED
    source: DecisionSource = DecisionSource.USER
    
    # Supporting data
    evidence: List[Evidence] = []
    explanation: Optional[Explanation] = None
    confidence_score: float = Field(default=0.0, ge=0, le=100)
    
    # Impact
    expected_impact: Dict[str, Any] = {}
    actual_impact: Optional[Dict[str, Any]] = None
    
    # Review & Approval
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    review_notes: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejected_by: Optional[str] = None
    rejected_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    # Execution
    executed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    evaluated_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    
    # Related
    recommendation_id: Optional[UUID] = None
    task_ids: List[UUID] = []
    outcome_id: Optional[UUID] = None
    
    # Audit
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    audit_trail: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}

    def add_audit_entry(self, action: str, details: Dict[str, Any]) -> None:
        """Add an audit entry to the decision."""
        self.audit_trail.append({
            "action": action,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        })
        self.updated_at = datetime.utcnow()

    def can_transition_to(self, new_status: DecisionStatus) -> bool:
        """Check if transition to new status is allowed."""
        transitions = {
            DecisionStatus.DETECTED: [DecisionStatus.ANALYZED, DecisionStatus.REJECTED],
            DecisionStatus.ANALYZED: [DecisionStatus.GENERATED, DecisionStatus.REJECTED],
            DecisionStatus.GENERATED: [DecisionStatus.REVIEWED, DecisionStatus.REJECTED],
            DecisionStatus.REVIEWED: [DecisionStatus.APPROVED, DecisionStatus.REJECTED],
            DecisionStatus.APPROVED: [DecisionStatus.EXECUTING, DecisionStatus.REJECTED],
            DecisionStatus.EXECUTING: [DecisionStatus.COMPLETED],
            DecisionStatus.COMPLETED: [DecisionStatus.EVALUATED],
            DecisionStatus.EVALUATED: [DecisionStatus.CLOSED],
            DecisionStatus.REJECTED: [],
            DecisionStatus.CLOSED: [],
        }
        return new_status in transitions.get(self.status, [])

    def approve(self, approved_by: str) -> None:
        """Approve the decision and publish event."""
        if not self.can_transition_to(DecisionStatus.APPROVED):
            raise ValueError(f"Cannot approve from {self.status}")
        
        self.status = DecisionStatus.APPROVED
        self.approved_by = approved_by
        self.approved_at = datetime.utcnow()
        self.add_audit_entry("approved", {"by": approved_by})
        
        # ============================================================
        # 🔔 PUBLISH DecisionApprovedEvent
        # ============================================================
        import asyncio
        event = DecisionApprovedEvent(
            decision_id=str(self.id),
            factory_id=str(self.factory_id),
            approved_by=approved_by
        )
        asyncio.create_task(event_bus.publish(event))

    def reject(self, rejected_by: str, reason: str) -> None:
        """Reject the decision."""
        if not self.can_transition_to(DecisionStatus.REJECTED):
            raise ValueError(f"Cannot reject from {self.status}")
        
        self.status = DecisionStatus.REJECTED
        self.rejected_by = rejected_by
        self.rejected_at = datetime.utcnow()
        self.rejection_reason = reason
        self.add_audit_entry("rejected", {"by": rejected_by, "reason": reason})
        
        # ============================================================
        # 🔔 PUBLISH DecisionRejectedEvent
        # ============================================================
        import asyncio
        event = DecisionRejectedEvent(
            decision_id=str(self.id),
            factory_id=str(self.factory_id),
            rejected_by=rejected_by,
            reason=reason
        )
        asyncio.create_task(event_bus.publish(event))

    def close(self, outcome: str) -> None:
        """Close the decision."""
        if not self.can_transition_to(DecisionStatus.CLOSED):
            raise ValueError(f"Cannot close from {self.status}")
        
        self.status = DecisionStatus.CLOSED
        self.closed_at = datetime.utcnow()
        self.add_audit_entry("closed", {"outcome": outcome})
        
        # ============================================================
        # 🔔 PUBLISH DecisionClosedEvent
        # ============================================================
        import asyncio
        event = DecisionClosedEvent(
            decision_id=str(self.id),
            factory_id=str(self.factory_id),
            outcome=outcome
        )
        asyncio.create_task(event_bus.publish(event))


class Recommendation(BaseModel):
    """Recommendation aggregate."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    version: int = 1
    
    title: str
    description: str
    confidence: float = Field(ge=0, le=100)
    reasoning: str
    
    # Relationships
    derived_from_insights: List[UUID] = []
    explanation: Explanation
    
    # Status
    status: RecommendationStatus = RecommendationStatus.GENERATED
    
    # Review
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    review_notes: Optional[str] = None
    
    # Acceptance
    accepted_at: Optional[datetime] = None
    decision_id: Optional[UUID] = None
    
    # Rejection
    rejected_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    
    # Expiry / Superseding
    expired_at: Optional[datetime] = None
    superseded_by: Optional[UUID] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}


class Task(BaseModel):
    """Task aggregate."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    version: int = 1
    
    title: str
    description: str
    priority: DecisionPriority = DecisionPriority.P3
    status: TaskStatus = TaskStatus.CREATED
    
    # Relationships
    decision_id: Optional[UUID] = None
    alert_id: Optional[UUID] = None
    
    # Assignment
    assigned_to: Optional[str] = None
    assigned_at: Optional[datetime] = None
    
    # Dates
    due_date: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    verified_at: Optional[datetime] = None
    
    # Verification
    verified_by: Optional[str] = None
    verification_notes: Optional[str] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}