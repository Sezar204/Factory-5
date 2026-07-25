from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional
from uuid import UUID

from src.api.auth import get_current_user_dependency
from src.api.deps import get_db, get_factory
from src.application.helpers import resolve_factory
from src.domain.models.audit import audit_repository, versioning_service

router = APIRouter(prefix="/api/v1/factories/{factory_id}/audit", tags=["audit"])


@router.get("/logs")
async def get_audit_logs(
    factory_id: str,
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    entity_id: Optional[str] = Query(None, description="Filter by entity ID"),
    action: Optional[str] = Query(None, description="Filter by action"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    token_data = Depends(get_current_user_dependency),
    db = Depends(get_db),
):
    """Get audit logs for a factory."""
    factory = resolve_factory(db, factory_id)
    if factory is None:
        raise HTTPException(status_code=404, detail="Factory not found")

    logs = audit_repository.get_all(
        factory_id=factory.id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        limit=limit,
        offset=offset
    )
    return {
        "items": [l.model_dump() for l in logs],
        "total": len(logs),
        "limit": limit,
        "offset": offset
    }


@router.get("/logs/entity/{entity_type}/{entity_id}")
async def get_entity_audit_logs(
    factory_id: str,
    entity_type: str,
    entity_id: str,
    limit: int = Query(50, ge=1, le=200),
    token_data = Depends(get_current_user_dependency)
):
    """Get audit logs for a specific entity."""
    logs = audit_repository.get_by_entity(entity_type, entity_id)
    return {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "logs": [l.model_dump() for l in logs[:limit]],
        "total": len(logs)
    }


@router.get("/versions/{entity_type}/{entity_id}")
async def get_entity_versions(
    factory_id: str,
    entity_type: str,
    entity_id: str,
    token_data = Depends(get_current_user_dependency)
):
    """Get version history for a specific entity."""
    versions = versioning_service.get_history(entity_type, entity_id)
    return {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "versions": [v.model_dump() for v in versions],
        "total": len(versions)
    }


@router.get("/versions/{entity_type}/{entity_id}/{version}")
async def get_entity_version(
    factory_id: str,
    entity_type: str,
    entity_id: str,
    version: int,
    token_data = Depends(get_current_user_dependency)
):
    """Get a specific version of an entity."""
    version_data = versioning_service.get_version(entity_type, entity_id, version)
    if not version_data:
        raise HTTPException(status_code=404, detail="Version not found")
    return version_data.model_dump()


@router.post("/version")
async def create_version(
    factory_id: str,
    entity_type: str,
    entity_id: str,
    snapshot: dict,
    change_reason: Optional[str] = None,
    token_data = Depends(get_current_user_dependency)
):
    """Create a new version of an entity."""
    version = versioning_service.create_version(
        entity_type=entity_type,
        entity_id=entity_id,
        snapshot=snapshot,
        changed_by=token_data.get("sub", "system"),
        change_reason=change_reason
    )
    return {
        "message": "Version created",
        "version": version.model_dump()
    }