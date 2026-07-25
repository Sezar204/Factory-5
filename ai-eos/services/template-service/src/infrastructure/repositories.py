"""Repository layer.

Repositories are the *only* place where persistence concerns live. Every
multi-entity query is factory-scoped in SQL (Factory Independence principle)
— callers always pass a concrete ``factory_uuid`` and rows are filtered at
the database level, not by filtering Python lists afterwards.
"""

from typing import List, Optional, Type, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.domain.models.decision import Decision, Recommendation, Task
from src.domain.models.factory import Factory
from src.domain.models.operational_model import OperationalModel
from src.domain.models.rules import Alert, Rule
from src.infrastructure.models import (
    AlertRow,
    DecisionRow,
    FactoryRow,
    OperationalModelRow,
    RecommendationRow,
    RuleRow,
    TaskRow,
)

DomainT = TypeVar("DomainT", bound=BaseModel)
RowT = TypeVar("RowT")


def _dump(model: BaseModel) -> dict:
    """Serialize a domain model to a JSON-safe dict (computed fields excluded)."""
    data = model.model_dump(mode="json")
    for key in set(data) - set(type(model).model_fields):
        data.pop(key, None)
    return data


class BaseRepository:
    """Shared helpers for row <-> domain-model mapping."""

    row_type: Type[RowT]
    domain_type: Type[BaseModel]

    def __init__(self, session: Session):
        self.session = session

    def _row_to_domain(self, row) -> BaseModel:
        return self.domain_type(**row.payload)

    def _get_row_by_id(self, entity_id: UUID):
        return (
            self.session.query(self.row_type)
            .filter(self.row_type.id == entity_id)
            .one_or_none()
        )


class FactoryRepository(BaseRepository):
    row_type = FactoryRow
    domain_type = Factory

    def list_all(self) -> List[Factory]:
        rows = self.session.query(FactoryRow).order_by(FactoryRow.seq).all()
        return [self._row_to_domain(r) for r in rows]

    def get(self, factory_id: UUID) -> Optional[Factory]:
        row = self._get_row_by_id(factory_id)
        return self._row_to_domain(row) if row else None

    def first(self) -> Optional[Factory]:
        row = self.session.query(FactoryRow).order_by(FactoryRow.seq).first()
        return self._row_to_domain(row) if row else None

    def count(self) -> int:
        return self.session.query(FactoryRow).count()

    def add(self, factory: Factory) -> Factory:
        row = FactoryRow(
            id=factory.id,
            name=factory.name,
            code=factory.code,
            is_active=factory.is_active,
            payload=_dump(factory),
            created_at=factory.created_at,
        )
        self.session.add(row)
        self.session.commit()
        return factory


