from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

class EntityVersion(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    entity_type: str
    entity_id: str
    version: int
    snapshot: dict
    changes: Optional[dict] = None
    changed_by: str
    change_reason: Optional[str] = None
    import_batch_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class VersioningService:
    def __init__(self):
        self._versions: dict[str, list[EntityVersion]] = {}
    
    def create_version(self, entity_type: str, entity_id: str, 
                       snapshot: dict, changed_by: str,
                       change_reason: Optional[str] = None,
                       import_batch_id: Optional[str] = None) -> EntityVersion:
        key = f"{entity_type}:{entity_id}"
        versions = self._versions.get(key, [])
        next_version = len(versions) + 1
        
        version = EntityVersion(
            entity_type=entity_type,
            entity_id=entity_id,
            version=next_version,
            snapshot=snapshot,
            changes=self._get_changes(versions, snapshot) if versions else None,
            changed_by=changed_by,
            change_reason=change_reason,
            import_batch_id=import_batch_id
        )
        versions.append(version)
        self._versions[key] = versions
        return version
    
    def get_version(self, entity_type: str, entity_id: str, 
                    version: Optional[int] = None) -> EntityVersion:
        key = f"{entity_type}:{entity_id}"
        versions = self._versions.get(key, [])
        if not versions:
            return None
        if version:
            for v in versions:
                if v.version == version:
                    return v
            return None
        return versions[-1]  # Latest version
    
    def get_history(self, entity_type: str, entity_id: str) -> list[EntityVersion]:
        key = f"{entity_type}:{entity_id}"
        return self._versions.get(key, [])
    
    def _get_changes(self, versions: list, snapshot: dict) -> dict:
        if not versions:
            return None
        prev = versions[-1].snapshot
        changes = {}
        for key in set(prev.keys()) | set(snapshot.keys()):
            if prev.get(key) != snapshot.get(key):
                changes[key] = {
                    "old": prev.get(key),
                    "new": snapshot.get(key)
                }
        return changes if changes else None

versioning_service = VersioningService()