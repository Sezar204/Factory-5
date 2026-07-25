"""Knowledge/Rules context — use cases.

The pure evaluation core stays in ``core.rules_engine.RulesEngine`` (it is
solid and spec-compliant). This service is the persistence-aware bridge:
it loads a *single factory's* rules from the repository, runs the engine
against them, and persists resulting alerts and rule statistics.
"""

import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.application.helpers import publish_event
from src.application.schemas import RuleCreate
from src.core.rules_engine import RulesEngine
from src.domain.models.events import AlertAcknowledgedEvent, AlertResolvedEvent
from src.domain.models.rules import Alert, Rule, RuleExecutionResult
from src.infrastructure.repositories import AlertRepository, RuleRepository

logger = logging.getLogger(__name__)


class RulesService:
    """Commands and queries for rules within one factory."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.rule_repo = RuleRepository(session)

    def list_rules(self, active_only: bool = False) -> List[Rule]:
        return self.rule_repo.list_by_factory(self.factory_id, active_only=active_only)

    def create_rule(self, payload: RuleCreate) -> Rule:
        rule = Rule(**payload.model_dump(), factory_id=self.factory_id)
        self.rule_repo.add(rule)
        logger.info(f"Rule created: {rule.name} ({rule.id}) for factory {self.factory_id}")
        return rule

    def update_rule(self, rule_id: UUID, payload: RuleCreate) -> Optional[Rule]:
        existing = self.rule_repo.get_for_factory(self.factory_id, rule_id)
        if existing is None:
            return None
        rule = Rule(**payload.model_dump(), id=rule_id, factory_id=self.factory_id)
        # Preserve execution statistics accumulated so far.
        rule.last_triggered_at = existing.last_triggered_at
        rule.trigger_count = existing.trigger_count
        rule.created_at = existing.created_at
        self.rule_repo.update(rule)
        return rule

    def delete_rule(self, rule_id: UUID) -> bool:
        if self.rule_repo.get_for_factory(self.factory_id, rule_id) is None:
            return False
        self.rule_repo.delete(rule_id)
        return True

    def execute_rules(self, context: Dict[str, Any]) -> List[RuleExecutionResult]:
        """Execute all active rules of this factory against a context.

        A fresh engine instance is used per execution so rule state always
        comes from the repository (no cross-factory leakage, no stale data).
        """
        rules = self.rule_repo.list_by_factory(self.factory_id, active_only=True)
        engine = RulesEngine(rules=list(rules))
        results = engine.execute_all_rules(context)

        # Persist generated alerts and updated rule statistics.
        alert_repo = AlertRepository(self.rule_repo.session)
        for alert in engine.get_alerts():
            alert_repo.add(alert)
        self.rule_repo.update_many(rules)
        return results


class AlertService:
    """Commands and queries for alerts within one factory."""

    def __init__(self, session: Session, factory_id: UUID):
        self.factory_id = factory_id
        self.alert_repo = AlertRepository(session)

    def list_alerts(self, status: Optional[str] = None) -> List[Alert]:
        return self.alert_repo.list_by_factory(self.factory_id, status=status)

    def acknowledge(self, alert_id: UUID, acknowledged_by: str = "user") -> Optional[Alert]:
        alert = self.alert_repo.get_for_factory(self.factory_id, alert_id)
        if alert is None:
            return None
        if alert.status == "active":
            from datetime import datetime

            alert.status = "acknowledged"
            alert.acknowledged_at = datetime.utcnow()
            self.alert_repo.update(alert)
            publish_event(AlertAcknowledgedEvent(
                alert_id=str(alert.id),
                factory_id=str(self.factory_id),
                acknowledged_by=acknowledged_by,
            ))
        return alert

    def resolve(self, alert_id: UUID, notes: Optional[str] = None, resolved_by: str = "user") -> Optional[Alert]:
        alert = self.alert_repo.get_for_factory(self.factory_id, alert_id)
        if alert is None:
            return None
        if alert.status != "resolved":
            from datetime import datetime

            alert.status = "resolved"
            alert.resolved_at = datetime.utcnow()
            if notes is not None:
                alert.resolution_notes = notes
            self.alert_repo.update(alert)
            publish_event(AlertResolvedEvent(
                alert_id=str(alert.id),
                factory_id=str(self.factory_id),
                resolved_by=resolved_by,
                notes=notes,
            ))
        return alert
