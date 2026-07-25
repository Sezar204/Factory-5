"""System endpoints: health, readiness, metrics, hello, protected sample."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer

from src.core.auth import decode_token
from src.core.config import settings
from src.core.logging import get_logger
from src.core.telemetry import get_tracer

logger = get_logger(__name__)

router = APIRouter(tags=["system"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    logger.info("Health check requested", extra={"correlation_id": "system"})
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check():
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "ready",
            "service": settings.app_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@router.get("/metrics", status_code=status.HTTP_200_OK)
async def metrics():
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "service": settings.app_name,
            "requests": 0,
            "errors": 0,
        },
    )


@router.get("/api/v1/hello", status_code=status.HTTP_200_OK)
async def hello_world():
    logger.info("Hello endpoint called")
    with get_tracer().start_as_current_span("hello_world") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.route", "/api/v1/hello")
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Hello from AI-EOS Template Service!",
                "version": settings.app_version,
                "environment": settings.app_env,
            },
        )


@router.get("/api/v1/protected", status_code=status.HTTP_200_OK)
async def protected_endpoint(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "You have access to this protected endpoint!",
            "user": payload.get("sub"),
            "roles": payload.get("roles", []),
        },
    )
