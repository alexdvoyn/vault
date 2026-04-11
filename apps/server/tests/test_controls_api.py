"""Tests for controls framework API endpoints."""
from __future__ import annotations

from fastapi.testclient import TestClient

from apps.server.main import app


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _token(client: TestClient, role: str = "readonly") -> str:
    token_resp = client.post("/api/auth/dev-token", json={"username": "alice", "role": role})
    assert token_resp.status_code == 200
    return token_resp.json()["access_token"]


def test_get_frameworks_returns_both(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    resp = client.get("/api/controls/frameworks", headers=_headers(_token(client)))
    assert resp.status_code == 200
    body = resp.json()
    ids = {item["framework_id"] for item in body}
    assert ids == {"dora-2025", "aml-cdd-2024"}


def test_get_dora_framework_has_14_controls(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    resp = client.get("/api/controls/frameworks/dora-2025", headers=_headers(_token(client)))
    assert resp.status_code == 200
    body = resp.json()
    assert body["framework_id"] == "dora-2025"
    assert len(body["controls"]) == 14


def test_get_aml_framework_has_10_controls(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    resp = client.get("/api/controls/frameworks/aml-cdd-2024", headers=_headers(_token(client)))
    assert resp.status_code == 200
    body = resp.json()
    assert body["framework_id"] == "aml-cdd-2024"
    assert len(body["controls"]) == 10


def test_get_nonexistent_framework_returns_404(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    resp = client.get("/api/controls/frameworks/nonexistent", headers=_headers(_token(client)))
    assert resp.status_code == 404


def test_get_single_control(monkeypatch):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    client = TestClient(app)

    resp = client.get(
        "/api/controls/frameworks/dora-2025/DORA-ICT-5.1",
        headers=_headers(_token(client)),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["control_id"] == "DORA-ICT-5.1"
    assert body["title"] == "ICT Risk Management Framework"


def test_controls_auth_rejects_unauthenticated():
    client = TestClient(app)

    resp = client.get("/api/controls/frameworks")
    assert resp.status_code == 401
