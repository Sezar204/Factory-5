from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field, UUID4


class FactoryStatus(BaseModel):
    overall_health: str  # Healthy, Warning, Critical
    sales_status: str
    production_status: str
    inventory_status: str
    purchasing_status: str
    maintenance_status: str


class Factory(BaseModel):
    id: UUID4 = Field(default_factory=uuid4)
    name: str
    code: str
    description: Optional[str] = None
    status: FactoryStatus
    data_quality_score: float
    last_import: Optional[datetime] = None
    last_backup: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
