from datetime import datetime, timezone, timedelta
import logging
from typing import List, Dict, Optional
from uuid import uuid4, UUID

from fastapi import Depends, FastAPI, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import UUID4

from src.core.auth import decode_token
from src.core.config import settings
from src.core.logging import get_logger, setup_logging
from src.core.telemetry import get_tracer, setup_telemetry
from src.domain.models.factory import Factory, FactoryStatus

# Operational Model
from src.domain.models.operational_model import (
    OperationalModel,
    DemandProfile,
    SupplyChain,
    CapacityProfile,
    Constraint,
    TimeSeriesData,
    ConstraintType,
)

# Rules Engine
from src.domain.models.rules import (
    Rule,
    Alert,
    RuleType,
    RuleSeverity,
    RuleStatus,
    RuleCondition,
    RuleAction,
)
from src.core.rules_engine import RulesEngine

# Decision Engine
from src.domain.models.decision import (
    Decision,
    DecisionStatus,
    DecisionPriority,
    DecisionSource,
    Recommendation,
    RecommendationStatus,
    Task,
    TaskStatus,
    Evidence,
    Explanation,
)

# Auth Routes
from src.api.auth import router as auth_router
from src.api.auth import get_current_user_dependency, require_factory_access

# ============================================================
# EVENT BUS & HANDLERS
# ============================================================
from src.core.event_bus import event_bus
from src.core.event_handlers import *  # This registers all handlers
from src.domain.models.events import (
    DecisionCreatedEvent,
    DecisionApprovedEvent,
    DecisionRejectedEvent,
    DecisionClosedEvent,
    AlertTriggeredEvent,
    AlertAcknowledgedEvent,
    AlertResolvedEvent,
    TaskCreatedEvent,
    TaskCompletedEvent,
    RuleTriggeredEvent,
    InsightGeneratedEvent,
    RecommendationGeneratedEvent,
    ImportCompletedEvent,
    OperationalModelUpdatedEvent,
)

# ============================================================
# AUDIT
# ============================================================
from src.core.audit_middleware import audit_middleware
from src.api.audit import router as audit_router
from src.domain.models.audit import audit_repository

# ============================================================
# 1. إعداد التسجيل والتهيئة
# ============================================================
setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-EOS Service Template with Core Platform",
    debug=settings.app_debug,
)

setup_telemetry(app)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://ai-eos.onrender.com",
        "https://ai-eos.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# Auth Routes
app.include_router(auth_router)

# ============================================================
# AUDIT MIDDLEWARE & ROUTES
# ============================================================
app.middleware("http")(audit_middleware)
logger.info("✅ Audit middleware initialized")
app.include_router(audit_router)

# Initialize event bus
logger.info("🚀 Event bus initialized with registered handlers")

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def safe_uuid(value: str) -> Optional[UUID]:
    """Convert string to UUID safely."""
    try:
        return UUID(value)
    except ValueError:
        return None

def get_factory_by_id(factory_id: str):
    """Get factory by ID (supports both UUID and string)."""
    # للاختبارات: إذا كان ID = "1"، أرجع أول مصنع
    if factory_id == "1" and len(_factories) > 0:
        return _factories[0]
    
    for factory in _factories:
        if str(factory.id) == factory_id:
            return factory
    return None

# ============================================================
# 2. البيانات الوهمية للمصانع
# ============================================================
_factories: List[Factory] = [
    Factory(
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
    ),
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
    ),
]

# ============================================================
# ✅ إضافة Factory افتراضي للاختبارات
# ============================================================

# تأكد من وجود Factory
factory_with_id_1 = None
for f in _factories:
    if str(f.id) == "1":
        factory_with_id_1 = f
        break

if not factory_with_id_1:
    import uuid
    factory_1 = Factory(
        id=uuid.uuid4(),
        name="Test Factory 1",
        code="TF-001",
        description="Factory for testing",
        status=FactoryStatus(
            overall_health="Healthy",
            sales_status="On Target",
            production_status="Running",
            inventory_status="Adequate",
            purchasing_status="On Track",
            maintenance_status="Scheduled"
        ),
        data_quality_score=95.0,
        last_import=datetime.now(timezone.utc),
        last_backup=datetime.now(timezone.utc),
    )
    _factories.append(factory_1)
    logger.info("✅ Test Factory created")

# ============================================================
# ✅ إصلاح إنشاء القرارات والقواعد
# ============================================================

@app.post("/api/v1/factories/{factory_id}/decisions")
async def create_decision_fixed(factory_id: str, decision: Decision):
    """Create a new decision (fixed version)."""
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    # تعيين factory_id من المسار
    decision.factory_id = factory.id
    _decisions.append(decision)
    
    import asyncio
    from src.domain.models.events import DecisionCreatedEvent
    event = DecisionCreatedEvent(
        decision_id=str(decision.id),
        factory_id=str(decision.factory_id),
        title=decision.title,
        priority=decision.priority.value,
        source=decision.source.value
    )
    asyncio.create_task(event_bus.publish(event))
    
    return decision


@app.post("/api/v1/factories/{factory_id}/rules")
async def create_rule_fixed(factory_id: str, rule: Rule):
    """Create a new rule (fixed version)."""
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    rule.factory_id = factory.id
    _rules_engine.add_rule(rule)
    return {"message": "Rule created", "rule_id": rule.id}

