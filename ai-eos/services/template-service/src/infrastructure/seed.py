"""Database bootstrap and seed data.

Replaces the module-level in-memory seed lists that used to live in
``api/main.py``. Seeding is idempotent: it only runs when the factories
table is empty (i.e. a fresh database).
"""

import logging
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from src.domain.models.decision import (
    Decision,
    DecisionPriority,
    DecisionSource,
    DecisionStatus,
    Explanation,
    Recommendation,
    Task,
    TaskStatus,
)
from src.domain.models.factory import Factory, FactoryStatus
from src.domain.models.rules import Alert, Rule, RuleAction, RuleCondition, RuleSeverity, RuleStatus, RuleType
from src.infrastructure.database import SessionLocal, create_all_tables
from src.infrastructure.repositories import (
    AlertRepository,
    DecisionRepository,
    FactoryRepository,
    RecommendationRepository,
    RuleRepository,
    TaskRepository,
)

logger = logging.getLogger(__name__)


def _seed_factories(session: Session) -> Factory:
    """Seed the demo factories; returns the primary factory."""
    factory_repo = FactoryRepository(session)

    primary = Factory(
        id=uuid4(),
        name="Ice Cream Factory 1",
        code="IC-001",
        description="Main ice cream production facility",
        status=FactoryStatus(
            overall_health="Healthy",
            sales_status="On Target",
            production_status="Running",
            inventory_status="Adequate",
            purchasing_status="On Track",
            maintenance_status="Scheduled",
        ),
        data_quality_score=95.0,
        last_import=datetime.now(timezone.utc),
        last_backup=datetime.now(timezone.utc),
    )
    factory_repo.add(primary)

    factory_repo.add(
        Factory(
            id=uuid4(),
            name="Tissue Factory",
            code="TS-001",
            description="Tissue paper production",
            status=FactoryStatus(
                overall_health="Warning",
                sales_status="Above Target",
                production_status="Running",
                inventory_status="Low",
                purchasing_status="Delayed",
                maintenance_status="Urgent",
            ),
            data_quality_score=78.0,
            last_import=datetime.now(timezone.utc),
            last_backup=datetime.now(timezone.utc),
        )
    )

    factory_repo.add(
        Factory(
            id=uuid4(),
            name="Test Factory 1",
            code="TF-001",
            description="Factory for testing",
            status=FactoryStatus(
                overall_health="Healthy",
                sales_status="On Target",
                production_status="Running",
                inventory_status="Adequate",
                purchasing_status="On Track",
                maintenance_status="Scheduled",
            ),
            data_quality_score=95.0,
            last_import=datetime.now(timezone.utc),
            last_backup=datetime.now(timezone.utc),
        )
    )
    logger.info("✅ Seeded 3 factories")
    return primary


def _seed_rules(session: Session, factory: Factory) -> None:
    rule_repo = RuleRepository(session)
    rules = [
        Rule(
            id=uuid4(),
            factory_id=factory.id,
            name="Low Inventory Alert",
            description="Alert when inventory drops below 1000 units",
            type=RuleType.ALERT,
            severity=RuleSeverity.HIGH,
            status=RuleStatus.ACTIVE,
            is_active=True,
            conditions=[
                RuleCondition(field="inventory_level", operator="<", value=1000, unit="units")
            ],
            actions=[
                RuleAction(type="create_task", parameters={
                    "description": "Reorder inventory for product",
                    "priority": "high",
                }),
                RuleAction(type="send_notification", parameters={
                    "channel": "email",
                    "recipient": "operations@factory.com",
                }),
            ],
            priority=1,
        ),
        Rule(
            id=uuid4(),
            factory_id=factory.id,
            name="Quality Score Warning",
            description="Alert when quality score drops below 90%",
            type=RuleType.ALERT,
            severity=RuleSeverity.MEDIUM,
            status=RuleStatus.ACTIVE,
            is_active=True,
            conditions=[
                RuleCondition(field="quality_score", operator="<", value=90, unit="%")
            ],
            actions=[
                RuleAction(type="create_task", parameters={
                    "description": "Investigate quality issue",
                    "priority": "medium",
                })
            ],
            priority=2,
        ),
    ]
    for rule in rules:
        rule_repo.add(rule)
    logger.info(f"✅ Seeded {len(rules)} rules")


