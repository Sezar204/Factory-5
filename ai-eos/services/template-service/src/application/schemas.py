"""API-facing command/query schemas (DTOs).

Create/update payloads intentionally omit ``id`` and ``factory_id`` — those
always come from the authenticated context and the URL path, never from the
request body. Extra fields are ignored so legacy clients that still send a
full entity keep working.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from src.domain.models.decision import DecisionPriority, DecisionSource, Explanation
from src.domain.models.factory import FactoryStatus
from src.domain.models.rules import (
    RuleAction,
    RuleCondition,
    RuleSeverity,
    RuleStatus,
    RuleType,
)


class FactoryCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    code: str
    description: Optional[str] = None
    status: FactoryStatus
    data_quality_score: float = 100.0
    last_import: Optional[datetime] = None
    last_backup: Optional[datetime] = None
    is_active: bool = True


class DecisionCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: str
    description: str
    priority: DecisionPriority = DecisionPriority.P3
    source: DecisionSource = DecisionSource.USER
    confidence_score: float = Field(default=0.0, ge=0, le=100)
    expected_impact: Dict[str, Any] = {}
    explanation: Optional[Explanation] = None
    recommendation_id: Optional[UUID] = None


class DecisionUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[DecisionPriority] = None


class RecommendationCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: str
    description: str
    confidence: float = Field(ge=0, le=100)
    reasoning: str
    explanation: Optional[Explanation] = None
    derived_from_insights: List[UUID] = []


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: str
    description: str
    priority: DecisionPriority = DecisionPriority.P3
    decision_id: Optional[UUID] = None
    alert_id: Optional[UUID] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None


class RuleCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    description: str
    type: RuleType
    severity: RuleSeverity = RuleSeverity.MEDIUM
    status: RuleStatus = RuleStatus.DRAFT
    conditions: List[RuleCondition] = []
    actions: List[RuleAction] = []
    priority: int = 1
    is_active: bool = True
    metadata: Dict[str, Any] = {}


# ============================================================
# MASTER DATA CONTEXT (Phase 2a)
# ============================================================

from src.domain.models.master_data import (  # noqa: E402
    BOMItem,
    MachineStatus,
    ProductCategory,
    ProductionLineStatus,
)


class ProductCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    sku: str
    name: str
    description: Optional[str] = None
    category: ProductCategory = ProductCategory.FINISHED_GOOD
    unit: str = "pcs"
    unit_cost: float = 0.0
    unit_price: float = 0.0
    stock_quantity: float = 0.0
    reorder_level: float = 0.0
    safety_stock: float = 0.0
    metadata: Dict[str, Any] = {}


class ProductUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    sku: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[ProductCategory] = None
    unit: Optional[str] = None
    unit_cost: Optional[float] = None
    unit_price: Optional[float] = None
    stock_quantity: Optional[float] = None
    reorder_level: Optional[float] = None
    safety_stock: Optional[float] = None
    is_active: Optional[bool] = None


class CustomerCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    is_active: Optional[bool] = None


class SupplierCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: Optional[int] = None
    payment_terms: Optional[str] = None


class SupplierUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: Optional[int] = None
    payment_terms: Optional[str] = None
    is_active: Optional[bool] = None


class MachineCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str
    name: str
    line_id: Optional[UUID] = None
    status: MachineStatus = MachineStatus.IDLE
    downtime_hours: float = 0.0
    maintenance_hours: float = 0.0


class MachineUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: Optional[str] = None
    name: Optional[str] = None
    line_id: Optional[UUID] = None
    status: Optional[MachineStatus] = None
    downtime_hours: Optional[float] = None
    maintenance_hours: Optional[float] = None
    last_maintenance_at: Optional[datetime] = None
    is_active: Optional[bool] = None


class ProductionLineCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str
    name: str
    target_units: float = 0.0
    actual_units: float = 0.0
    status: ProductionLineStatus = ProductionLineStatus.RUNNING


class ProductionLineUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: Optional[str] = None
    name: Optional[str] = None
    target_units: Optional[float] = None
    actual_units: Optional[float] = None
    status: Optional[ProductionLineStatus] = None
    is_active: Optional[bool] = None


class BOMCreate(BaseModel):
    """Creates a new BOM revision for a product (v1, or supersedes active)."""

    model_config = ConfigDict(extra="ignore")

    items: List[BOMItem] = []
    notes: Optional[str] = None
