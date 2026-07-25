"""Factory context — use cases (commands and queries)."""

import logging
from typing import List

from sqlalchemy.orm import Session

from src.application.schemas import FactoryCreate
from src.domain.models.factory import Factory
from src.infrastructure.repositories import FactoryRepository

logger = logging.getLogger(__name__)


class FactoryService:
    """Commands and queries for the Factory bounded context."""

    def __init__(self, session: Session):
        self.repo = FactoryRepository(session)

    def list_factories(self) -> List[Factory]:
        return self.repo.list_all()

    def create_factory(self, payload: FactoryCreate) -> Factory:
        factory = Factory(**payload.model_dump())
        self.repo.add(factory)
        logger.info(f"Factory created: {factory.name} ({factory.id})")
        return factory
