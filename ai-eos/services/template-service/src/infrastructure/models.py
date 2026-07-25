from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, JSON,
    ForeignKey, UUID, Text, Enum
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from uuid import uuid4
import enum

Base = declarative_base()


class FactoryModel(Base):
    __tablename__ = "factories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False)
    code = Column(String(50), nullable=False, unique=True)
    description = Column(Text)
    status = Column(JSON, nullable=False)
    data_quality_score = Column(Float, default=0.0)
    last_import = Column(DateTime)
    last_backup = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class OperationalModelModel(Base):
    __tablename__ = "operational_models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)
    version = Column(Integer, default=1)
    state = Column(String(50), default="healthy")
    demand_profile = Column(JSON, default=list)
    supply_chain = Column(JSON, default=dict)
    capacity_profiles = Column(JSON, default=list)
    constraints = Column(JSON, default=list)
    data_quality_score = Column(Float, default=100.0)
    regenerated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    source_import_batch_ids = Column(JSON, default=list)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class DecisionModel(Base):
    __tablename__ = "decisions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)
    version = Column(Integer, default=1)

    title = Column(String(255), nullable=False)
    description = Column(Text)
    priority = Column(String(10), default="p3")
    status = Column(String(50), default="detected")
    source = Column(String(50), default="user")

    confidence_score = Column(Float, default=0.0)
    expected_impact = Column(JSON, default=dict)
    actual_impact = Column(JSON)

    reviewed_by = Column(String(255))
    reviewed_at = Column(DateTime)
    approved_by = Column(String(255))
    approved_at = Column(DateTime)
    rejected_by = Column(String(255))
    rejected_at = Column(DateTime)
    rejection_reason = Column(Text)

    executed_at = Column(DateTime)
    completed_at = Column(DateTime)
    evaluated_at = Column(DateTime)
    closed_at = Column(DateTime)

    recommendation_id = Column(UUID(as_uuid=True))
    task_ids = Column(JSON, default=list)
    outcome_id = Column(UUID(as_uuid=True))

    evidence = Column(JSON, default=list)
    explanation = Column(JSON)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    audit_trail = Column(JSON, default=list)


class RuleModel(Base):
    __tablename__ = "rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)

    name = Column(String(255), nullable=False)
    description = Column(Text)
    type = Column(String(50), default="alert")
    severity = Column(String(50), default="medium")
    status = Column(String(50), default="draft")

    conditions = Column(JSON, default=list)
    actions = Column(JSON, default=list)
    priority = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_triggered_at = Column(DateTime)
    trigger_count = Column(Integer, default=0)


class AlertModel(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("rules.id"))

    title = Column(String(255), nullable=False)
    description = Column(Text)
    severity = Column(String(50), nullable=False)
    status = Column(String(50), default="active")

    triggered_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    resolution_notes = Column(Text)
    metadata = Column(JSON, default=dict)


class InventoryModel(Base):
    __tablename__ = "inventory"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)

    product_code = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Float, default=0.0)
    reorder_level = Column(Float, default=0.0)
    value = Column(Float, default=0.0)
    status = Column(String(50), default="In Stock")
    unit = Column(String(20), default="units")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)
    decision_id = Column(UUID(as_uuid=True), ForeignKey("decisions.id"))
    alert_id = Column(UUID(as_uuid=True))

    title = Column(String(255), nullable=False)
    description = Column(Text)
    priority = Column(String(10), default="p3")
    status = Column(String(50), default="created")

    assigned_to = Column(String(255))
    assigned_at = Column(DateTime)
    due_date = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    verified_at = Column(DateTime)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ReportModel(Base):
    __tablename__ = "reports"

    id = Column(String(50), primary_key=True)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    format = Column(String(20), default="PDF")
    last_run = Column(DateTime)
    config = Column(JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ProductionLineModel(Base):
    __tablename__ = "production_lines"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)

    name = Column(String(100), nullable=False)
    code = Column(String(50), nullable=False)
    target = Column(Float, default=0.0)
    actual = Column(Float, default=0.0)
    efficiency = Column(Float, default=0.0)
    capacity_per_hour = Column(Float, default=0.0)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class PurchaseOrderModel(Base):
    __tablename__ = "purchase_orders"

    id = Column(String(50), primary_key=True)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)

    supplier = Column(String(255), nullable=False)
    material = Column(String(255), nullable=False)
    quantity = Column(Float, default=0.0)
    status = Column(String(50), default="Pending")
    date = Column(String(20))

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class MaintenanceTaskModel(Base):
    __tablename__ = "maintenance_tasks"

    id = Column(String(50), primary_key=True)
    factory_id = Column(UUID(as_uuid=True), ForeignKey("factories.id"), nullable=False)

    machine = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    status = Column(String(50), default="Scheduled")
    date = Column(String(20))

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))