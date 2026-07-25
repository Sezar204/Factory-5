"""Factory API routes."""

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.api.auth import get_current_user_dependency
from src.api.deps import get_db, get_factory
from src.application.factories import FactoryService
from src.application.schemas import FactoryCreate
from src.domain.models.factory import Factory

router = APIRouter(prefix="/api/v1/factories", tags=["factories"])


@router.get("", response_model=List[Factory], status_code=status.HTTP_200_OK)
async def get_factories(
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return FactoryService(db).list_factories()


@router.get("/{factory_id}", response_model=Factory, status_code=status.HTTP_200_OK)
async def get_factory_by_id(
    factory: Factory = Depends(get_factory),
    token_data=Depends(get_current_user_dependency),
):
    """Get a specific factory by ID."""
    return factory


@router.post("", response_model=Factory, status_code=status.HTTP_201_CREATED)
async def create_factory(
    payload: FactoryCreate,
    db: Session = Depends(get_db),
    token_data=Depends(get_current_user_dependency),
):
    return FactoryService(db).create_factory(payload)
