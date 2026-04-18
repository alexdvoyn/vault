"""Tests for JWT auth and RBAC enforcement."""
from __future__ import annotations

from fastapi.testclient import TestClient

from apps.server import auth
from apps.server.main import app


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_protected_endpoint_requires_token():
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 401


def test_dev_token_disabled_without_dev_mode(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "false")
    client = TestClient(app)
    resp = client.post("/api/auth/dev-token", json={"username": "alice", "role": "admin"})
    assert resp.status_code == 404


def test_dev_token_and_admin_access(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    token_resp = client.post("/api/auth/dev-token", json={"username": "alice", "role": "admin"})
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]

    health_resp = client.get("/api/health", headers=_headers(token))
    assert health_resp.status_code == 200

    # Admin-only audit endpoints accept admin token.
    audit_resp = client.get("/api/audit/", headers=_headers(token))
    assert audit_resp.status_code == 200
    verify_resp = client.get("/api/audit/verify", headers=_headers(token))
    assert verify_resp.status_code == 200


def test_readonly_cannot_access_admin_endpoint(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    token_resp = client.post("/api/auth/dev-token", json={"username": "reader", "role": "readonly"})
    token = token_resp.json()["access_token"]

    audit_resp = client.get("/api/audit/", headers=_headers(token))
    assert audit_resp.status_code == 403
    verify_resp = client.get("/api/audit/verify", headers=_headers(token))
    assert verify_resp.status_code == 403


def test_dev_token_rate_limited(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    monkeypatch.setenv("DEV_TOKEN_RATE_LIMIT", "1")
    monkeypatch.setenv("DEV_TOKEN_RATE_WINDOW_SECONDS", "60")
    auth._DEV_TOKEN_ATTEMPTS.clear()
    client = TestClient(app)

    first = client.post("/api/auth/dev-token", json={"username": "alice", "role": "admin"})
    second = client.post("/api/auth/dev-token", json={"username": "alice", "role": "admin"})
    assert first.status_code == 200
    assert second.status_code == 429