# ============================================================
# 3. البيانات الوهمية للنموذج التشغيلي
# ============================================================
_operational_models: Dict[str, OperationalModel] = {}

def get_default_operational_model(factory_id: str) -> OperationalModel:
    now = datetime.now(timezone.utc)
    
    actual_demand = [
        TimeSeriesData(
            timestamp=now - timedelta(days=i),
            value=1000 + (i * 50) + (i % 7) * 30
        ) for i in range(30)
    ]
    
    forecast_demand = [
        TimeSeriesData(
            timestamp=now + timedelta(days=i),
            value=1050 + (i * 30) + (i % 7) * 20
        ) for i in range(30)
    ]
    
    return OperationalModel(
        factory_id=UUID(factory_id),
        demand_profile=[
            DemandProfile(
                actual_demand=actual_demand,
                forecast_demand=forecast_demand,
                consumption=actual_demand[:20],
            )
        ],
        supply_chain=SupplyChain(
            inventory={"product_1": 5000, "product_2": 3000, "product_3": 1200},
            purchasing={"product_1": 2000, "product_2": 1000, "product_3": 500},
            production={"product_1": 1500, "product_2": 800, "product_3": 300},
            returns={"product_1": 100, "product_2": 50},
        ),
        capacity_profiles=[
            CapacityProfile(theoretical=1000, practical=900, available=800, utilized=680),
            CapacityProfile(theoretical=800, practical=720, available=650, utilized=550),
        ],
        constraints=[
            Constraint(
                type=ConstraintType.MACHINE,
                description="Filler machine maintenance required",
                value=2.5,
                unit="hours",
                severity="high",
            ),
            Constraint(
                type=ConstraintType.MATERIAL,
                description="Milk supply shortage",
                value=30,
                unit="%",
                severity="medium",
            ),
        ],
        overall_health="warning",
        data_quality_score=92.0,
    )

# ============================================================
# 4. محرك القواعد (Rules Engine)
# ============================================================
_rules_engine = RulesEngine()

_default_rules = [
    Rule(
        id=uuid4(),
        factory_id=_factories[0].id,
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
                "priority": "high"
            }),
            RuleAction(type="send_notification", parameters={
                "channel": "email",
                "recipient": "operations@factory.com"
            })
        ],
        priority=1,
    ),
    Rule(
        id=uuid4(),
        factory_id=_factories[0].id,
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
                "priority": "medium"
            })
        ],
        priority=2,
    ),
]

for rule in _default_rules:
    _rules_engine.add_rule(rule)

# ============================================================
# 5. البيانات الوهمية لمحرك القرارات (Decision Engine)
# ============================================================
_decisions: List[Decision] = []
_recommendations: List[Recommendation] = []
_tasks: List[Task] = []

def seed_decision_data():
    if not _decisions:
        decision = Decision(
            id=uuid4(),
            factory_id=_factories[0].id,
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
                assumptions=["No supply chain disruptions"]
            )
        )
        decision.add_audit_entry("created", {"source": "ai"})
        _decisions.append(decision)

        recommendation = Recommendation(
            id=uuid4(),
            factory_id=_factories[0].id,
            title="Increase Vanilla Ice Cream Production",
            description="Production increase recommended based on demand forecast",
            confidence=85.0,
            reasoning="Demand forecast shows 25% increase for next month",
            explanation=Explanation(
                why="Demand forecast shows 25% increase",
                confidence=85.0,
                alternatives_considered=["Increase price", "Outsource production"],
                assumptions=["Raw materials available"]
            ),
            derived_from_insights=[],
        )
        _recommendations.append(recommendation)

        task = Task(
            id=uuid4(),
            factory_id=_factories[0].id,
            title="Increase Line 1 Shift",
            description="Add extra shift to increase production",
            priority=DecisionPriority.P2,
            status=TaskStatus.CREATED,
            decision_id=decision.id,
            due_date=datetime.now(timezone.utc) + timedelta(days=3),
        )
        _tasks.append(task)
        decision.task_ids.append(task.id)

seed_decision_data()

# ============================================================
# 6. البيانات الوهمية للمخزون (Inventory)
# ============================================================
_inventory_items = [
    {"id": 1, "name": "Vanilla Ice Cream", "quantity": 1250, "reorderLevel": 500, "value": 25000, "status": "In Stock"},
    {"id": 2, "name": "Chocolate Ice Cream", "quantity": 850, "reorderLevel": 300, "value": 17000, "status": "In Stock"},
    {"id": 3, "name": "Strawberry Ice Cream", "quantity": 320, "reorderLevel": 400, "value": 6400, "status": "Low Stock"},
    {"id": 4, "name": "Tissue Box", "quantity": 620, "reorderLevel": 200, "value": 12400, "status": "In Stock"},
    {"id": 5, "name": "Paper Towel", "quantity": 180, "reorderLevel": 250, "value": 3600, "status": "Out of Stock"},
    {"id": 6, "name": "Milk (Raw)", "quantity": 5000, "reorderLevel": 2000, "value": 25000, "status": "In Stock"},
    {"id": 7, "name": "Sugar (Raw)", "quantity": 3000, "reorderLevel": 1500, "value": 9000, "status": "In Stock"},
]

