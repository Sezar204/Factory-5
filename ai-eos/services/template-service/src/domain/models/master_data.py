"""Master Data context — domain models.

Master data describes the *stable* business entities of a factory: the
things it makes (Product), sells to (Customer), buys from (Supplier),
produces with (Machine, ProductionLine) and how products are composed
(BOM, versioned). Operational entities (orders, inventory movements)
reference these — they never duplicate master fields (Phase 2b).

Every entity carries ``factory_id`` and is only ever queried through a
factory-scoped repository method (Factory Independence).
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, computed_field


class ProductCategory(str, Enum):
    FINISHED_GOOD = "finished_good"
    RAW_MATERIAL = "raw_material"
    PACKAGING = "packaging"
    SEMI_FINISHED = "semi_finished"


class Product(BaseModel):
    """Product master record (finished goods and raw materials)."""

    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    sku: str
    name: str
    description: Optional[str] = None
    category: ProductCategory = ProductCategory.FINISHED_GOOD
    unit: str = "pcs"  # pcs, kg, l, box...
    unit_cost: float = 0.0
    unit_price: float = 0.0

    # Current stock snapshot (Phase 2b replaces the transactional truth of
    # this figure with InventoryItem rows in the Operations context).
    stock_quantity: float = 0.0
    reorder_level: float = 0.0
    safety_stock: float = 0.0

    # Lifetime sales aggregates (updated when sales orders land, Phase 2b).
    sales_to_date: float = 0.0
    revenue_to_date: float = 0.0

    is_active: bool = True
    version: int = 1
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

    @computed_field
    @property
    def stock_status(self) -> str:
        if self.stock_quantity <= 0:
            return "Out of Stock"
        if self.stock_quantity < self.reorder_level:
            return "Low Stock"
        return "In Stock"

    @computed_field
    @property
    def stock_value(self) -> float:
        return round(self.stock_quantity * self.unit_price, 2)


class Customer(BaseModel):
    """Customer master record."""

    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    code: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}


class Supplier(BaseModel):
    """Supplier master record (with delivery performance counters)."""

    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    code: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: Optional[int] = None
    payment_terms: Optional[str] = None
    # Delivery performance counters (updated when purchase orders close).
    orders_count: int = 0
    on_time_deliveries: int = 0
    late_deliveries: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

    @computed_field
    @property
    def on_time_rate(self) -> float:
        if self.orders_count == 0:
            return 0.0
        return round(self.on_time_deliveries / self.orders_count * 100, 1)


class BOMItem(BaseModel):
    """One material line of a bill of materials."""

    material_product_id: UUID
    material_name: str  # denormalized for display; id remains the reference
    quantity: float
    unit: str = "pcs"


class BOM(BaseModel):
    """Bill of Materials — versioned.

    A BOM row is an immutable revision. ``bom_id`` identifies the BOM family
    (all revisions of one product's recipe); ``version`` increments per
    revision; exactly one revision has ``is_active=True`` per family.
    """

    id: UUID = Field(default_factory=uuid4)  # this revision's id
    bom_id: UUID = Field(default_factory=uuid4)  # family id shared by revisions
    factory_id: UUID
    product_id: UUID
    version: int = 1
    items: List[BOMItem] = []
    notes: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = None
    metadata: Dict[str, Any] = {}


class MachineStatus(str, Enum):
    RUNNING = "running"
    IDLE = "idle"
    MAINTENANCE = "maintenance"
    DOWN = "down"


class Machine(BaseModel):
    """Machine master record."""

    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    code: str
    name: str
    line_id: Optional[UUID] = None  # ProductionLine it belongs to
    status: MachineStatus = MachineStatus.IDLE
    # Accumulated performance figures (hours).
    downtime_hours: float = 0.0
    maintenance_hours: float = 0.0
    last_maintenance_at: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

    @computed_field
    @property
    def total_lost_hours(self) -> float:
        return round(self.downtime_hours + self.maintenance_hours, 2)


class ProductionLineStatus(str, Enum):
    RUNNING = "running"
    STOPPED = "stopped"


class ProductionLine(BaseModel):
    """Production line master record."""

    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    code: str
    name: str
    target_units: float = 0.0
    actual_units: float = 0.0
    status: ProductionLineStatus = ProductionLineStatus.RUNNING
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

    @computed_field
    @property
    def efficiency(self) -> int:
        if self.target_units <= 0:
            return 0
        return round(self.actual_units / self.target_units * 100)
