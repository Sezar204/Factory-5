from fastapi import Request
from fastapi.responses import JSONResponse
import json
import logging
from src.domain.models.audit import audit_repository
from src.api.auth import decode_token
from uuid import UUID

logger = logging.getLogger(__name__)

# Factory resolver (dependency-injected at app startup by the API layer).
# Signature: (factory_id: str) -> UUID | None. Keeps the middleware in core
# free of api/application imports while still supporting legacy factory
# aliases such as "1".
_factory_resolver = None


def set_factory_resolver(resolver):
    """Wire the factory-alias resolver used for audit attribution."""
    global _factory_resolver
    _factory_resolver = resolver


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

    # NOTE: request.path_params is not populated yet at middleware time
    # (routing happens downstream), so parse the path directly:
    # /api/v1/factories/{factory_id}/{entity_type}/{entity_id}/...
    path_parts = request.url.path.split("/")
    factory_id_param = None
    if len(path_parts) > 4 and path_parts[1] == "api" and path_parts[3] == "factories":
        factory_id_param = path_parts[4]

    if factory_id_param:
        try:
            factory_id = UUID(factory_id_param)
        except (ValueError, AttributeError):
            # Not a plain UUID: resolve legacy aliases (e.g. "1") via the
            # injected resolver instead of silently skipping the audit.
            if _factory_resolver is not None:
                factory_id = _factory_resolver(factory_id_param)
            if not factory_id:
                return await call_next(request)

    if not factory_id:
        return await call_next(request)

    entity_type = "unknown"
    if len(path_parts) > 5:
        entity_type = path_parts[5]

    entity_id = path_parts[6] if len(path_parts) > 6 else ""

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
        logger.info(f"✅ Audit logged: {request.method} {entity_type} {entity_id}")
    except Exception as e:
        logger.error(f"❌ Audit failed: {e}")

    return response