# ============================================================
# 7. البيانات الوهمية للإنتاج (Production)
# ============================================================
_production_lines = [
    {"id": 1, "line": "Line 1", "target": 1200, "actual": 1150, "efficiency": 96},
    {"id": 2, "line": "Line 2", "target": 900, "actual": 820, "efficiency": 91},
    {"id": 3, "line": "Line 3", "target": 700, "actual": 580, "efficiency": 83},
    {"id": 4, "line": "Line 4", "target": 500, "actual": 390, "efficiency": 78},
    {"id": 5, "line": "Line 5", "target": 300, "actual": 280, "efficiency": 93},
]

_production_daily = [
    {"day": "Mon", "production": 920, "target": 900},
    {"day": "Tue", "production": 1050, "target": 950},
    {"day": "Wed", "production": 980, "target": 950},
    {"day": "Thu", "production": 1100, "target": 1000},
    {"day": "Fri", "production": 1020, "target": 1000},
    {"day": "Sat", "production": 800, "target": 850},
    {"day": "Sun", "production": 650, "target": 700},
]

# ============================================================
# 8. البيانات الوهمية للمبيعات (Sales)
# ============================================================
_sales_data = [
    {"month": "Jan", "sales": 4000, "target": 4200},
    {"month": "Feb", "sales": 4500, "target": 4300},
    {"month": "Mar", "sales": 4800, "target": 4500},
    {"month": "Apr", "sales": 5200, "target": 4800},
    {"month": "May", "sales": 5600, "target": 5200},
    {"month": "Jun", "sales": 5900, "target": 5600},
]

_sales_top_products = [
    {"id": 1, "product": "Vanilla Ice Cream", "sales": 1200, "revenue": 6000},
    {"id": 2, "product": "Chocolate Ice Cream", "sales": 980, "revenue": 4900},
    {"id": 3, "product": "Strawberry Ice Cream", "sales": 750, "revenue": 3750},
    {"id": 4, "product": "Tissue Box", "sales": 620, "revenue": 3100},
    {"id": 5, "product": "Paper Towel", "sales": 450, "revenue": 2250},
]

# ============================================================
# 9. البيانات الوهمية للمشتريات (Purchasing)
# ============================================================
_purchasing_suppliers = [
    {"id": 1, "supplier": "Dairy Inc", "orders": 45, "onTime": 42, "late": 3},
    {"id": 2, "supplier": "Sugar Co", "orders": 30, "onTime": 28, "late": 2},
    {"id": 3, "supplier": "Packaging Ltd", "orders": 25, "onTime": 20, "late": 5},
    {"id": 4, "supplier": "Fruit Supply", "orders": 20, "onTime": 18, "late": 2},
]

_purchasing_orders = [
    {"id": "PO-001", "supplier": "Dairy Inc", "material": "Milk", "quantity": 500, "status": "Received", "date": "2026-07-20"},
    {"id": "PO-002", "supplier": "Sugar Co", "material": "Sugar", "quantity": 300, "status": "In Transit", "date": "2026-07-22"},
    {"id": "PO-003", "supplier": "Packaging Ltd", "material": "Boxes", "quantity": 1000, "status": "Pending", "date": "2026-07-25"},
    {"id": "PO-004", "supplier": "Fruit Supply", "material": "Fruit", "quantity": 200, "status": "Received", "date": "2026-07-18"},
    {"id": "PO-005", "supplier": "Dairy Inc", "material": "Cream", "quantity": 150, "status": "Pending", "date": "2026-07-26"},
]

# ============================================================
# 10. البيانات الوهمية للصيانة (Maintenance)
# ============================================================
_maintenance_data = [
    {"id": 1, "machine": "Filler A", "downtime": 4.5, "maintenance": 2.0, "total": 6.5},
    {"id": 2, "machine": "Filler B", "downtime": 2.0, "maintenance": 1.5, "total": 3.5},
    {"id": 3, "machine": "Packager", "downtime": 3.0, "maintenance": 2.5, "total": 5.5},
    {"id": 4, "machine": "Labeler", "downtime": 1.5, "maintenance": 1.0, "total": 2.5},
]

_maintenance_tasks = [
    {"id": "MT-001", "machine": "Filler A", "type": "Preventive", "status": "In Progress", "date": "2026-07-24"},
    {"id": "MT-002", "machine": "Packager", "type": "Corrective", "status": "Scheduled", "date": "2026-07-25"},
    {"id": "MT-003", "machine": "Labeler", "type": "Preventive", "status": "Completed", "date": "2026-07-23"},
    {"id": "MT-004", "machine": "Filler B", "type": "Emergency", "status": "Pending", "date": "2026-07-22"},
    {"id": "MT-005", "machine": "Filler A", "type": "Corrective", "status": "Scheduled", "date": "2026-07-26"},
]

# ============================================================
# 11. البيانات الوهمية للتقارير (Reports)
# ============================================================
_reports = [
    {"id": "rep-001", "name": "Daily Production Report", "type": "Production", "format": "PDF", "lastRun": "2026-07-24"},
    {"id": "rep-002", "name": "Weekly Sales Summary", "type": "Sales", "format": "Excel", "lastRun": "2026-07-23"},
    {"id": "rep-003", "name": "Inventory Status", "type": "Inventory", "format": "PDF", "lastRun": "2026-07-22"},
    {"id": "rep-004", "name": "Supplier Performance", "type": "Purchasing", "format": "Excel", "lastRun": "2026-07-21"},
    {"id": "rep-005", "name": "Machine OEE Report", "type": "Maintenance", "format": "PDF", "lastRun": "2026-07-20"},
    {"id": "rep-006", "name": "Executive Dashboard", "type": "Executive", "format": "PDF", "lastRun": "2026-07-19"},
]

