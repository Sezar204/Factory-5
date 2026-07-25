from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime
from uuid import uuid4
from typing import List, Optional
from src.core.auth import (
    User, TokenData, TokenResponse,
    verify_password, get_password_hash,
    create_access_token, create_refresh_token,
    decode_token
)
from src.core.config import settings

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

_users = {}

default_user = User(
    username="admin",
    email="admin@ai-eos.com",
    hashed_password=get_password_hash("admin123"),
    roles=["admin", "approver", "reviewer", "operator"],
    factory_ids=["1"],
)
_users["admin"] = default_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user_dependency(token: str = Depends(oauth2_scheme)):
    """Get current user from token. Raises 401 if invalid."""
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload


def require_role(required_roles: List[str]):
    """Check if user has any of the required roles."""
    def role_checker(token_data: dict = Depends(get_current_user_dependency)):
        user_roles = token_data.get("roles", [])
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return token_data
    return role_checker


def require_factory_access(factory_id: str, token_data: dict):
    """Check if user has access to this factory."""
    if token_data.get("factory_id") and token_data.get("factory_id") != factory_id:
        raise HTTPException(status_code=403, detail="Access denied to this factory")
    return token_data


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = _users.get(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    token_data = {
        "sub": user.username,
        "roles": user.roles,
        "factory_id": user.factory_ids[0] if user.factory_ids else None
    }

    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        expires_in=settings.jwt_access_token_expire_minutes * 60
    )


@router.get("/me")
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = _users.get(payload.get("sub"))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "roles": user.roles,
        "factory_ids": user.factory_ids,
        "is_active": user.is_active
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str):
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    new_access = create_access_token({
        "sub": payload.get("sub"),
        "roles": payload.get("roles", []),
        "factory_id": payload.get("factory_id")
    })

    return TokenResponse(
        access_token=new_access,
        refresh_token=refresh_token,
        expires_in=settings.jwt_access_token_expire_minutes * 60
    )


@router.post("/logout")
async def logout():
    return {"message": "Logged out successfully"}