"""Decision context — use cases for Decisions, Recommendations and Tasks.

Human-in-the-Loop (principle #1): nothing executes automatically. Status
changes always go through the domain state machine
(``Decision.can_transition_to``); this service orchestrates persistence,
audit entries and event publication around it.
"""

import logging
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from src.application.helpers import publish_event
from src.application.schemas import DecisionCreate, RecommendationCreate, TaskCreate
from src.domain.models.decision import (
    Decision,
    DecisionPriority,
    DecisionSource,
    DecisionStatus,
    Explanation,
    Recommendation,
    RecommendationStatus,
    Task,
    TaskStatus,
)
from src.domain.models.events import (
    DecisionApprovedEvent,
    DecisionClosedEvent,
    DecisionCreatedEvent,
    DecisionRejectedEvent,
    RecommendationGeneratedEvent,
    TaskCompletedEvent,
    TaskCreatedEvent,
)
from src.infrastructure.repositories import (
    DecisionRepository,
    RecommendationRepository,
    TaskRepository,
)

logger = logging.getLogger(__name__)


class DomainError(Exception):
    """Raised when a use case violates a domain rule (HTTP 400)."""


class NotFoundError(Exception):
    """Raised when an aggregate does not exist within the factory (HTTP 404)."""


class DecisionService:
    """Commands and queries for decisions within one factory."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.repo = DecisionRepository(session)

    # ---------------- Queries ----------------

    def list_decisions(self) -> List[Decision]:
        return self.repo.list_by_factory(self.factory_id)

    def get_decision(self, decision_id: UUID) -> Decision:
        decision = self.repo.get_for_factory(self.factory_id, decision_id)
        if decision is None:
            raise NotFoundError("Decision not found")
        return decision

    # ---------------- Commands ----------------

    def create_decision(self, payload: DecisionCreate) -> Decision:
        decision = Decision(**payload.model_dump(), factory_id=self.factory_id)
        decision.add_audit_entry("created", {"source": payload.source.value})
        self.repo.add(decision)

        publish_event(DecisionCreatedEvent(
            decision_id=str(decision.id),
            factory_id=str(decision.factory_id),
            title=decision.title,
            priority=decision.priority.value,
            source=decision.source.value,
        ))
        logger.info(f"Decision created: {decision.title} ({decision.id})")
        return decision

    def transition_decision(self, decision_id: UUID, new_status: DecisionStatus) -> Decision:
        decision = self.get_decision(decision_id)

        if not decision.can_transition_to(new_status):
            raise DomainError(f"Cannot transition from {decision.status} to {new_status}")

        old_status = decision.status
        decision.status = new_status
        decision.add_audit_entry(
            "status_transition",
            {"from": old_status.value, "to": new_status.value},
        )
        if new_status == DecisionStatus.COMPLETED:
            decision.completed_at = datetime.now(timezone.utc)
        elif new_status == DecisionStatus.EVALUATED:
            decision.evaluated_at = datetime.now(timezone.utc)
        elif new_status == DecisionStatus.CLOSED:
            decision.closed_at = datetime.now(timezone.utc)
        elif new_status == DecisionStatus.EXECUTING:
            decision.executed_at = datetime.now(timezone.utc)
        self.repo.update(decision)

        if new_status == DecisionStatus.APPROVED:
            publish_event(DecisionApprovedEvent(
                decision_id=str(decision.id),
                factory_id=str(self.factory_id),
                approved_by=decision.approved_by or "system",
            ))
        elif new_status == DecisionStatus.REJECTED:
            publish_event(DecisionRejectedEvent(
                decision_id=str(decision.id),
                factory_id=str(self.factory_id),
                rejected_by=decision.rejected_by or "system",
                reason=decision.rejection_reason or "No reason provided",
            ))
        elif new_status == DecisionStatus.CLOSED:
            publish_event(DecisionClosedEvent(
                decision_id=str(decision.id),
                factory_id=str(self.factory_id),
                outcome=decision.status.value,
            ))
        return decision

    def approve_decision(self, decision_id: UUID, approved_by: str) -> Decision:
        """Approve a decision as a single human action.

        The full lifecycle (detected -> analyzed -> generated -> reviewed ->
        approved) is walked here through *legal* transitions only, because a
        human approver explicitly performs the review-and-approve in one
        step (Human-in-the-Loop). If the decision is in a state from which
        APPROVED cannot be reached, a DomainError is raised.
        """
        decision = self.get_decision(decision_id)

        forward_path = [
            DecisionStatus.ANALYZED,
            DecisionStatus.GENERATED,
            DecisionStatus.REVIEWED,
            DecisionStatus.APPROVED,
        ]
        if decision.status == DecisionStatus.APPROVED:
            raise DomainError("Decision is already approved")
        if decision.status not in (
            DecisionStatus.DETECTED,
            DecisionStatus.ANALYZED,
            DecisionStatus.GENERATED,
            DecisionStatus.REVIEWED,
        ):
            raise DomainError(f"Cannot approve decision in {decision.status} status")

        for next_status in forward_path:
            if decision.status == DecisionStatus.APPROVED:
                break
            if not decision.can_transition_to(next_status):
                continue
            old_status = decision.status
            decision.status = next_status
            decision.add_audit_entry(
                "status_transition",
                {"from": old_status.value, "to": next_status.value},
            )
            if next_status == DecisionStatus.REVIEWED:
                decision.reviewed_by = approved_by
                decision.reviewed_at = datetime.now(timezone.utc)

        if decision.status != DecisionStatus.APPROVED:
            raise DomainError(f"Cannot approve decision in {decision.status} status")

        decision.approved_by = approved_by
        decision.approved_at = datetime.now(timezone.utc)
        decision.add_audit_entry("approved", {"by": approved_by})
        self.repo.update(decision)

        publish_event(DecisionApprovedEvent(
            decision_id=str(decision.id),
            factory_id=str(self.factory_id),
            approved_by=approved_by,
        ))
        logger.info(f"Decision approved: {decision.id} by {approved_by}")
        return decision


class RecommendationService:
    """Commands and queries for recommendations within one factory."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.repo = RecommendationRepository(session)
        self.decision_repo = DecisionRepository(session)

    def list_recommendations(self) -> List[Recommendation]:
        return self.repo.list_by_factory(self.factory_id)

    def create_recommendation(self, payload: RecommendationCreate) -> Recommendation:
        data = payload.model_dump()
        if data.get("explanation") is None:
            data["explanation"] = Explanation(
                why=payload.reasoning,
                confidence=payload.confidence,
            )
        recommendation = Recommendation(**data, factory_id=self.factory_id)
        self.repo.add(recommendation)

        publish_event(RecommendationGeneratedEvent(
            recommendation_id=str(recommendation.id),
            factory_id=str(recommendation.factory_id),
            title=recommendation.title,
            confidence=recommendation.confidence,
        ))
        return recommendation

    def get_recommendation(self, recommendation_id: UUID) -> Recommendation:
        rec = self.repo.get_for_factory(self.factory_id, recommendation_id)
        if rec is None:
            raise NotFoundError("Recommendation not found")
        return rec

    def accept(self, recommendation_id: UUID) -> tuple[Recommendation, Decision]:
        """Accept a recommendation: creates a pending decision for a human."""
        rec = self.get_recommendation(recommendation_id)
        if rec.status != RecommendationStatus.GENERATED:
            raise DomainError(f"Cannot accept recommendation in {rec.status} status")

        rec.status = RecommendationStatus.ACCEPTED
        rec.accepted_at = datetime.now(timezone.utc)

        decision = Decision(
            id=uuid4(),
            factory_id=rec.factory_id,
            title=f"Decision: {rec.title}",
            description=rec.description,
            priority=DecisionPriority.P2,
            status=DecisionStatus.GENERATED,
            source=DecisionSource.AI,
            confidence_score=rec.confidence,
            explanation=rec.explanation,
            recommendation_id=rec.id,
        )
        decision.add_audit_entry("created", {"source": "recommendation", "recommendation_id": str(rec.id)})
        self.decision_repo.add(decision)

        rec.decision_id = decision.id
        self.repo.update(rec)

        publish_event(DecisionCreatedEvent(
            decision_id=str(decision.id),
            factory_id=str(decision.factory_id),
            title=decision.title,
            priority=decision.priority.value,
            source=decision.source.value,
        ))
        return rec, decision

    def reject(self, recommendation_id: UUID, reason: str) -> Recommendation:
        rec = self.get_recommendation(recommendation_id)
        rec.status = RecommendationStatus.REJECTED
        rec.rejected_at = datetime.now(timezone.utc)
        rec.rejection_reason = reason
        self.repo.update(rec)
        return rec