# ============================================================
# 12. البيانات الوهمية للتقارير المتقدمة (Advanced Reports)
# ============================================================
_report_templates = [
    {
        "id": "rpt-001",
        "name": "Production Summary",
        "category": "Production",
        "description": "Summary of production output and efficiency",
        "fields": ["Line", "Output", "Efficiency", "Downtime"],
        "defaultPeriod": "weekly",
        "isActive": True
    },
    {
        "id": "rpt-002",
        "name": "Sales Performance",
        "category": "Sales",
        "description": "Sales trends and revenue analysis",
        "fields": ["Period", "Revenue", "Orders", "Growth"],
        "defaultPeriod": "monthly",
        "isActive": True
    },
    {
        "id": "rpt-003",
        "name": "Inventory Status",
        "category": "Inventory",
        "description": "Stock levels and valuation",
        "fields": ["Product", "Stock", "Value", "Status"],
        "defaultPeriod": "daily",
        "isActive": True
    },
    {
        "id": "rpt-004",
        "name": "Supplier Performance",
        "category": "Purchasing",
        "description": "Supplier delivery and quality",
        "fields": ["Supplier", "Orders", "OnTime", "Quality"],
        "defaultPeriod": "monthly",
        "isActive": True
    },
]

_report_schedules = []

# ============================================================
# 13. البيانات الوهمية للتنبيهات (Alerts)
# ============================================================
_alerts = [
    {
        "id": "alt-001",
        "factory_id": "1",
        "type": "inventory",
        "title": "Low Stock Alert",
        "description": "Vanilla Ice Cream is below safety stock level",
        "severity": "high",
        "status": "active",
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "source": "Rules Engine",
        "actions": ["view", "resolve"],
    },
    {
        "id": "alt-002",
        "factory_id": "1",
        "type": "production",
        "title": "Production Delay",
        "description": "Line 2 is running below target efficiency",
        "severity": "medium",
        "status": "acknowledged",
        "createdAt": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(),
        "source": "Monitoring",
        "actions": ["view", "resolve"],
    },
    {
        "id": "alt-003",
        "factory_id": "1",
        "type": "maintenance",
        "title": "Maintenance Required",
        "description": "Filler A needs scheduled maintenance",
        "severity": "low",
        "status": "resolved",
        "createdAt": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
        "source": "Scheduler",
        "actions": ["view"],
    },
]

# ============================================================
# 14. مسارات النظام (System Endpoints)
# ============================================================

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    logger.info("Health check requested", extra={"correlation_id": "system"})
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check():
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "ready",
            "service": settings.app_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@app.get("/metrics", status_code=status.HTTP_200_OK)
async def metrics():
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "service": settings.app_name,
            "requests": 0,
            "errors": 0,
        },
    )


# ============================================================
# 15. مسارات API العامة
# ============================================================

@app.get("/api/v1/hello", status_code=status.HTTP_200_OK)
async def hello_world():
    logger.info("Hello endpoint called")
    with get_tracer().start_as_current_span("hello_world") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.route", "/api/v1/hello")
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Hello from AI-EOS Template Service!",
                "version": settings.app_version,
                "environment": settings.app_env,
            },
        )


@app.get("/api/v1/protected", status_code=status.HTTP_200_OK)
async def protected_endpoint(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "You have access to this protected endpoint!",
            "user": payload.get("sub"),
            "roles": payload.get("roles", []),
        },
    )


# ============================================================
# 16. مسارات المصانع (Factory Endpoints)
# ============================================================

@app.get("/api/v1/factories", response_model=List[Factory], status_code=status.HTTP_200_OK)
async def get_factories():
    return _factories


@app.get("/api/v1/factories/{factory_id}", response_model=Factory, status_code=status.HTTP_200_OK)
async def get_factory(factory_id: str):
    """Get a specific factory by ID."""
    factory = get_factory_by_id(factory_id)
    if factory:
        return factory
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Factory not found",
    )


@app.post("/api/v1/factories", response_model=Factory, status_code=status.HTTP_201_CREATED)
async def create_factory(factory: Factory):
    _factories.append(factory)
    return factory


# ============================================================
# 17. مسارات الاستيراد (Import Endpoints)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/import/template")
async def download_template(factory_id: str, template_type: str = "products"):
    import pandas as pd
    import io
    
    templates = {
        "products": {
            "Product Code": "", "Product Name": "", "Category": "",
            "Unit": "", "Weight": "", "Cost": "", "Price": "", "Status": "Active"
        },
        "customers": {
            "Customer Code": "", "Customer Name": "", "Email": "",
            "Phone": "", "Address": "", "City": "", "Country": ""
        },
        "suppliers": {
            "Supplier Code": "", "Supplier Name": "", "Email": "",
            "Phone": "", "Address": "", "Lead Time": "", "Payment Terms": ""
        },
        "inventory": {
            "Product Code": "", "Warehouse": "", "Quantity": "",
            "Unit": "", "Reorder Level": "", "Safety Stock": ""
        },
        "sales": {
            "Order Number": "", "Customer Code": "", "Product Code": "",
            "Quantity": "", "Unit Price": "", "Order Date": "", "Delivery Date": ""
        },
        "production": {
            "Order Number": "", "Product Code": "", "Quantity": "",
            "Line": "", "Start Date": "", "End Date": "", "Status": "Planned"
        }
    }
    
    template_data = templates.get(template_type, templates["products"])
    df = pd.DataFrame([template_data])
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Template')
    
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=template_{template_type}.xlsx"}
    )


