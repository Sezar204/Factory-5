from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from uuid import uuid4
from typing import List, Optional
import hashlib
import base64
import json
import time

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

# إعدادات بسيطة
SECRET_KEY = "your-secret-key-change-in-production"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def hash_password(password: str) -> str:
    """Simple password hashing (for testing only)."""
    salt = "ai-eos-salt"
    return base64.b64encode(hashlib.sha256((salt + password).encode()).digest()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


# تخزين المستخدمين
_users = {}

# مستخدم افتراضي
default_user = {
    "id": str(uuid4()),
    "username": "admin",
    "email": "admin@ai-eos.com",
    "hashed_password": hash_password("admin123"),
    "roles": ["admin", "approver", "reviewer", "operator"],
    "factory_ids": ["1"],
    "is_active": True,
    "created_at": datetime.utcnow().isoformat()
}
_users["admin"] = default_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def create_token(data: dict, token_type: str = "access") -> str:
    """Create a simple JWT-like token (base64 encoded)."""
    payload = {
        "sub": data.get("sub"),
        "roles": data.get("roles", []),
        "factory_id": data.get("factory_id"),
        "type": token_type,
        "exp": int(time.time()) + (30 * 60 if token_type == "access" else 7 * 24 * 60 * 60),
        "iat": int(time.time())
    }
    return base64.b64encode(json.dumps(payload).encode()).decode()


def decode_token(token: str) -> dict:
    """Decode a simple token."""
    try:
        payload = json.loads(base64.b64decode(token.encode()).decode())
        if payload.get("exp", 0) < int(time.time()):
            return None
        return payload
    except:
        return None


# ==== دوال للمصادقة ====

def get_current_user_dependency(token: str = Depends(oauth2_scheme)):
    """Get current user from token."""
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload


def require_factory_access(factory_id: str, token_data: dict = Depends(get_current_user_dependency)):
    """Check if user has access to this factory."""
    if token_data.get("factory_id") and token_data.get("factory_id") != factory_id:
        raise HTTPException(status_code=403, detail="Access denied to this factory")
    return token_data


def require_role(required_roles: List[str]):
    """Check if user has required role."""
    def role_checker(token_data: dict = Depends(get_current_user_dependency)):
        user_roles = token_data.get("roles", [])
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return token_data
    return role_checker


# ==== مسارات API ====

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = _users.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    
    token_data = {
        "sub": user["username"],
        "roles": user["roles"],
        "factory_id": user["factory_ids"][0] if user["factory_ids"] else None
    }
    
    return {
        "access_token": create_token(token_data, "access"),
        "refresh_token": create_token(token_data, "refresh"),
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


@router.get("/me")
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = _users.get(payload.get("sub"))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "roles": user["roles"],
        "factory_ids": user["factory_ids"],
        "is_active": user["is_active"]
    }


@router.post("/refresh")
async def refresh_token(refresh_token: str):
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    new_access = create_token({
        "sub": payload.get("sub"),
        "roles": payload.get("roles", []),
        "factory_id": payload.get("factory_id")
    }, "access")
    
    return {
        "access_token": new_access,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


@router.post("/logout")
async def logout():
    return {"message": "Logged out successfully"}


@router.post("/register")
async def register(username: str, password: str, email: str):
    if username in _users:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    user = {
        "id": str(uuid4()),
        "username": username,
        "email": email,
        "hashed_password": hash_password(password),
        "roles": ["viewer"],
        "factory_ids": [],
        "is_active": True,
        "created_at": datetime.utcnow().isoformat()
    }
    _users[username] = user
    return {"message": "User registered successfully", "user_id": user["id"]}