import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID, uuid4

from src.domain.models.rules import (
    Rule,
    Alert,
    RuleCondition,
    RuleAction,
    RuleExecutionResult,
    RuleSeverity,
    RuleStatus,
    RuleType,
)

# ============================================================
# Import Event Bus
# ============================================================
from src.core.event_bus import event_bus
from src.domain.models.events import AlertTriggeredEvent, RuleTriggeredEvent

logger = logging.getLogger(__name__)


class RulesEngine:
    """Business Rules Engine for evaluating and executing rules."""

    def __init__(self, rules: List[Rule] = None):
        self.rules = rules or []
        self._alerts: List[Alert] = []

    def add_rule(self, rule: Rule) -> None:
        """Add a rule to the engine."""
        self.rules.append(rule)
        logger.info(f"Rule added: {rule.name} ({rule.id})")

    def update_rule(self, rule: Rule) -> None:
        """Update an existing rule."""
        for i, existing in enumerate(self.rules):
            if existing.id == rule.id:
                self.rules[i] = rule
                logger.info(f"Rule updated: {rule.name} ({rule.id})")
                return
        raise ValueError(f"Rule with id {rule.id} not found")

    def remove_rule(self, rule_id: UUID) -> None:
        """Remove a rule from the engine."""
        self.rules = [r for r in self.rules if r.id != rule_id]
        logger.info(f"Rule removed: {rule_id}")

    def get_active_rules(self) -> List[Rule]:
        """Get all active rules."""
        return [r for r in self.rules if r.is_active and r.status == RuleStatus.ACTIVE]

    def get_rules_by_type(self, rule_type: RuleType) -> List[Rule]:
        """Get rules by type."""
        return [r for r in self.rules if r.type == rule_type]

    def evaluate_condition(self, condition: RuleCondition, context: Dict[str, Any]) -> bool:
        """Evaluate a single condition against context data."""
        field_value = context.get(condition.field)
        if field_value is None:
            return False

        operator = condition.operator
        value = condition.value

        try:
            if operator == ">":
                return float(field_value) > float(value)
            elif operator == "<":
                return float(field_value) < float(value)
            elif operator == ">=":
                return float(field_value) >= float(value)
            elif operator == "<=":
                return float(field_value) <= float(value)
            elif operator == "==":
                return field_value == value
            elif operator == "!=":
                return field_value != value
            elif operator == "contains":
                return value in field_value
            elif operator == "starts_with":
                return str(field_value).startswith(str(value))
            elif operator == "ends_with":
                return str(field_value).endswith(str(value))
            else:
                logger.warning(f"Unknown operator: {operator}")
                return False
        except (TypeError, ValueError) as e:
            logger.error(f"Error evaluating condition {condition.field} {operator} {value}: {e}")
            return False

    def evaluate_rule(self, rule: Rule, context: Dict[str, Any]) -> bool:
        """Evaluate all conditions of a rule against context data."""
        if not rule.conditions:
            return True

        # All conditions must be met (AND logic)
        for condition in rule.conditions:
            if not self.evaluate_condition(condition, context):
                return False
        return True

    def execute_rule(self, rule: Rule, context: Dict[str, Any]) -> RuleExecutionResult:
        """Execute a rule and return the result."""
        triggered = self.evaluate_rule(rule, context)
        alert_id = None

        if triggered:
            # Generate alert if rule is of type ALERT
            if rule.type == RuleType.ALERT:
                alert = Alert(
                    factory_id=rule.factory_id,
                    rule_id=rule.id,
                    title=f"Alert: {rule.name}",
                    description=rule.description,
                    severity=rule.severity,
                    triggered_at=datetime.utcnow(),
                    metadata={"context": context},
                )
                self._alerts.append(alert)
                alert_id = alert.id
                logger.info(f"Alert generated: {alert.title} ({alert.id})")

                # ============================================================
                # 🔔 PUBLISH AlertTriggeredEvent
                # ============================================================
                import asyncio
                event = AlertTriggeredEvent(
                    alert_id=str(alert.id),
                    factory_id=str(rule.factory_id),
                    rule_id=str(rule.id),
                    title=rule.name,
                    severity=rule.severity.value
                )
                asyncio.create_task(event_bus.publish(event))

            # Execute actions
            for action in rule.actions:
                self._execute_action(action, context, rule)

            # Update rule statistics
            rule.last_triggered_at = datetime.utcnow()
            rule.trigger_count += 1

            # ============================================================
            # 🔔 PUBLISH RuleTriggeredEvent
            # ============================================================
            import asyncio
            event = RuleTriggeredEvent(
                rule_id=str(rule.id),
                factory_id=str(rule.factory_id),
                name=rule.name,
                context=context
            )
            asyncio.create_task(event_bus.publish(event))

        return RuleExecutionResult(
            rule_id=rule.id,
            triggered=triggered,
            alert_id=alert_id,
            message=f"Rule {'triggered' if triggered else 'not triggered'}: {rule.name}",
        )

    def _execute_action(self, action: RuleAction, context: Dict[str, Any], rule: Rule) -> None:
        """Execute a specific action."""
        action_type = action.type
        params = action.parameters

        if action_type == "create_task":
            logger.info(f"Task creation requested: {params.get('description', 'No description')}")
            # TODO: Implement task creation
        elif action_type == "update_status":
            logger.info(f"Status update requested: {params}")
            # TODO: Implement status update
        elif action_type == "send_notification":
            logger.info(f"Notification requested: {params}")
            # TODO: Implement notification
        else:
            logger.warning(f"Unknown action type: {action_type}")

    def execute_all_rules(self, context: Dict[str, Any]) -> List[RuleExecutionResult]:
        """Execute all active rules against the given context."""
        results = []
        active_rules = self.get_active_rules()
        logger.info(f"Executing {len(active_rules)} rules")

        for rule in active_rules:
            result = self.execute_rule(rule, context)
            results.append(result)

        return results

    def get_alerts(self, status: Optional[str] = None) -> List[Alert]:
        """Get all alerts, optionally filtered by status."""
        if status:
            return [a for a in self._alerts if a.status == status]
        return self._alerts.copy()

    def acknowledge_alert(self, alert_id: UUID) -> None:
        """Acknowledge an alert."""
        for alert in self._alerts:
            if alert.id == alert_id:
                alert.status = "acknowledged"
                alert.acknowledged_at = datetime.utcnow()
                logger.info(f"Alert acknowledged: {alert_id}")
                return
        raise ValueError(f"Alert with id {alert_id} not found")

    def resolve_alert(self, alert_id: UUID, notes: Optional[str] = None) -> None:
        """Resolve an alert."""
        for alert in self._alerts:
            if alert.id == alert_id:
                alert.status = "resolved"
                alert.resolved_at = datetime.utcnow()
                alert.resolution_notes = notes
                logger.info(f"Alert resolved: {alert_id}")
                return
        raise ValueError(f"Alert with id {alert_id} not found")