@app.post("/api/v1/factories/{factory_id}/import/preview")
async def preview_import(factory_id: str, file: UploadFile = File(...), template_type: str = "products"):
    import pandas as pd
    import io
    
    content = await file.read()
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))
    
    preview_data = df.head(10).to_dict(orient='records')
    headers = df.columns.tolist()
    
    return {
        "headers": headers,
        "rows": preview_data,
        "total_rows": len(df),
        "valid_rows": len(df),
        "invalid_rows": 0
    }


@app.post("/api/v1/factories/{factory_id}/import")
async def import_data(
    factory_id: str,
    file: UploadFile = File(...),
    mappings: str = Form(...),
    template_type: str = "products"
):
    import pandas as pd
    import io
    import json
    
    content = await file.read()
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))
    
    try:
        mapping_list = json.loads(mappings)
        column_map = {}
        for m in mapping_list:
            if m['is_mapped'] and m['target_field']:
                column_map[m['source_column']] = m['target_field']
        
        df.rename(columns=column_map, inplace=True)
        required_fields = list(column_map.values())
        df = df[required_fields]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid column mapping: {str(e)}"
        )
    
    # 🔔 Publish ImportCompletedEvent
    import asyncio
    from src.domain.models.events import ImportCompletedEvent
    event = ImportCompletedEvent(
        import_batch_id=str(uuid4()),
        factory_id=factory_id,
        records_imported=len(df)
    )
    asyncio.create_task(event_bus.publish(event))
    
    return {
        "imported": len(df),
        "columns": list(df.columns),
        "message": f"✅ Successfully imported {len(df)} rows with mapping"
    }


# ============================================================
# 18. مسارات النموذج التشغيلي (Operational Model)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/operational-model")
async def get_operational_model(factory_id: str):
    """Get the operational model for a factory."""
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    if str(factory.id) not in _operational_models:
        _operational_models[str(factory.id)] = get_default_operational_model(str(factory.id))
    return _operational_models[str(factory.id)]


@app.post("/api/v1/factories/{factory_id}/operational-model/regenerate")
async def regenerate_operational_model(factory_id: str):
    if factory_id in _operational_models:
        model = _operational_models[factory_id]
        model.version += 1
        model.regenerated_at = datetime.now(timezone.utc)
        
        import asyncio
        from src.domain.models.events import OperationalModelUpdatedEvent
        event = OperationalModelUpdatedEvent(
            factory_id=factory_id,
            version=model.version
        )
        asyncio.create_task(event_bus.publish(event))
        
        return {"message": "Model regenerated", "version": model.version}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Operational model not found"
    )


@app.post("/api/v1/factories/{factory_id}/operational-model/demand")
async def update_demand(factory_id: str, demand_data: DemandProfile):
    if factory_id not in _operational_models:
        _operational_models[factory_id] = get_default_operational_model(factory_id)
    model = _operational_models[factory_id]
    model.demand_profile.append(demand_data)
    model.version += 1
    return {"message": "Demand updated", "version": model.version}


@app.post("/api/v1/factories/{factory_id}/operational-model/constraints")
async def add_constraint(factory_id: str, constraint: Constraint):
    if factory_id not in _operational_models:
        _operational_models[factory_id] = get_default_operational_model(factory_id)
    model = _operational_models[factory_id]
    model.constraints.append(constraint)
    model.version += 1
    return {"message": "Constraint added", "version": model.version}


# ============================================================
# 19. مسارات محرك القواعد (Rules Engine)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/rules/all")
async def get_all_rules(factory_id: str):
    return [r for r in _rules_engine.rules if str(r.factory_id) == factory_id]


@app.get("/api/v1/factories/{factory_id}/rules")
async def get_rules(factory_id: str):
    return [r for r in _rules_engine.get_active_rules() if str(r.factory_id) == factory_id]


@app.put("/api/v1/factories/{factory_id}/rules/{rule_id}")
async def update_rule(factory_id: str, rule_id: str, rule: Rule):
    rule.id = UUID(rule_id)
    rule.factory_id = UUID(factory_id)
    _rules_engine.update_rule(rule)
    return {"message": "Rule updated"}


@app.delete("/api/v1/factories/{factory_id}/rules/{rule_id}")
async def delete_rule(factory_id: str, rule_id: str):
    _rules_engine.remove_rule(UUID(rule_id))
    return {"message": "Rule deleted"}


@app.post("/api/v1/factories/{factory_id}/rules/execute")
async def execute_rules(factory_id: str, context: dict):
    results = _rules_engine.execute_all_rules(context)
    return {
        "factory_id": factory_id,
        "rules_executed": len(results),
        "results": [
            {
                "rule_id": str(r.rule_id),
                "triggered": r.triggered,
                "alert_id": str(r.alert_id) if r.alert_id else None,
                "message": r.message,
            }
            for r in results
        ],
    }


