from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from enum import Enum


class DemandType(str, Enum):
    ACTUAL = "actual"
    FORECAST = "forecast"
    CONSUMPTION = "consumption"


class SupplyType(str, Enum):
    INVENTORY = "inventory"
    PURCHASING = "purchasing"
    PRODUCTION = "production"
    RETURNS = "returns"


class CapacityType(str, Enum):
    THEORETICAL = "theoretical"
    PRACTICAL = "practical"
    AVAILABLE = "available"
    UTILIZED = "utilized"


class ConstraintType(str, Enum):
    MACHINE = "machine"
    MATERIAL = "material"
    LABOR = "labor"
    POLICY = "policy"
    TIME = "time"


class TimeSeriesData(BaseModel):
    """Time series data point."""
    timestamp: datetime
    value: float
    unit: str = "units"


class DemandProfile(BaseModel):
    """Demand profile for a product or factory."""
    product_id: Optional[UUID] = None
    actual_demand: List[TimeSeriesData] = []
    forecast_demand: List[TimeSeriesData] = []
    consumption: List[TimeSeriesData] = []
    
    def get_total_actual(self) -> float:
        return sum(d.value for d in self.actual_demand)
    
    def get_total_forecast(self) -> float:
        return sum(d.value for d in self.forecast_demand)
    
    def get_forecast_accuracy(self) -> float:
        if not self.actual_demand or not self.forecast_demand:
            return 0.0
        # Simple accuracy calculation
        return 85.0  # Placeholder


class SupplyChain(BaseModel):
    """Supply chain status."""
    inventory: Dict[str, float] = {}  # product_id -> quantity
    purchasing: Dict[str, float] = {}  # product_id -> on_order
    production: Dict[str, float] = {}  # product_id -> planned
    returns: Dict[str, float] = {}  # product_id -> returned
    
    def get_total_supply(self) -> float:
        return sum(self.inventory.values()) + sum(self.purchasing.values())


class CapacityProfile(BaseModel):
    """Capacity profile for a production line or factory."""
    line_id: Optional[UUID] = None
    theoretical: float = 0.0
    practical: float = 0.0
    available: float = 0.0
    utilized: float = 0.0
    
    @property
    def utilization_rate(self) -> float:
        if self.available == 0:
            return 0.0
        return (self.utilized / self.available) * 100
    
    @property
    def efficiency(self) -> float:
        if self.theoretical == 0:
            return 0.0
        return (self.utilized / self.theoretical) * 100


class Constraint(BaseModel):
    """Operational constraint."""
    id: UUID = Field(default_factory=uuid4)
    type: ConstraintType
    description: str
    value: float
    unit: str
    severity: str = "medium"  # low, medium, high
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


class OperationalModel(BaseModel):
    """Complete operational model for a factory."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    version: int = 1
    regenerated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Demand
    demand_profile: List[DemandProfile] = []
    
    # Supply
    supply_chain: SupplyChain = SupplyChain()
    
    # Capacity
    capacity_profiles: List[CapacityProfile] = []
    
    # Constraints
    constraints: List[Constraint] = []
    
    # Overall state
    overall_health: str = "healthy"  # healthy, warning, critical
    
    # Metadata
    source_import_batch_ids: List[UUID] = []
    data_quality_score: float = 100.0
    
    def get_demand_summary(self) -> Dict[str, float]:
        """Get demand summary."""
        total_actual = sum(p.get_total_actual() for p in self.demand_profile)
        total_forecast = sum(p.get_total_forecast() for p in self.demand_profile)
        return {
            "total_actual": total_actual,
            "total_forecast": total_forecast,
            "forecast_accuracy": 85.0,
        }
    
    def get_supply_summary(self) -> Dict[str, float]:
        """Get supply summary."""
        return {
            "total_inventory": sum(self.supply_chain.inventory.values()),
            "total_on_order": sum(self.supply_chain.purchasing.values()),
            "total_planned": sum(self.supply_chain.production.values()),
        }
    
    def get_capacity_summary(self) -> Dict[str, float]:
        """Get capacity summary."""
        if not self.capacity_profiles:
            return {
                "average_utilization": 0.0,
                "average_efficiency": 0.0,
            }
        avg_util = sum(c.utilization_rate for c in self.capacity_profiles) / len(self.capacity_profiles)
        avg_eff = sum(c.efficiency for c in self.capacity_profiles) / len(self.capacity_profiles)
        return {
            "average_utilization": avg_util,
            "average_efficiency": avg_eff,
        }
    
    def get_active_constraints(self) -> List[Constraint]:
        """Get active constraints."""
        return [c for c in self.constraints if c.is_active]