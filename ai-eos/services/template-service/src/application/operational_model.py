"""Operational Model context — use cases.

The Operational Model is the Source of Truth (principle #7): analytics,
rules, decisions and AI all consume it. It is regenerated after imports
and on demand.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.application.helpers import publish_event
from src.domain.models.events import OperationalModelUpdatedEvent
from src.domain.models.operational_model import (
    CapacityProfile,
    Constraint,
    ConstraintType,
    DemandProfile,
    OperationalModel,
    SupplyChain,
    TimeSeriesData,
)
from src.infrastructure.repositories import OperationalModelRepository

logger = logging.getLogger(__name__)


def build_default_operational_model(factory_id: UUID) -> OperationalModel:
    """Build the default operational model for a factory (baseline data)."""
    now = datetime.now(timezone.utc)

    actual_demand = [
        TimeSeriesData(
            timestamp=now - timedelta(days=i),
            value=1000 + (i * 50) + (i % 7) * 30,
        )
        for i in range(30)
    ]
    forecast_demand = [
        TimeSeriesData(
            timestamp=now + timedelta(days=i),
            value=1050 + (i * 30) + (i % 7) * 20,
        )
        for i in range(30)
    ]

    return OperationalModel(
        factory_id=factory_id,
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


class OperationalModelService:
    """Commands and queries for the Operational Model bounded context."""

    def __init__(self, session: Session):
        self.repo = OperationalModelRepository(session)

    def get_model(self, factory_id: UUID) -> Optional[OperationalModel]:
        return self.repo.get_by_factory(factory_id)

    def get_or_create_default(self, factory_id: UUID) -> OperationalModel:
        model = self.repo.get_by_factory(factory_id)
        if model is None:
            model = build_default_operational_model(factory_id)
            self.repo.save(model)
            logger.info(f"Default operational model created for factory {factory_id}")
        return model

    def regenerate(self, factory_id: UUID) -> OperationalModel:
        """Regenerate the operational model (bumps the version)."""
        model = self.get_or_create_default(factory_id)
        model.version += 1
        model.regenerated_at = datetime.now(timezone.utc)
        self.repo.save(model)

        publish_event(OperationalModelUpdatedEvent(
            factory_id=str(factory_id),
            version=model.version,
        ))
        logger.info(f"Operational model regenerated for factory {factory_id} (v{model.version})")
        return model

    def add_demand_profile(self, factory_id: UUID, demand: DemandProfile) -> OperationalModel:
        model = self.get_or_create_default(factory_id)
        model.demand_profile.append(demand)
        model.version += 1
        return self.repo.save(model)

    def add_constraint(self, factory_id: UUID, constraint: Constraint) -> OperationalModel:
        model = self.get_or_create_default(factory_id)
        model.constraints.append(constraint)
        model.version += 1
        return self.repo.save(model)