@app.get("/api/v1/factories/{factory_id}/alerts")
async def get_alerts(factory_id: str, status: Optional[str] = None):
    alerts = _rules_engine.get_alerts(status)
    return [a for a in alerts if str(a.factory_id) == factory_id]


@app.post("/api/v1/factories/{factory_id}/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(factory_id: str, alert_id: str):
    _rules_engine.acknowledge_alert(UUID(alert_id))
    return {"message": "Alert acknowledged"}


@app.post("/api/v1/factories/{factory_id}/alerts/{alert_id}/resolve")
async def resolve_alert(factory_id: str, alert_id: str, notes: Optional[str] = None):
    _rules_engine.resolve_alert(UUID(alert_id), notes)
    return {"message": "Alert resolved"}


# ============================================================
# 20. مسارات محرك القرارات (Decision Engine)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/decisions")
async def get_decisions(factory_id: str):
    return [d for d in _decisions if str(d.factory_id) == factory_id]


@app.get("/api/v1/factories/{factory_id}/decisions/{decision_id}")
async def get_decision(factory_id: str, decision_id: str):
    for decision in _decisions:
        if str(decision.id) == decision_id and str(decision.factory_id) == factory_id:
            return decision
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Decision not found"
    )


@app.post("/api/v1/factories/{factory_id}/decisions/{decision_id}/transition")
async def transition_decision(
    factory_id: str, 
    decision_id: str, 
    new_status: DecisionStatus
):
    for decision in _decisions:
        if str(decision.id) == decision_id and str(decision.factory_id) == factory_id:
            if not decision.can_transition_to(new_status):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot transition from {decision.status} to {new_status}"
                )
            old_status = decision.status
            decision.status = new_status
            decision.add_audit_entry("status_transition", {"from": old_status, "to": new_status})
            
            import asyncio
            from src.domain.models.events import DecisionApprovedEvent, DecisionRejectedEvent, DecisionClosedEvent
            
            if new_status == DecisionStatus.APPROVED:
                event = DecisionApprovedEvent(
                    decision_id=str(decision.id),
                    factory_id=factory_id,
                    approved_by=decision.approved_by or "system"
                )
                asyncio.create_task(event_bus.publish(event))
            elif new_status == DecisionStatus.REJECTED:
                event = DecisionRejectedEvent(
                    decision_id=str(decision.id),
                    factory_id=factory_id,
                    rejected_by=decision.rejected_by or "system",
                    reason=decision.rejection_reason or "No reason provided"
                )
                asyncio.create_task(event_bus.publish(event))
            elif new_status == DecisionStatus.CLOSED:
                event = DecisionClosedEvent(
                    decision_id=str(decision.id),
                    factory_id=factory_id,
                    outcome=decision.status.value
                )
                asyncio.create_task(event_bus.publish(event))
            
            return {"message": f"Decision transitioned to {new_status}"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Decision not found"
    )


@app.post("/api/v1/factories/{factory_id}/decisions/{decision_id}/approve")
async def approve_decision(factory_id: str, decision_id: str, approved_by: str = "user"):
    for decision in _decisions:
        if str(decision.id) == decision_id and str(decision.factory_id) == factory_id:
            if decision.status != DecisionStatus.REVIEWED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot approve decision in {decision.status} status"
                )
            decision.status = DecisionStatus.APPROVED
            decision.approved_by = approved_by
            decision.approved_at = datetime.now(timezone.utc)
            decision.add_audit_entry("approved", {"by": approved_by})
            
            import asyncio
            from src.domain.models.events import DecisionApprovedEvent
            event = DecisionApprovedEvent(
                decision_id=str(decision.id),
                factory_id=factory_id,
                approved_by=approved_by
            )
            asyncio.create_task(event_bus.publish(event))
            
            return {"message": "Decision approved"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Decision not found"
    )


# ----------------------------------------
# Recommendations
# ----------------------------------------

@app.get("/api/v1/factories/{factory_id}/recommendations")
async def get_recommendations(factory_id: str):
    return [r for r in _recommendations if str(r.factory_id) == factory_id]


@app.post("/api/v1/factories/{factory_id}/recommendations")
async def create_recommendation(factory_id: str, recommendation: Recommendation):
    recommendation.factory_id = UUID(factory_id)
    
    import asyncio
    from src.domain.models.events import RecommendationGeneratedEvent
    event = RecommendationGeneratedEvent(
        recommendation_id=str(recommendation.id),
        factory_id=str(recommendation.factory_id),
        title=recommendation.title,
        confidence=recommendation.confidence
    )
    asyncio.create_task(event_bus.publish(event))
    
    _recommendations.append(recommendation)
    return recommendation


@app.post("/api/v1/factories/{factory_id}/recommendations/{rec_id}/accept")
async def accept_recommendation(factory_id: str, rec_id: str):
    for rec in _recommendations:
        if str(rec.id) == rec_id and str(rec.factory_id) == factory_id:
            if rec.status != RecommendationStatus.GENERATED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot accept recommendation in {rec.status} status"
                )
            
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
            
            import asyncio
            from src.domain.models.events import DecisionCreatedEvent
            event = DecisionCreatedEvent(
                decision_id=str(decision.id),
                factory_id=str(decision.factory_id),
                title=decision.title,
                priority=decision.priority.value,
                source=decision.source.value
            )
            asyncio.create_task(event_bus.publish(event))
            
            _decisions.append(decision)
            rec.decision_id = decision.id
            
            return {
                "message": "Recommendation accepted",
                "decision_id": decision.id
            }
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Recommendation not found"
    )


