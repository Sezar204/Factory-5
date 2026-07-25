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
    seed_master_data(session, primary)


def bootstrap_database() -> None:
    """Create tables (dev/test) and seed if empty."""
    create_all_tables()
    session = SessionLocal()
    try:
        seed_database(session)
    finally:
        session.close()


# ============================================================
# MASTER DATA SEED (Phase 2a) — replaces the legacy demo dicts
# ============================================================

def seed_master_data(session: Session, factory: Factory) -> None:
    """Seed master data for the given factory (idempotent per factory)."""
    from src.domain.models.master_data import (
        BOM,
        BOMItem,
        Customer,
        Machine,
        MachineStatus,
        Product,
        ProductCategory,
        ProductionLine,
        Supplier,
    )
    from src.infrastructure.master_data_repositories import (
        BOMRepository,
        CustomerRepository,
        MachineRepository,
        ProductRepository,
        ProductionLineRepository,
        SupplierRepository,
    )

    product_repo = ProductRepository(session)
    if product_repo.list_by_factory(factory.id):
        return

    # --- Products (previously the _inventory_items / _sales_top_products dicts)
    products = [
        Product(factory_id=factory.id, sku="FG-VAN-001", name="Vanilla Ice Cream",
                category=ProductCategory.FINISHED_GOOD, unit="pcs", unit_cost=8.0,
                unit_price=20.0, stock_quantity=1250, reorder_level=500,
                safety_stock=300, sales_to_date=1200, revenue_to_date=6000),
        Product(factory_id=factory.id, sku="FG-CHO-001", name="Chocolate Ice Cream",
                category=ProductCategory.FINISHED_GOOD, unit="pcs", unit_cost=8.0,
                unit_price=20.0, stock_quantity=850, reorder_level=300,
                safety_stock=200, sales_to_date=980, revenue_to_date=4900),
        Product(factory_id=factory.id, sku="FG-STR-001", name="Strawberry Ice Cream",
                category=ProductCategory.FINISHED_GOOD, unit="pcs", unit_cost=8.0,
                unit_price=20.0, stock_quantity=320, reorder_level=400,
                safety_stock=250, sales_to_date=750, revenue_to_date=3750),
        Product(factory_id=factory.id, sku="FG-TIS-001", name="Tissue Box",
                category=ProductCategory.FINISHED_GOOD, unit="box", unit_cost=9.0,
                unit_price=20.0, stock_quantity=620, reorder_level=200,
                safety_stock=150, sales_to_date=620, revenue_to_date=3100),
        Product(factory_id=factory.id, sku="FG-TOW-001", name="Paper Towel",
                category=ProductCategory.FINISHED_GOOD, unit="pcs", unit_cost=9.0,
                unit_price=20.0, stock_quantity=180, reorder_level=250,
                safety_stock=150, sales_to_date=450, revenue_to_date=2250),
        Product(factory_id=factory.id, sku="RM-MLK-001", name="Milk (Raw)",
                category=ProductCategory.RAW_MATERIAL, unit="l", unit_cost=5.0,
                unit_price=5.0, stock_quantity=5000, reorder_level=2000,
                safety_stock=1200),
        Product(factory_id=factory.id, sku="RM-SUG-001", name="Sugar (Raw)",
                category=ProductCategory.RAW_MATERIAL, unit="kg", unit_cost=3.0,
                unit_price=3.0, stock_quantity=3000, reorder_level=1500,
                safety_stock=900),
    ]
    for p in products:
        product_repo.add(p)

    # --- Suppliers (previously _purchasing_suppliers)
    supplier_repo = SupplierRepository(session)
    suppliers = [
        Supplier(factory_id=factory.id, code="SUP-DAI", name="Dairy Inc",
                 lead_time_days=3, payment_terms="Net 30", orders_count=45,
                 on_time_deliveries=42, late_deliveries=3),
        Supplier(factory_id=factory.id, code="SUP-SUG", name="Sugar Co",
                 lead_time_days=5, payment_terms="Net 45", orders_count=30,
                 on_time_deliveries=28, late_deliveries=2),
        Supplier(factory_id=factory.id, code="SUP-PKG", name="Packaging Ltd",
                 lead_time_days=7, payment_terms="Net 30", orders_count=25,
                 on_time_deliveries=20, late_deliveries=5),
        Supplier(factory_id=factory.id, code="SUP-FRU", name="Fruit Supply",
                 lead_time_days=2, payment_terms="Net 15", orders_count=20,
                 on_time_deliveries=18, late_deliveries=2),
    ]
    for s in suppliers:
        supplier_repo.add(s)

    # --- Customers (new demo set)
    customer_repo = CustomerRepository(session)
    customers = [
        Customer(factory_id=factory.id, code="CUS-SMART", name="SuperMart Retail",
                 email="orders@supermart.example", phone="+964 750 000 0001",
                 city="Erbil", country="IQ"),
        Customer(factory_id=factory.id, code="CUS-DELI", name="Cafe Delice",
                 email="supply@cafedelice.example", phone="+964 750 000 0002",
                 city="Erbil", country="IQ"),
        Customer(factory_id=factory.id, code="CUS-HOTEL", name="Hotel Grand",
                 email="procurement@hotelgrand.example", phone="+964 750 000 0003",
                 city="Baghdad", country="IQ"),
    ]
    for c in customers:
        customer_repo.add(c)

    # --- Production lines (previously _production_lines)
    line_repo = ProductionLineRepository(session)
    lines = [
        ProductionLine(factory_id=factory.id, code="LN-1", name="Line 1",
                       target_units=1200, actual_units=1150),
        ProductionLine(factory_id=factory.id, code="LN-2", name="Line 2",
                       target_units=900, actual_units=820),
        ProductionLine(factory_id=factory.id, code="LN-3", name="Line 3",
                       target_units=700, actual_units=580),
        ProductionLine(factory_id=factory.id, code="LN-4", name="Line 4",
                       target_units=500, actual_units=390),
        ProductionLine(factory_id=factory.id, code="LN-5", name="Line 5",
                       target_units=300, actual_units=280),
    ]
    for line in lines:
        line_repo.add(line)

    # --- Machines (previously _maintenance_data)
    machine_repo = MachineRepository(session)
    machines = [
        Machine(factory_id=factory.id, code="MC-FLA", name="Filler A",
                line_id=lines[0].id, status=MachineStatus.MAINTENANCE,
                downtime_hours=4.5, maintenance_hours=2.0),
        Machine(factory_id=factory.id, code="MC-FLB", name="Filler B",
                line_id=lines[0].id, status=MachineStatus.RUNNING,
                downtime_hours=2.0, maintenance_hours=1.5),
        Machine(factory_id=factory.id, code="MC-PKG", name="Packager",
                line_id=lines[1].id, status=MachineStatus.RUNNING,
                downtime_hours=3.0, maintenance_hours=2.5),
        Machine(factory_id=factory.id, code="MC-LBL", name="Labeler",
                line_id=lines[2].id, status=MachineStatus.RUNNING,
                downtime_hours=1.5, maintenance_hours=1.0),
    ]
    for m in machines:
        machine_repo.add(m)

    # --- BOMs (new): ice cream recipes referencing raw materials
    bom_repo = BOMRepository(session)
    milk = next(p for p in products if p.sku == "RM-MLK-001")
    sugar = next(p for p in products if p.sku == "RM-SUG-001")
    for fg_sku, milk_qty, sugar_qty in [("FG-VAN-001", 1.2, 0.30), ("FG-CHO-001", 1.1, 0.35)]:
        fg = next(p for p in products if p.sku == fg_sku)
        bom_repo.add(BOM(
            factory_id=factory.id,
            product_id=fg.id,
            version=1,
            items=[
                BOMItem(material_product_id=milk.id, material_name=milk.name,
                        quantity=milk_qty, unit="l"),
                BOMItem(material_product_id=sugar.id, material_name=sugar.name,
                        quantity=sugar_qty, unit="kg"),
            ],
            notes="Seed recipe v1",
        ))

    logger.info("✅ Seeded master data (products/customers/suppliers/machines/lines/boms)")
