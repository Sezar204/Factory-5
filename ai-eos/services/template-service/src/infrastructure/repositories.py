from sqlalchemy.orm import Session
from sqlalchemy import desc
from uuid import UUID
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

from .models import (
    FactoryModel,
    OperationalModelModel,
    DecisionModel,
    RuleModel,
    AlertModel,
    InventoryModel,
    TaskModel,
    ReportModel,
    ProductionLineModel,
    PurchaseOrderModel,
    MaintenanceTaskModel,
)
from src.domain.models.factory import Factory, FactoryStatus
from src.domain.models.decision import (
    Decision,
    DecisionStatus,
    DecisionPriority,
    DecisionSource,
    Recommendation,
    Task,
    TaskStatus,
    Evidence,
    Explanation,
)
from src.domain.models.rules import Rule, Alert, RuleType, RuleSeverity, RuleStatus, RuleCondition, RuleAction
from src.domain.models.operational_model import OperationalModel


class FactoryRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, factory: Factory) -> Factory:
        model = self.session.query(FactoryModel).filter_by(id=factory.id).first()
        if model:
            model.name = factory.name
            model.code = factory.code
            model.description = factory.description
            model.status = factory.status.model_dump()
            model.data_quality_score = factory.data_quality_score
            model.last_import = factory.last_import
            model.last_backup = factory.last_backup
            model.is_active = factory.is_active
            model.updated_at = datetime.now(timezone.utc)
        else:
            model = FactoryModel(
                id=factory.id,
                name=factory.name,
                code=factory.code,
                description=factory.description,
                status=factory.status.model_dump(),
                data_quality_score=factory.data_quality_score,
                last_import=factory.last_import,
                last_backup=factory.last_backup,
                is_active=factory.is_active,
            )
            self.session.add(model)
        self.session.commit()
        return factory

    def get_by_id(self, factory_id: UUID) -> Optional[Factory]:
        model = self.session.query(FactoryModel).filter_by(id=factory_id).first()
        if not model:
            return None
        return Factory(
            id=model.id,
            name=model.name,
            code=model.code,
            description=model.description,
            status=FactoryStatus(**model.status) if model.status else FactoryStatus(
                overall_health="Unknown",
                sales_status="Unknown",
                production_status="Unknown",
                inventory_status="Unknown",
                purchasing_status="Unknown",
                maintenance_status="Unknown",
            ),
            data_quality_score=model.data_quality_score,
            last_import=model.last_import,
            last_backup=model.last_backup,
            is_active=model.is_active,
        )

    def get_all(self, active_only: bool = True) -> List[Factory]:
        query = self.session.query(FactoryModel)
        if active_only:
            query = query.filter_by(is_active=True)
        models = query.order_by(FactoryModel.created_at.desc()).all()
        return [
            Factory(
                id=m.id,
                name=m.name,
                code=m.code,
                description=m.description,
                status=FactoryStatus(**m.status) if m.status else FactoryStatus(
                    overall_health="Unknown",
                    sales_status="Unknown",
                    production_status="Unknown",
                    inventory_status="Unknown",
                    purchasing_status="Unknown",
                    maintenance_status="Unknown",
                ),
                data_quality_score=m.data_quality_score,
                last_import=m.last_import,
                last_backup=m.last_backup,
                is_active=m.is_active,
            )
            for m in models
        ]


class DecisionRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, decision: Decision) -> Decision:
        model = self.session.query(DecisionModel).filter_by(id=decision.id).first()
        if model:
            model.title = decision.title
            model.description = decision.description
            model.priority = decision.priority.value
            model.status = decision.status.value
            model.source = decision.source.value
            model.confidence_score = decision.confidence_score
            model.expected_impact = decision.expected_impact
            model.actual_impact = decision.actual_impact
            model.reviewed_by = decision.reviewed_by
            model.reviewed_at = decision.reviewed_at
            model.approved_by = decision.approved_by
            model.approved_at = decision.approved_at
            model.rejected_by = decision.rejected_by
            model.rejected_at = decision.rejected_at
            model.rejection_reason = decision.rejection_reason
            model.executed_at = decision.executed_at
            model.completed_at = decision.completed_at
            model.evaluated_at = decision.evaluated_at
            model.closed_at = decision.closed_at
            model.recommendation_id = decision.recommendation_id
            model.task_ids = decision.task_ids
            model.outcome_id = decision.outcome_id
            model.evidence = [e.model_dump() for e in decision.evidence] if decision.evidence else []
            model.explanation = decision.explanation.model_dump() if decision.explanation else None
            model.audit_trail = decision.audit_trail
            model.version += 1
            model.updated_at = datetime.now(timezone.utc)
        else:
            model = DecisionModel(
                id=decision.id,
                factory_id=decision.factory_id,
                title=decision.title,
                description=decision.description,
                priority=decision.priority.value,
                status=decision.status.value,
                source=decision.source.value,
                confidence_score=decision.confidence_score,
                expected_impact=decision.expected_impact,
                actual_impact=decision.actual_impact,
                reviewed_by=decision.reviewed_by,
                reviewed_at=decision.reviewed_at,
                approved_by=decision.approved_by,
                approved_at=decision.approved_at,
                rejected_by=decision.rejected_by,
                rejected_at=decision.rejected_at,
                rejection_reason=decision.rejection_reason,
                executed_at=decision.executed_at,
                completed_at=decision.completed_at,
                evaluated_at=decision.evaluated_at,
                closed_at=decision.closed_at,
                recommendation_id=decision.recommendation_id,
                task_ids=decision.task_ids,
                outcome_id=decision.outcome_id,
                evidence=[e.model_dump() for e in decision.evidence] if decision.evidence else [],
                explanation=decision.explanation.model_dump() if decision.explanation else None,
                audit_trail=decision.audit_trail,
            )
            self.session.add(model)
        self.session.commit()
        return decision

    def get_by_id(self, decision_id: UUID) -> Optional[Decision]:
        model = self.session.query(DecisionModel).filter_by(id=decision_id).first()
        if not model:
            return None

        return Decision(
            id=model.id,
            factory_id=model.factory_id,
            version=model.version,
            title=model.title,
            description=model.description,
            priority=DecisionPriority(model.priority),
            status=DecisionStatus(model.status),
            source=DecisionSource(model.source),
            confidence_score=model.confidence_score,
            expected_impact=model.expected_impact or {},
            actual_impact=model.actual_impact,
            reviewed_by=model.reviewed_by,
            reviewed_at=model.reviewed_at,
            approved_by=model.approved_by,
            approved_at=model.approved_at,
            rejected_by=model.rejected_by,
            rejected_at=model.rejected_at,
            rejection_reason=model.rejection_reason,
            executed_at=model.executed_at,
            completed_at=model.completed_at,
            evaluated_at=model.evaluated_at,
            closed_at=model.closed_at,
            recommendation_id=model.recommendation_id,
            task_ids=model.task_ids or [],
            outcome_id=model.outcome_id,
            evidence=[Evidence(**e) for e in (model.evidence or [])],
            explanation=Explanation(**model.explanation) if model.explanation else None,
            audit_trail=model.audit_trail or [],
        )

    def get_by_factory(self, factory_id: UUID) -> List[Decision]:
        models = self.session.query(DecisionModel).filter_by(factory_id=factory_id).all()
        return [self._to_domain(m) for m in models]

    def _to_domain(self, model: DecisionModel) -> Decision:
        return Decision(
            id=model.id,
            factory_id=model.factory_id,
            version=model.version,
            title=model.title,
            description=model.description,
            priority=DecisionPriority(model.priority),
            status=DecisionStatus(model.status),
            source=DecisionSource(model.source),
            confidence_score=model.confidence_score,
            expected_impact=model.expected_impact or {},
            actual_impact=model.actual_impact,
            reviewed_by=model.reviewed_by,
            reviewed_at=model.reviewed_at,
            approved_by=model.approved_by,
            approved_at=model.approved_at,
            rejected_by=model.rejected_by,
            rejected_at=model.rejected_at,
            rejection_reason=model.rejection_reason,
            executed_at=model.executed_at,
            completed_at=model.completed_at,
            evaluated_at=model.evaluated_at,
            closed_at=model.closed_at,
            recommendation_id=model.recommendation_id,
            task_ids=model.task_ids or [],
            outcome_id=model.outcome_id,
            evidence=[Evidence(**e) for e in (model.evidence or [])],
            explanation=Explanation(**model.explanation) if model.explanation else None,
            audit_trail=model.audit_trail or [],
        )


class RuleRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, rule: Rule) -> Rule:
        model = self.session.query(RuleModel).filter_by(id=rule.id).first()
        if model:
            model.name = rule.name
            model.description = rule.description
            model.type = rule.type.value
            model.severity = rule.severity.value
            model.status = rule.status.value
            model.conditions = [c.model_dump() for c in rule.conditions]
            model.actions = [a.model_dump() for a in rule.actions]
            model.priority = rule.priority
            model.is_active = rule.is_active
            model.last_triggered_at = rule.last_triggered_at
            model.trigger_count = rule.trigger_count
            model.updated_at = datetime.now(timezone.utc)
        else:
            model = RuleModel(
                id=rule.id,
                factory_id=rule.factory_id,
                name=rule.name,
                description=rule.description,
                type=rule.type.value,
                severity=rule.severity.value,
                status=rule.status.value,
                conditions=[c.model_dump() for c in rule.conditions],
                actions=[a.model_dump() for a in rule.actions],
                priority=rule.priority,
                is_active=rule.is_active,
                last_triggered_at=rule.last_triggered_at,
                trigger_count=rule.trigger_count,
            )
            self.session.add(model)
        self.session.commit()
        return rule

    def get_by_id(self, rule_id: UUID) -> Optional[Rule]:
        model = self.session.query(RuleModel).filter_by(id=rule_id).first()
        if not model:
            return None
        return self._to_domain(model)

    def get_active_by_factory(self, factory_id: UUID) -> List[Rule]:
        models = self.session.query(RuleModel).filter_by(
            factory_id=factory_id, is_active=True
        ).all()
        return [self._to_domain(m) for m in models]

    def get_by_factory(self, factory_id: UUID) -> List[Rule]:
        models = self.session.query(RuleModel).filter_by(factory_id=factory_id).all()
        return [self._to_domain(m) for m in models]

    def _to_domain(self, model: RuleModel) -> Rule:
        return Rule(
            id=model.id,
            factory_id=model.factory_id,
            name=model.name,
            description=model.description,
            type=RuleType(model.type),
            severity=RuleSeverity(model.severity),
            status=RuleStatus(model.status),
            conditions=[RuleCondition(**c) for c in (model.conditions or [])],
            actions=[RuleAction(**a) for a in (model.actions or [])],
            priority=model.priority,
            is_active=model.is_active,
            last_triggered_at=model.last_triggered_at,
            trigger_count=model.trigger_count,
        )


class AlertRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, alert: Alert) -> Alert:
        model = AlertModel(
            id=alert.id,
            factory_id=alert.factory_id,
            rule_id=alert.rule_id,
            title=alert.title,
            description=alert.description,
            severity=alert.severity.value,
            status=alert.status,
            triggered_at=alert.triggered_at,
            acknowledged_at=alert.acknowledged_at,
            resolved_at=alert.resolved_at,
            resolution_notes=alert.resolution_notes,
            metadata=alert.metadata,
        )
        self.session.add(model)
        self.session.commit()
        return alert

    def get_by_factory(self, factory_id: UUID, status: Optional[str] = None) -> List[Alert]:
        query = self.session.query(AlertModel).filter_by(factory_id=factory_id)
        if status:
            query = query.filter_by(status=status)
        models = query.order_by(AlertModel.triggered_at.desc()).all()
        return [self._to_domain(m) for m in models]

    def get_by_id(self, alert_id: UUID) -> Optional[Alert]:
        model = self.session.query(AlertModel).filter_by(id=alert_id).first()
        if not model:
            return None
        return self._to_domain(model)

    def update_status(self, alert_id: UUID, status: str) -> Optional[Alert]:
        model = self.session.query(AlertModel).filter_by(id=alert_id).first()
        if not model:
            return None
        model.status = status
        if status == "acknowledged":
            model.acknowledged_at = datetime.now(timezone.utc)
        elif status == "resolved":
            model.resolved_at = datetime.now(timezone.utc)
        self.session.commit()
        return self._to_domain(model)

    def _to_domain(self, model: AlertModel) -> Alert:
        return Alert(
            id=model.id,
            factory_id=model.factory_id,
            rule_id=model.rule_id,
            title=model.title,
            description=model.description,
            severity=RuleSeverity(model.severity),
            status=model.status,
            triggered_at=model.triggered_at,
            acknowledged_at=model.acknowledged_at,
            resolved_at=model.resolved_at,
            resolution_notes=model.resolution_notes,
            metadata=model.metadata or {},
        )


class InventoryRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_factory(self, factory_id: UUID) -> List[dict]:
        models = self.session.query(InventoryModel).filter_by(factory_id=factory_id).all()
        return [
            {
                "id": str(m.id),
                "product_code": m.product_code,
                "name": m.name,
                "quantity": m.quantity,
                "reorder_level": m.reorder_level,
                "value": m.value,
                "status": m.status,
                "unit": m.unit,
            }
            for m in models
        ]


class TaskRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, task: Task) -> Task:
        model = self.session.query(TaskModel).filter_by(id=task.id).first()
        if model:
            model.title = task.title
            model.description = task.description
            model.priority = task.priority.value
            model.status = task.status.value
            model.assigned_to = task.assigned_to
            model.assigned_at = task.assigned_at
            model.due_date = task.due_date
            model.started_at = task.started_at
            model.completed_at = task.completed_at
            model.verified_at = task.verified_at
            model.updated_at = datetime.now(timezone.utc)
        else:
            model = TaskModel(
                id=task.id,
                factory_id=task.factory_id,
                decision_id=task.decision_id,
                alert_id=task.alert_id,
                title=task.title,
                description=task.description,
                priority=task.priority.value,
                status=task.status.value,
                assigned_to=task.assigned_to,
                assigned_at=task.assigned_at,
                due_date=task.due_date,
                started_at=task.started_at,
                completed_at=task.completed_at,
                verified_at=task.verified_at,
            )
            self.session.add(model)
        self.session.commit()
        return task

    def get_by_factory(self, factory_id: UUID) -> List[Task]:
        models = self.session.query(TaskModel).filter_by(factory_id=factory_id).all()
        return [self._to_domain(m) for m in models]

    def _to_domain(self, model: TaskModel) -> Task:
        return Task(
            id=model.id,
            factory_id=model.factory_id,
            version=model.version or 1,
            title=model.title,
            description=model.description,
            priority=model.priority,
            status=model.status,
            decision_id=model.decision_id,
            alert_id=model.alert_id,
            assigned_to=model.assigned_to,
            assigned_at=model.assigned_at,
            due_date=model.due_date,
            started_at=model.started_at,
            completed_at=model.completed_at,
            verified_at=model.verified_at,
        )


class OperationalModelRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, model: OperationalModel) -> OperationalModel:
        db_model = self.session.query(OperationalModelModel).filter_by(factory_id=model.factory_id).first()
        if db_model:
            db_model.version = model.version
            db_model.state = model.overall_health
            db_model.demand_profile = [p.model_dump() for p in model.demand_profile]
            db_model.supply_chain = model.supply_chain.model_dump()
            db_model.capacity_profiles = [c.model_dump() for c in model.capacity_profiles]
            db_model.constraints = [c.model_dump() for c in model.constraints]
            db_model.data_quality_score = model.data_quality_score
            db_model.regenerated_at = model.regenerated_at
            db_model.updated_at = datetime.now(timezone.utc)
        else:
            db_model = OperationalModelModel(
                id=model.id,
                factory_id=model.factory_id,
                version=model.version,
                state=model.overall_health,
                demand_profile=[p.model_dump() for p in model.demand_profile],
                supply_chain=model.supply_chain.model_dump(),
                capacity_profiles=[c.model_dump() for c in model.capacity_profiles],
                constraints=[c.model_dump() for c in model.constraints],
                data_quality_score=model.data_quality_score,
                regenerated_at=model.regenerated_at,
            )
            self.session.add(db_model)
        self.session.commit()
        return model

    def get_by_factory(self, factory_id: UUID) -> Optional[OperationalModel]:
        model = self.session.query(OperationalModelModel).filter_by(factory_id=factory_id).first()
        if not model:
            return None
        return self._to_domain(model)

    def _to_domain(self, model: OperationalModelModel) -> OperationalModel:
        from src.domain.models.operational_model import (
            OperationalModel,
            DemandProfile,
            SupplyChain,
            CapacityProfile,
            Constraint,
            TimeSeriesData,
            ConstraintType,
        )
        return OperationalModel(
            id=model.id,
            factory_id=model.factory_id,
            version=model.version,
            regenerated_at=model.regenerated_at,
            demand_profile=[DemandProfile(**p) for p in (model.demand_profile or [])],
            supply_chain=SupplyChain(**model.supply_chain) if model.supply_chain else SupplyChain(),
            capacity_profiles=[CapacityProfile(**c) for c in (model.capacity_profiles or [])],
            constraints=[Constraint(**c) for c in (model.constraints or [])],
            overall_health=model.state or "healthy",
            data_quality_score=model.data_quality_score or 100.0,
        )