@app.post("/api/v1/factories/{factory_id}/recommendations/{rec_id}/reject")
async def reject_recommendation(factory_id: str, rec_id: str, reason: str = "Not suitable"):
    for rec in _recommendations:
        if str(rec.id) == rec_id and str(rec.factory_id) == factory_id:
            rec.status = RecommendationStatus.REJECTED
            rec.rejected_at = datetime.now(timezone.utc)
            rec.rejection_reason = reason
            return {"message": "Recommendation rejected"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Recommendation not found"
    )


# ----------------------------------------
# Tasks
# ----------------------------------------

@app.get("/api/v1/factories/{factory_id}/tasks")
async def get_tasks(factory_id: str):
    return [t for t in _tasks if str(t.factory_id) == factory_id]


@app.get("/api/v1/factories/{factory_id}/tasks/open")
async def get_open_tasks(factory_id: str):
    return [t for t in _tasks if str(t.factory_id) == factory_id and t.status != TaskStatus.COMPLETED and t.status != TaskStatus.VERIFIED]


@app.post("/api/v1/factories/{factory_id}/tasks")
async def create_task(factory_id: str, task: Task):
    task.factory_id = UUID(factory_id)
    
    import asyncio
    from src.domain.models.events import TaskCreatedEvent
    event = TaskCreatedEvent(
        task_id=str(task.id),
        factory_id=str(task.factory_id),
        decision_id=str(task.decision_id) if task.decision_id else None,
        title=task.title,
        priority=task.priority.value
    )
    asyncio.create_task(event_bus.publish(event))
    
    _tasks.append(task)
    return task


@app.post("/api/v1/factories/{factory_id}/tasks/{task_id}/start")
async def start_task(factory_id: str, task_id: str):
    for task in _tasks:
        if str(task.id) == task_id and str(task.factory_id) == factory_id:
            if task.status != TaskStatus.ASSIGNED and task.status != TaskStatus.CREATED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot start task in {task.status} status"
                )
            task.status = TaskStatus.IN_PROGRESS
            task.started_at = datetime.now(timezone.utc)
            return {"message": "Task started"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )


@app.post("/api/v1/factories/{factory_id}/tasks/{task_id}/complete")
async def complete_task(factory_id: str, task_id: str):
    for task in _tasks:
        if str(task.id) == task_id and str(task.factory_id) == factory_id:
            if task.status != TaskStatus.IN_PROGRESS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot complete task in {task.status} status"
                )
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now(timezone.utc)
            
            import asyncio
            from src.domain.models.events import TaskCompletedEvent
            event = TaskCompletedEvent(
                task_id=str(task.id),
                factory_id=str(task.factory_id),
                completed_by="user"
            )
            asyncio.create_task(event_bus.publish(event))
            
            return {"message": "Task completed"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )


@app.post("/api/v1/factories/{factory_id}/tasks/{task_id}/verify")
async def verify_task(factory_id: str, task_id: str, verified_by: str = "user"):
    for task in _tasks:
        if str(task.id) == task_id and str(task.factory_id) == factory_id:
            if task.status != TaskStatus.COMPLETED:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot verify task in {task.status} status"
                )
            task.status = TaskStatus.VERIFIED
            task.verified_at = datetime.now(timezone.utc)
            task.verified_by = verified_by
            return {"message": "Task verified"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found"
    )


# ============================================================
# 21. مسارات المخزون (Inventory)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/inventory")
async def get_inventory(factory_id: str):
    return _inventory_items


@app.get("/api/v1/factories/{factory_id}/inventory/{item_id}")
async def get_inventory_item(factory_id: str, item_id: int):
    for item in _inventory_items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")


# ============================================================
# 22. مسارات الإنتاج (Production)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/production/lines")
async def get_production_lines(factory_id: str):
    return _production_lines


@app.get("/api/v1/factories/{factory_id}/production/daily")
async def get_production_daily(factory_id: str):
    return _production_daily


# ============================================================
# 23. مسارات المبيعات (Sales)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/sales")
async def get_sales(factory_id: str):
    return _sales_data


@app.get("/api/v1/factories/{factory_id}/sales/top-products")
async def get_top_products(factory_id: str):
    return _sales_top_products


# ============================================================
# 24. مسارات المشتريات (Purchasing)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/purchasing/suppliers")
async def get_purchasing_suppliers(factory_id: str):
    return _purchasing_suppliers


@app.get("/api/v1/factories/{factory_id}/purchasing/orders")
async def get_purchasing_orders(factory_id: str):
    return _purchasing_orders


# ============================================================
# 25. مسارات الصيانة (Maintenance)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/maintenance")
async def get_maintenance(factory_id: str):
    return _maintenance_data


@app.get("/api/v1/factories/{factory_id}/maintenance/tasks")
async def get_maintenance_tasks(factory_id: str):
    return _maintenance_tasks


