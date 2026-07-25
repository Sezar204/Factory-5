"""Operational Model API routes.

The Operational Model is the Source of Truth (principle #7). It is
regenerated on demand here and automatically after every completed import
(via the ``ImportCompletedEvent`` handler).
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_factory
from src.application.operational_model import OperationalModelService
from src.domain.models.factory import Factory
from src.domain.models.operational_model import Constraint, DemandProfile

router = APIRouter(prefix="/api/v1/factories/{factory_id}/operational-model", tags=["operational-model"])


@router.get("")
async def get_operational_model(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    """Get the operational model for a factory (created on first access)."""
    return OperationalModelService(db).get_or_create_default(factory.id)


@router.post("/regenerate")
async def regenerate_operational_model(
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    model = OperationalModelService(db).regenerate(factory.id)
    return {"message": "Model regenerated", "version": model.version}


@router.post("/demand")
async def update_demand(
    demand_data: DemandProfile,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    model = OperationalModelService(db).add_demand_profile(factory.id, demand_data)
    return {"message": "Demand updated", "version": model.version}


@router.post("/constraints")
async def add_constraint(
    constraint: Constraint,
    factory: Factory = Depends(get_factory),
    db: Session = Depends(get_db),
):
    model = OperationalModelService(db).add_constraint(factory.id, constraint)
    return {"message": "Constraint added", "version": model.version}
