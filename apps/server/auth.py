"""JWT authentication and role-based access control helpers."""
from __future__ import annotations

import os
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

_JWT_ALGORITHM = "HS256"
_ROLE_LEVELS = {"readonly": 0, "user": 1, "admin": 2}
_bearer = HTTPBearer(auto_error=True)
_DEV_JWT_SECRET: str | None = None
_DEV_TOKEN_ATTEMPTS: dict[str, deque[float]] = defaultdict(deque)


def _jwt_secret() -> str:
    global _DEV_JWT_SECRET
    secret = os.getenv("JWT_SECRET")
    if secret:
        return secret
    if _is_dev_mode():
        if _DEV_JWT_SECRET is None:
            _DEV_JWT_SECRET = secrets.token_urlsafe(48)
        return _DEV_JWT_SECRET
    raise RuntimeError("JWT_SECRET must be set when DEV_MODE is false.")


def _token_expire_hours() -> int:
    try:
        return int(os.getenv("TOKEN_EXPIRE_HOURS", "24"))
    except ValueError:
        return 24


def _is_dev_mode() -> bool:
    return os.getenv("DEV_MODE", "false").lower() == "true"


def _dev_token_rate_limit() -> tuple[int, int]:
    try:
        limit = int(os.getenv("DEV_TOKEN_RATE_LIMIT", "60"))
    except ValueError:
        limit = 60
    try:
        window_seconds = int(os.getenv("DEV_TOKEN_RATE_WINDOW_SECONDS", "60"))
    except ValueError:
        window_seconds = 60
    return max(limit, 1), max(window_seconds, 1)


def _check_dev_token_rate_limit(client_key: str) -> None:
    limit, window_seconds = _dev_token_rate_limit()
    now = time.monotonic()
    attempts = _DEV_TOKEN_ATTEMPTS[client_key]
    threshold = now - window_seconds
    while attempts and attempts[0] < threshold:
        attempts.popleft()
    if len(attempts) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many dev token requests. Please retry later.",
        )
    attempts.append(now)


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
async def dev_token(req: DevTokenRequest, request: Request) -> DevTokenResponse:
    if not _is_dev_mode():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found.")
    client_host = request.client.host if request.client else "unknown"
    _check_dev_token_rate_limit(client_host)
    return DevTokenResponse(
        access_token=create_token(req.username, req.role),
        expires_in_hours=_token_expire_hours(),
    )