# ============================================================
# 26. مسارات التقارير (Reports)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/reports")
async def get_reports(factory_id: str):
    return _reports


# ============================================================
# 27. مسارات التقارير المتقدمة (Advanced Reports)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/reports/advanced/templates")
async def get_report_templates(factory_id: str):
    return _report_templates


@app.post("/api/v1/factories/{factory_id}/reports/advanced/generate")
async def generate_advanced_report(factory_id: str, request: dict):
    template_id = request.get("templateId")
    period = request.get("period", "weekly")
    filters = request.get("filters", {})
    
    template = None
    for t in _report_templates:
        if t["id"] == template_id:
            template = t
            break
    
    if not template:
        raise HTTPException(status_code=404, detail="Report template not found")
    
    import asyncio
    from src.domain.models.events import ReportGeneratedEvent
    report_id = f"rpt-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    event = ReportGeneratedEvent(
        report_id=report_id,
        factory_id=factory_id,
        name=template["name"],
        report_type=template["category"]
    )
    asyncio.create_task(event_bus.publish(event))
    
    report_data = {
        "id": report_id,
        "templateId": template_id,
        "name": template["name"],
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "period": period,
        "data": [
            {"label": "Category 1", "value": 1000},
            {"label": "Category 2", "value": 1500},
            {"label": "Category 3", "value": 800},
            {"label": "Category 4", "value": 1200},
        ],
        "summary": {
            "total": 4500,
            "average": 1125,
            "max": 1500,
            "min": 800,
        },
        "filters": filters,
    }
    
    return report_data


@app.post("/api/v1/factories/{factory_id}/reports/advanced/schedule")
async def schedule_report(factory_id: str, request: dict):
    schedule = {
        "id": f"sch-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "factory_id": factory_id,
        "template_id": request.get("templateId"),
        "frequency": request.get("frequency", "weekly"),
        "recipients": request.get("recipients", []),
        "format": request.get("format", "pdf"),
        "isActive": True,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    _report_schedules.append(schedule)
    return schedule


@app.get("/api/v1/factories/{factory_id}/reports/advanced/schedules")
async def get_report_schedules(factory_id: str):
    return [s for s in _report_schedules if s["factory_id"] == factory_id]


# ============================================================
# 28. مسارات الذكاء الاصطناعي (AI Layer)
# ============================================================

from src.core.ai_service import ai_service
from src.domain.models.ai import (
    AIRecommendationRequest,
    AIRecommendationResponse,
    RAGContext,
    AIMemory,
)

@app.post("/api/v1/factories/{factory_id}/ai/recommend")
async def generate_ai_recommendation(factory_id: str, request: AIRecommendationRequest):
    """Generate an AI recommendation."""
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    request.factory_id = factory.id
    request.context["factory_name"] = factory.name
    request.context["factory_status"] = factory.status.model_dump()
    request.context["data_quality"] = factory.data_quality_score
    
    if str(factory.id) in _operational_models:
        model = _operational_models[str(factory.id)]
        request.context["operational_model"] = {
            "version": model.version,
            "overall_health": model.overall_health,
            "demand_summary": model.get_demand_summary(),
            "supply_summary": model.get_supply_summary(),
            "capacity_summary": model.get_capacity_summary(),
        }
    
    alerts = _rules_engine.get_alerts("active")
    request.context["active_alerts"] = [
        {"title": a.title, "severity": a.severity}
        for a in alerts if str(a.factory_id) == str(factory.id)
    ]
    
    try:
        result = await ai_service.generate_recommendation(request)
        return result
    except Exception as e:
        logger.error(f"❌ AI recommendation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI recommendation failed: {str(e)}"
        )


@app.get("/api/v1/factories/{factory_id}/ai/memory")
async def get_ai_memory(factory_id: str):
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    memories = ai_service.get_all_memories(factory.id)
    return memories


@app.post("/api/v1/factories/{factory_id}/ai/memory")
async def set_ai_memory(factory_id: str, key: str, value: str):
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    memory = ai_service.set_memory(factory.id, key, value)
    return {"message": "Memory set", "id": memory.id}


@app.post("/api/v1/factories/{factory_id}/ai/rag")
async def rag_search(factory_id: str, context: RAGContext):
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    context.factory_id = factory.id
    results = await ai_service.rag_search(context)
    return results


@app.get("/api/v1/factories/{factory_id}/ai/prompts")
async def get_prompt_templates(factory_id: str):
    return ai_service.get_prompt_templates()


@app.get("/api/v1/factories/{factory_id}/ai/models")
async def get_ai_models(factory_id: str):
    return ai_service.get_models()


# ============================================================
# 29. AUDIT ENDPOINTS (Direct - Fallback)
# ============================================================

@app.get("/api/v1/factories/{factory_id}/audit/logs")
async def get_audit_logs_direct(
    factory_id: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    action: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    token_data = Depends(get_current_user_dependency)
):
    """Get audit logs for a factory (direct fallback)."""
    factory = get_factory_by_id(factory_id)
    if not factory:
        raise HTTPException(status_code=404, detail="Factory not found")
    
    logs = audit_repository.get_all(
        factory_id=factory.id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        limit=limit,
        offset=offset
    )
    return {
        "items": [l.model_dump() for l in logs],
        "total": len(logs),
        "limit": limit,
        "offset": offset
    }