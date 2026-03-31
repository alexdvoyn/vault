"""JWT authentication and role-based access control helpers."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

_JWT_ALGORITHM = "HS256"
_ROLE_LEVELS = {"readonly": 0, "user": 1, "admin": 2}
_bearer = HTTPBearer(auto_error=True)


def _jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET")
    if secret:
        return secret
    if _is_dev_mode():
        return "dev-insecure-secret"
    raise RuntimeError("JWT_SECRET must be set when DEV_MODE is false.")


def _token_expire_hours() -> int:
    try:
        return int(os.getenv("TOKEN_EXPIRE_HOURS", "24"))
    except ValueError:
        return 24


def _is_dev_mode() -> bool:
    return os.getenv("DEV_MODE", "false").lower() == "true"


def create_token(username: str, role: str) -> str:
    if role not in _ROLE_LEVELS:
        raise ValueError(f"Invalid role: {role}")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(hours=_token_expire_hours()),
    }
    return jwt.encode(payload, _jwt_secret(), algorithm=_JWT_ALGORITHM)


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> dict[str, str]:
    token = credentials.credentials
    try:
        secret = _jwt_secret()
    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server auth configuration error.",
        )
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[_JWT_ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    role = payload.get("role")
    username = payload.get("sub")
    if role not in _ROLE_LEVELS or not isinstance(username, str) or not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    return {"username": username, "role": role}


def require_role(*roles: str):
    required_roles = [role for role in roles if role in _ROLE_LEVELS]
    if not required_roles:
        raise ValueError("At least one valid role is required.")
    min_required = min(_ROLE_LEVELS[role] for role in required_roles)

    async def dependency(payload: dict[str, str] = Depends(verify_token)) -> dict[str, str]:
        user_role = payload["role"]
        if _ROLE_LEVELS[user_role] < min_required:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role.",
            )
        return payload

    return dependency


class DevTokenRequest(BaseModel):
    username: str
    role: Literal["admin", "user", "readonly"]


class DevTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_hours: int


router = APIRouter()


@router.post("/dev-token", response_model=DevTokenResponse)
async def dev_token(req: DevTokenRequest) -> DevTokenResponse:
    if not _is_dev_mode():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")
    return DevTokenResponse(
        access_token=create_token(req.username, req.role),
        expires_in_hours=_token_expire_hours(),
    )
