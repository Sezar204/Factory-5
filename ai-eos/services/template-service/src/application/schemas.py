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
