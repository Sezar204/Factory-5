from fastapi import Request
from fastapi.responses import JSONResponse
import json
import logging
from src.domain.models.audit import audit_repository
from src.api.auth import decode_token
from uuid import UUID

logger = logging.getLogger(__name__)


async def audit_middleware(request: Request, call_next):
    """Audit middleware for logging all write operations."""
    
    if request.url.path.startswith("/api/v1/auth"):
        return await call_next(request)
    
    if request.method not in ["POST", "PUT", "PATCH", "DELETE"]:
        return await call_next(request)
    
    user_id = "system"
    user_roles = []
    factory_id = None
    
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        payload = decode_token(token)
        if payload:
            user_id = payload.get("sub", "system")
            user_roles = payload.get("roles", [])
    
    # Get factory_id from path params - handle as string, not UUID
    factory_id_param = request.path_params.get("factory_id")
    if factory_id_param:
        try:
            factory_id = UUID(factory_id_param)
        except:
            # If not a valid UUID, skip audit for this request
            return await call_next(request)
    
    # If no valid factory_id, skip audit
    if not factory_id:
        return await call_next(request)
    
    entity_type = "unknown"
    path_parts = request.url.path.split("/")
    if len(path_parts) > 3:
        entity_type = path_parts[4] if len(path_parts) > 4 else path_parts[3]
    
    entity_id = request.path_params.get("id", "")
    
    new_value = None
    try:
        body = await request.body()
        if body:
            new_value = json.loads(body)
    except:
        pass
    
    correlation_id = request.headers.get("X-Correlation-ID")
    
    response = await call_next(request)
    
    try:
        audit_repository.log(
            factory_id=factory_id,
            user_id=user_id,
            user_roles=user_roles,
            action=request.method,
            entity_type=entity_type,
            entity_id=entity_id,
            new_value=new_value,
            metadata={
                "path": request.url.path,
                "method": request.method,
                "status_code": response.status_code,
                "query_params": dict(request.query_params)
            },
            correlation_id=correlation_id
        )
    except Exception as e:
        logger.error(f"Audit failed: {e}")
    
    return response