class OperationalModelRepository(BaseRepository):
    row_type = OperationalModelRow
    domain_type = OperationalModel

    def get_by_factory(self, factory_id: UUID) -> Optional[OperationalModel]:
        row = (
            self.session.query(OperationalModelRow)
            .filter(OperationalModelRow.factory_id == factory_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def save(self, model: OperationalModel) -> OperationalModel:
        row = (
            self.session.query(OperationalModelRow)
            .filter(OperationalModelRow.factory_id == model.factory_id)
            .one_or_none()
        )
        if row is None:
            row = OperationalModelRow(
                id=model.id,
                factory_id=model.factory_id,
                version=model.version,
                overall_health=model.overall_health,
                payload=_dump(model),
            )
            self.session.add(row)
        else:
            row.id = model.id
            row.version = model.version
            row.overall_health = model.overall_health
            row.payload = _dump(model)
        self.session.commit()
        return model


class RuleRepository(BaseRepository):
    row_type = RuleRow
    domain_type = Rule

    def list_by_factory(self, factory_id: UUID, active_only: bool = False) -> List[Rule]:
        query = self.session.query(RuleRow).filter(RuleRow.factory_id == factory_id)
        if active_only:
            query = query.filter(RuleRow.is_active.is_(True), RuleRow.status == "active")
        rows = query.order_by(RuleRow.seq).all()
        return [self._row_to_domain(r) for r in rows]

    def get(self, rule_id: UUID) -> Optional[Rule]:
        row = self._get_row_by_id(rule_id)
        return self._row_to_domain(row) if row else None

    def get_for_factory(self, factory_id: UUID, rule_id: UUID) -> Optional[Rule]:
        row = (
            self.session.query(RuleRow)
            .filter(RuleRow.factory_id == factory_id, RuleRow.id == rule_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def add(self, rule: Rule) -> Rule:
        row = RuleRow(
            id=rule.id,
            factory_id=rule.factory_id,
            name=rule.name,
            type=rule.type.value,
            status=rule.status.value,
            is_active=rule.is_active,
            priority=rule.priority,
            payload=_dump(rule),
            created_at=rule.created_at,
        )
        self.session.add(row)
        self.session.commit()
        return rule

    def update(self, rule: Rule) -> Rule:
        row = self._get_row_by_id(rule.id)
        if row is None:
            raise ValueError(f"Rule with id {rule.id} not found")
        row.factory_id = rule.factory_id
        row.name = rule.name
        row.type = rule.type.value
        row.status = rule.status.value
        row.is_active = rule.is_active
        row.priority = rule.priority
        row.payload = _dump(rule)
        self.session.commit()
        return rule

    def update_many(self, rules: List[Rule]) -> None:
        for rule in rules:
            row = self._get_row_by_id(rule.id)
            if row is not None:
                row.status = rule.status.value
                row.is_active = rule.is_active
                row.payload = _dump(rule)
        self.session.commit()

    def delete(self, rule_id: UUID) -> None:
        row = self._get_row_by_id(rule_id)
        if row is None:
            raise ValueError(f"Rule with id {rule_id} not found")
        self.session.delete(row)
        self.session.commit()


class AlertRepository(BaseRepository):
    row_type = AlertRow
    domain_type = Alert

    def list_by_factory(self, factory_id: UUID, status: Optional[str] = None) -> List[Alert]:
        query = self.session.query(AlertRow).filter(AlertRow.factory_id == factory_id)
        if status:
            query = query.filter(AlertRow.status == status)
        rows = query.order_by(AlertRow.seq).all()
        return [self._row_to_domain(r) for r in rows]

    def get_for_factory(self, factory_id: UUID, alert_id: UUID) -> Optional[Alert]:
        row = (
            self.session.query(AlertRow)
            .filter(AlertRow.factory_id == factory_id, AlertRow.id == alert_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def add(self, alert: Alert) -> Alert:
        row = AlertRow(
            id=alert.id,
            factory_id=alert.factory_id,
            rule_id=alert.rule_id,
            title=alert.title,
            severity=alert.severity.value,
            status=alert.status,
            triggered_at=alert.triggered_at,
            payload=_dump(alert),
        )
        self.session.add(row)
        self.session.commit()
        return alert

    def update(self, alert: Alert) -> Alert:
        row = self._get_row_by_id(alert.id)
        if row is None:
            raise ValueError(f"Alert with id {alert.id} not found")
        row.status = alert.status
        row.severity = alert.severity.value
        row.payload = _dump(alert)
        self.session.commit()
        return alert


class DecisionRepository(BaseRepository):
    row_type = DecisionRow
    domain_type = Decision

    def list_by_factory(self, factory_id: UUID) -> List[Decision]:
        rows = (
            self.session.query(DecisionRow)
            .filter(DecisionRow.factory_id == factory_id)
            .order_by(DecisionRow.seq)
            .all()
        )
        return [self._row_to_domain(r) for r in rows]

    def get_for_factory(self, factory_id: UUID, decision_id: UUID) -> Optional[Decision]:
        row = (
            self.session.query(DecisionRow)
            .filter(DecisionRow.factory_id == factory_id, DecisionRow.id == decision_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def add(self, decision: Decision) -> Decision:
        row = DecisionRow(
            id=decision.id,
            factory_id=decision.factory_id,
            title=decision.title,
            status=decision.status.value,
            priority=decision.priority.value,
            source=decision.source.value,
            payload=_dump(decision),
            created_at=decision.created_at,
            updated_at=decision.updated_at,
        )
        self.session.add(row)
        self.session.commit()
        return decision

    def update(self, decision: Decision) -> Decision:
        row = self._get_row_by_id(decision.id)
        if row is None:
            raise ValueError(f"Decision with id {decision.id} not found")
        row.factory_id = decision.factory_id
        row.title = decision.title
        row.status = decision.status.value
        row.priority = decision.priority.value
        row.source = decision.source.value
        row.payload = _dump(decision)
        row.updated_at = decision.updated_at
        self.session.commit()
        return decision


class RecommendationRepository(BaseRepository):
    row_type = RecommendationRow
    domain_type = Recommendation

    def list_by_factory(self, factory_id: UUID) -> List[Recommendation]:
        rows = (
            self.session.query(RecommendationRow)
            .filter(RecommendationRow.factory_id == factory_id)
            .order_by(RecommendationRow.seq)
            .all()
        )
        return [self._row_to_domain(r) for r in rows]

    def get_for_factory(self, factory_id: UUID, recommendation_id: UUID) -> Optional[Recommendation]:
        row = (
            self.session.query(RecommendationRow)
            .filter(RecommendationRow.factory_id == factory_id, RecommendationRow.id == recommendation_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def add(self, recommendation: Recommendation) -> Recommendation:
        row = RecommendationRow(
            id=recommendation.id,
            factory_id=recommendation.factory_id,
            title=recommendation.title,
            status=recommendation.status.value,
            payload=_dump(recommendation),
            created_at=recommendation.created_at,
        )
        self.session.add(row)
        self.session.commit()
        return recommendation

    def update(self, recommendation: Recommendation) -> Recommendation:
        row = self._get_row_by_id(recommendation.id)
        if row is None:
            raise ValueError(f"Recommendation with id {recommendation.id} not found")
        row.status = recommendation.status.value
        row.title = recommendation.title
        row.payload = _dump(recommendation)
        self.session.commit()
        return recommendation


class TaskRepository(BaseRepository):
    row_type = TaskRow
    domain_type = Task

    def list_by_factory(self, factory_id: UUID, open_only: bool = False) -> List[Task]:
        query = self.session.query(TaskRow).filter(TaskRow.factory_id == factory_id)
        if open_only:
            query = query.filter(TaskRow.status.notin_(["completed", "verified"]))
        rows = query.order_by(TaskRow.seq).all()
        return [self._row_to_domain(r) for r in rows]

    def get_for_factory(self, factory_id: UUID, task_id: UUID) -> Optional[Task]:
        row = (
            self.session.query(TaskRow)
            .filter(TaskRow.factory_id == factory_id, TaskRow.id == task_id)
            .one_or_none()
        )
        return self._row_to_domain(row) if row else None

    def add(self, task: Task) -> Task:
        row = TaskRow(
            id=task.id,
            factory_id=task.factory_id,
            decision_id=task.decision_id,
            title=task.title,
            status=task.status.value,
            payload=_dump(task),
            created_at=task.created_at,
        )
        self.session.add(row)
        self.session.commit()
        return task

    def update(self, task: Task) -> Task:
        row = self._get_row_by_id(task.id)
        if row is None:
            raise ValueError(f"Task with id {task.id} not found")
        row.status = task.status.value
        row.title = task.title
        row.payload = _dump(task)
        self.session.commit()
        return task
