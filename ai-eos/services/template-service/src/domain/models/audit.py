from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class AuditLog(BaseModel):
    """Audit log entry."""
    id: UUID = Field(default_factory=uuid4)
    factory_id: UUID
    user_id: str
    user_roles: List[str] = []
    action: str  # CREATE, UPDATE, DELETE, APPROVE, REJECT, EXECUTE, etc.
    entity_type: str
    entity_id: str
    old_value: Optional[Dict[str, Any]] = None
    new_value: Optional[Dict[str, Any]] = None
    changes: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}


class EntityVersion(BaseModel):
    """Entity version snapshot."""
    id: UUID = Field(default_factory=uuid4)
    entity_type: str
    entity_id: str
    version: int
    snapshot: Dict[str, Any]
    changes: Optional[Dict[str, Any]] = None
    changed_by: str
    change_reason: Optional[str] = None
    import_batch_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AuditRepository:
    """Repository for audit logs."""
    
    def __init__(self):
        self._logs: List[AuditLog] = []
    
    def log(self, factory_id: UUID, user_id: str, user_roles: List[str],
            action: str, entity_type: str, entity_id: str,
            old_value: Optional[Dict[str, Any]] = None,
            new_value: Optional[Dict[str, Any]] = None,
            changes: Optional[Dict[str, Any]] = None,
            metadata: Optional[Dict[str, Any]] = None,
            correlation_id: Optional[str] = None,
            causation_id: Optional[str] = None) -> AuditLog:
        """Create a new audit log entry."""
        log = AuditLog(
            factory_id=factory_id,
            user_id=user_id,
            user_roles=user_roles,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_value=old_value,
            new_value=new_value,
            changes=changes,
            metadata=metadata or {},
            correlation_id=correlation_id,
            causation_id=causation_id,
            ip_address=None,
            session_id=None
        )
        self._logs.append(log)
        return log
    
    def get_all(self, factory_id: Optional[UUID] = None,
                entity_type: Optional[str] = None,
                entity_id: Optional[str] = None,
                action: Optional[str] = None,
                user_id: Optional[str] = None,
                limit: int = 100,
                offset: int = 0) -> List[AuditLog]:
        """Get audit logs with filters."""
        logs = self._logs
        
        if factory_id:
            logs = [l for l in logs if l.factory_id == factory_id]
        if entity_type:
            logs = [l for l in logs if l.entity_type == entity_type]
        if entity_id:
            logs = [l for l in logs if l.entity_id == entity_id]
        if action:
            logs = [l for l in logs if l.action == action]
        if user_id:
            logs = [l for l in logs if l.user_id == user_id]
        
        # Sort by timestamp descending
        logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)
        
        return logs[offset:offset + limit]
    
    def get_by_entity(self, entity_type: str, entity_id: str) -> List[AuditLog]:
        """Get all logs for a specific entity."""
        return self.get_all(entity_type=entity_type, entity_id=entity_id)
    
    def get_recent(self, factory_id: UUID, limit: int = 50) -> List[AuditLog]:
        """Get recent logs for a factory."""
        return self.get_all(factory_id=factory_id, limit=limit)


class VersioningService:
    """Service for managing entity versions."""
    
    def __init__(self):
        self._versions: Dict[str, List[EntityVersion]] = {}
    
    def create_version(self, entity_type: str, entity_id: str,
                       snapshot: Dict[str, Any],
                       changed_by: str,
                       change_reason: Optional[str] = None,
                       import_batch_id: Optional[str] = None) -> EntityVersion:
        """Create a new version of an entity."""
        key = f"{entity_type}:{entity_id}"
        versions = self._versions.get(key, [])
        next_version = len(versions) + 1
        
        changes = self._get_changes(versions, snapshot) if versions else None
        
        version = EntityVersion(
            entity_type=entity_type,
            entity_id=entity_id,
            version=next_version,
            snapshot=snapshot,
            changes=changes,
            changed_by=changed_by,
            change_reason=change_reason,
            import_batch_id=import_batch_id
        )
        versions.append(version)
        self._versions[key] = versions
        return version
    
    def get_version(self, entity_type: str, entity_id: str,
                    version: Optional[int] = None) -> Optional[EntityVersion]:
        """Get a specific version of an entity."""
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
    
    def get_history(self, entity_type: str, entity_id: str) -> List[EntityVersion]:
        """Get all versions of an entity."""
        key = f"{entity_type}:{entity_id}"
        return self._versions.get(key, [])
    
    def _get_changes(self, versions: List[EntityVersion],
                     snapshot: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Calculate changes between versions."""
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


# Global instances
audit_repository = AuditRepository()
versioning_service = VersioningService()