def _seed_alerts(session: Session, factory: Factory) -> None:
    alert_repo = AlertRepository(session)
    now = datetime.now(timezone.utc)
    alerts = [
        Alert(
            id=uuid4(),
            factory_id=factory.id,
            rule_id=None,
            title="Low Stock Alert",
            description="Vanilla Ice Cream is below safety stock level",
            severity=RuleSeverity.HIGH,
            status="active",
            triggered_at=now,
            metadata={"type": "inventory", "source": "Rules Engine", "actions": ["view", "resolve"]},
        ),
        Alert(
            id=uuid4(),
            factory_id=factory.id,
            rule_id=None,
            title="Production Delay",
            description="Line 2 is running below target efficiency",
            severity=RuleSeverity.MEDIUM,
            status="acknowledged",
            triggered_at=now - timedelta(hours=2),
            acknowledged_at=now - timedelta(hours=1),
            metadata={"type": "production", "source": "Monitoring", "actions": ["view", "resolve"]},
        ),
        Alert(
            id=uuid4(),
            factory_id=factory.id,
            rule_id=None,
            title="Maintenance Required",
            description="Filler A needs scheduled maintenance",
            severity=RuleSeverity.LOW,
            status="resolved",
            triggered_at=now - timedelta(days=1),
            acknowledged_at=now - timedelta(hours=20),
            resolved_at=now - timedelta(hours=4),
            resolution_notes="Scheduled for next maintenance window",
            metadata={"type": "maintenance", "source": "Scheduler", "actions": ["view"]},
        ),
    ]
    for alert in alerts:
        alert_repo.add(alert)
    logger.info(f"✅ Seeded {len(alerts)} alerts")


def _seed_decision_data(session: Session, factory: Factory) -> None:
    decision_repo = DecisionRepository(session)
    recommendation_repo = RecommendationRepository(session)
    task_repo = TaskRepository(session)

    decision = Decision(
        id=uuid4(),
        factory_id=factory.id,
        title="Increase production of Vanilla Ice Cream",
        description="Demand has increased by 25%. Need to increase production to meet demand.",
        priority=DecisionPriority.P2,
        status=DecisionStatus.APPROVED,
        source=DecisionSource.AI,
        confidence_score=85.0,
        expected_impact={"revenue": "+$50,000", "inventory": "+20%"},
        reviewed_by="user_1",
        reviewed_at=datetime.now(timezone.utc),
        approved_by="user_1",
        approved_at=datetime.now(timezone.utc),
        explanation=Explanation(
            why="Demand increased 25% and inventory is at 3 days",
            confidence=85.0,
            alternatives_considered=["Increase price", "Add new shift"],
            assumptions=["No supply chain disruptions"],
        ),
    )
    decision.add_audit_entry("created", {"source": "ai"})

    recommendation = Recommendation(
        id=uuid4(),
        factory_id=factory.id,
        title="Increase Vanilla Ice Cream Production",
        description="Production increase recommended based on demand forecast",
        confidence=85.0,
        reasoning="Demand forecast shows 25% increase for next month",
        explanation=Explanation(
            why="Demand forecast shows 25% increase",
            confidence=85.0,
            alternatives_considered=["Increase price", "Outsource production"],
            assumptions=["Raw materials available"],
        ),
        derived_from_insights=[],
    )

    task = Task(
        id=uuid4(),
        factory_id=factory.id,
        title="Increase Line 1 Shift",
        description="Add extra shift to increase production",
        priority=DecisionPriority.P2,
        status=TaskStatus.CREATED,
        decision_id=decision.id,
        due_date=datetime.now(timezone.utc) + timedelta(days=3),
    )
    decision.task_ids.append(task.id)

    decision_repo.add(decision)
    recommendation_repo.add(recommendation)
    task_repo.add(task)
    logger.info("✅ Seeded decision / recommendation / task")


def seed_database(session: Session) -> None:
    """Idempotently seed a fresh database."""
    factory_repo = FactoryRepository(session)
    if factory_repo.count() > 0:
        return
    primary = _seed_factories(session)
    _seed_rules(session, primary)
    _seed_alerts(session, primary)
    _seed_decision_data(session, primary)


def bootstrap_database() -> None:
    """Create tables (dev/test) and seed if empty."""
    create_all_tables()
    session = SessionLocal()
    try:
        seed_database(session)
    finally:
        session.close()