class TaskService:
    """Commands and queries for tasks within one factory."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.repo = TaskRepository(session)

    def list_tasks(self, open_only: bool = False) -> List[Task]:
        return self.repo.list_by_factory(self.factory_id, open_only=open_only)

    def get_task(self, task_id: UUID) -> Task:
        task = self.repo.get_for_factory(self.factory_id, task_id)
        if task is None:
            raise NotFoundError("Task not found")
        return task

    def create_task(self, payload: TaskCreate) -> Task:
        task = Task(**payload.model_dump(), factory_id=self.factory_id)
        self.repo.add(task)

        publish_event(TaskCreatedEvent(
            task_id=str(task.id),
            factory_id=str(task.factory_id),
            decision_id=str(task.decision_id) if task.decision_id else None,
            title=task.title,
            priority=task.priority.value,
        ))
        return task

    def start_task(self, task_id: UUID) -> Task:
        task = self.get_task(task_id)
        if task.status not in (TaskStatus.ASSIGNED, TaskStatus.CREATED):
            raise DomainError(f"Cannot start task in {task.status} status")
        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now(timezone.utc)
        return self.repo.update(task)

    def complete_task(self, task_id: UUID, completed_by: str = "user") -> Task:
        task = self.get_task(task_id)
        if task.status != TaskStatus.IN_PROGRESS:
            raise DomainError(f"Cannot complete task in {task.status} status")
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now(timezone.utc)
        task = self.repo.update(task)

        publish_event(TaskCompletedEvent(
            task_id=str(task.id),
            factory_id=str(task.factory_id),
            completed_by=completed_by,
        ))
        return task

    def verify_task(self, task_id: UUID, verified_by: str) -> Task:
        task = self.get_task(task_id)
        if task.status != TaskStatus.COMPLETED:
            raise DomainError(f"Cannot verify task in {task.status} status")
        task.status = TaskStatus.VERIFIED
        task.verified_at = datetime.now(timezone.utc)
        task.verified_by = verified_by
        return self.repo.update(task)
