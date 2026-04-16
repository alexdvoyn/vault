"""Tests for the Continuous Compliance Posture Engine API."""
from __future__ import annotations

import json
from dataclasses import asdict

from fastapi.testclient import TestClient

from apps.server import audit as server_audit
from apps.server.main import app
from apps.server.routers import posture as posture_router
from packages.core.chunker import Chunk
from packages.core.posture import PostureSnapshot, PostureScore, PostureStore
from packages.core.retriever import Citation, RetrievalResult


# ---------------------------------------------------------------------------
# Fakes
# ---------------------------------------------------------------------------


class _FakeStore:
    def list_files_by_matter(self, matter_id: str) -> list[str]:
        return [f"/tmp/{matter_id}.pdf"]


class _FakeRetriever:
    def __init__(self) -> None:
        self.store = _FakeStore()

    def retrieve(self, query: str, matter_id: str) -> RetrievalResult:
        chunk = Chunk(
            text="ICT risk management framework is documented and approved by board.",
            file_path=f"/tmp/{matter_id}.pdf",
            chunk_index=0,
            char_start=0,
            char_end=70,
            page=1,
            metadata={"matter_id": matter_id},
        )
        citation = Citation(
            file_path=chunk.file_path,
            chunk_index=chunk.chunk_index,
            page=chunk.page,
            excerpt=chunk.text,
            score=0.15,
        )
        return RetrievalResult(
            chunks=[chunk],
            citations=[citation],
            context_text=f"[1] Source: {chunk.file_path} (page {chunk.page})\n{chunk.text}",
        )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _token(client: TestClient, role: str = "admin") -> str:
    resp = client.post("/api/auth/dev-token", json={"username": "alice", "role": role})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def _set_common_mocks(monkeypatch, tmp_path):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    monkeypatch.setattr(server_audit, "_AUDIT_PATH", tmp_path / "audit.log")
    posture_dir = tmp_path / "posture"
    posture_dir.mkdir()
    monkeypatch.setattr(posture_router, "_POSTURE_DIR", str(posture_dir))
    monkeypatch.setattr(posture_router, "get_retriever", lambda: _FakeRetriever())
    return posture_dir


def _mock_ollama_compliant(_prompt: str) -> str:
    return json.dumps({
        "finding": "Control is fully implemented with documented evidence.",
        "status": "compliant",
        "confidence": 0.85,
        "gaps": [],
        "recommendations": ["Continue periodic review."],
    })


def _mock_ollama_mixed(prompt: str) -> str:
    """Return compliant for some controls, partial/gap for others."""
    if "DORA-ICT-5.1" in prompt or "ICT Risk Management Framework" in prompt:
        return json.dumps({
            "finding": "Framework is documented and board-approved.",
            "status": "compliant",
            "confidence": 0.9,
            "gaps": [],
            "recommendations": ["Continue annual review."],
        })
    elif "DORA-ICT-5.2" in prompt or "ICT Risk Management Governance" in prompt:
        return json.dumps({
            "finding": "Governance artefacts are partially available.",
            "status": "partial",
            "confidence": 0.6,
            "gaps": ["Missing board minutes for Q3."],
            "recommendations": ["Collect Q3 board minutes."],
        })
    else:
        return json.dumps({
            "finding": "Insufficient evidence for this control.",
            "status": "insufficient_evidence",
            "confidence": 0.2,
            "gaps": ["No evidence found."],
            "recommendations": ["Collect evidence and re-assess."],
        })


def _mock_ollama_degraded(prompt: str) -> str:
    """Return worse results than mixed (for drift testing)."""
    if "DORA-ICT-5.1" in prompt or "ICT Risk Management Framework" in prompt:
        return json.dumps({
            "finding": "Framework documentation appears outdated.",
            "status": "partial",
            "confidence": 0.5,
            "gaps": ["Policy not reviewed in 12 months."],
            "recommendations": ["Update and re-approve the framework."],
        })
    else:
        return json.dumps({
            "finding": "No evidence available.",
            "status": "insufficient_evidence",
            "confidence": 0.1,
            "gaps": ["No evidence found."],
            "recommendations": ["Collect evidence."],
        })


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_posture_assess_endpoint(monkeypatch, tmp_path):
    """POST /api/posture/assess returns a full PostureSnapshot."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_compliant)

    client = TestClient(app)
    token = _token(client, role="admin")
    resp = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["framework_id"] == "dora-2025"
    assert body["matter_id"] == "matter-1"
    assert body["overall_score"] > 0
    assert body["overall_status"] == "compliant"
    assert body["total_controls"] == 14  # DORA has 14 controls
    assert body["compliant_count"] == 14
    assert len(body["control_scores"]) == 14
    assert body["snapshot_id"]

    # Verify audit log
    entries = server_audit.read_log()
    posture_entries = [e for e in entries if e["action"] == "posture_assess"]
    assert len(posture_entries) == 1
    assert posture_entries[0]["extra"]["framework_id"] == "dora-2025"
    assert posture_entries[0]["extra"]["overall_status"] == "compliant"


def test_posture_assess_mixed_results(monkeypatch, tmp_path):
    """Assessment with mixed statuses returns correct aggregates."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_mixed)

    client = TestClient(app)
    token = _token(client, role="user")
    resp = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["overall_status"] in ("gap", "partial")
    assert body["compliant_count"] >= 1
    assert body["gap_count"] >= 1 or body["partial_count"] >= 1

    # Check individual control scores
    scores_by_id = {s["control_id"]: s for s in body["control_scores"]}
    assert scores_by_id["DORA-ICT-5.1"]["status"] == "compliant"
    assert scores_by_id["DORA-ICT-5.1"]["score"] == 1.0


def test_posture_snapshot_retrieval(monkeypatch, tmp_path):
    """GET /api/posture/snapshot/{id} returns the correct snapshot."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_compliant)

    client = TestClient(app)
    token = _token(client, role="admin")

    # Create a snapshot
    resp = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    snapshot_id = resp.json()["snapshot_id"]

    # Retrieve it
    resp2 = client.get(
        f"/api/posture/snapshot/{snapshot_id}",
        headers=_headers(token),
    )
    assert resp2.status_code == 200
    assert resp2.json()["snapshot_id"] == snapshot_id
    assert resp2.json()["total_controls"] == 14


def test_posture_snapshot_not_found(monkeypatch, tmp_path):
    """GET /api/posture/snapshot/{bad_id} returns 404."""
    _set_common_mocks(monkeypatch, tmp_path)

    client = TestClient(app)
    token = _token(client, role="admin")
    resp = client.get(
        "/api/posture/snapshot/nonexistent-id",
        headers=_headers(token),
    )
    assert resp.status_code == 404


def test_posture_history(monkeypatch, tmp_path):
    """GET /api/posture/history returns snapshots newest-first."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_compliant)

    client = TestClient(app)
    token = _token(client, role="admin")

    # Create two snapshots
    client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )

    resp = client.get(
        "/api/posture/history",
        headers=_headers(token),
        params={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    assert resp.status_code == 200
    history = resp.json()
    assert len(history) == 2
    # Newest first
    assert history[0]["captured_at"] >= history[1]["captured_at"]
    assert "drift_alert_count" in history[0]


def test_posture_drift_detection(monkeypatch, tmp_path):
    """POST /api/posture/drift detects score decrease between snapshots."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine

    client = TestClient(app)
    token = _token(client, role="admin")

    # First assessment: mixed (some compliant, some not)
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_mixed)
    resp1 = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    snap1_id = resp1.json()["snapshot_id"]

    # Second assessment: degraded (worse results)
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_degraded)
    resp2 = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    snap2_id = resp2.json()["snapshot_id"]

    # Check drift was detected in the second snapshot
    body2 = resp2.json()
    assert body2["overall_score"] < resp1.json()["overall_score"]

    # Drift endpoint
    drift_resp = client.post(
        "/api/posture/drift",
        headers=_headers(token),
        json={
            "matter_id": "matter-1",
            "framework_id": "dora-2025",
        },
    )
    assert drift_resp.status_code == 200
    drift_body = drift_resp.json()
    assert drift_body["snapshot_a_id"] == snap1_id
    assert drift_body["snapshot_b_id"] == snap2_id
    # Should have at least one drift alert (DORA-ICT-5.1 went from compliant to partial)
    assert len(drift_body["drift_alerts"]) >= 1
    alert_controls = {a["control_id"] for a in drift_body["drift_alerts"]}
    assert "DORA-ICT-5.1" in alert_controls


def test_posture_dashboard(monkeypatch, tmp_path):
    """GET /api/posture/dashboard returns framework-level posture data."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_compliant)

    client = TestClient(app)
    token = _token(client, role="admin")

    # Create a snapshot
    client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )

    resp = client.get(
        "/api/posture/dashboard",
        headers=_headers(token),
        params={"matter_id": "matter-1"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["matter_id"] == "matter-1"
    assert len(body["frameworks"]) >= 1

    dora = next(f for f in body["frameworks"] if f["framework_id"] == "dora-2025")
    assert dora["latest_score"] is not None
    assert dora["latest_status"] == "compliant"
    assert dora["total_controls"] == 14
    assert len(dora["trend"]) >= 1


def test_posture_freshness_rules(monkeypatch, tmp_path):
    """POST/GET freshness-rules CRUD works correctly."""
    _set_common_mocks(monkeypatch, tmp_path)

    client = TestClient(app)
    token = _token(client, role="admin")

    # Add a custom rule
    resp = client.post(
        "/api/posture/freshness-rules",
        headers=_headers(token),
        json={
            "evidence_type": "vulnerability_scan",
            "max_age_days": 30,
            "framework_id": "dora-2025",
            "control_ids": ["DORA-ICT-7.2"],
        },
    )
    assert resp.status_code == 200
    rules = resp.json()
    # Should include defaults + new rule
    assert any(r["evidence_type"] == "vulnerability_scan" for r in rules)
    assert any(r["evidence_type"] == "penetration_test" for r in rules)

    # List rules
    resp2 = client.get(
        "/api/posture/freshness-rules",
        headers=_headers(token),
    )
    assert resp2.status_code == 200
    rules2 = resp2.json()
    assert len(rules2) == len(rules)


def test_posture_report_export(monkeypatch, tmp_path):
    """POST /api/posture/report exports a Markdown posture report."""
    _set_common_mocks(monkeypatch, tmp_path)

    from packages.core import posture_engine
    monkeypatch.setattr(posture_engine, "_call_ollama", _mock_ollama_mixed)

    client = TestClient(app)
    token = _token(client, role="admin")

    # Create snapshot
    resp = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    snapshot_id = resp.json()["snapshot_id"]

    # Export report
    resp2 = client.post(
        "/api/posture/report",
        headers=_headers(token),
        json={"matter_id": "matter-1", "snapshot_id": snapshot_id},
    )
    assert resp2.status_code == 200
    assert "text/markdown" in resp2.headers["content-type"]
    text = resp2.text
    assert "# Compliance Posture Report" in text
    assert "## Summary" in text
    assert "## Control Details" in text
    assert "DORA-ICT-5.1" in text


def test_posture_auth_requires_token(monkeypatch, tmp_path):
    """Posture endpoints require valid authentication."""
    _set_common_mocks(monkeypatch, tmp_path)

    client = TestClient(app)
    resp = client.post(
        "/api/posture/assess",
        json={"matter_id": "matter-1", "framework_id": "dora-2025"},
    )
    assert resp.status_code == 401


def test_posture_assess_invalid_framework(monkeypatch, tmp_path):
    """POST /api/posture/assess with unknown framework returns 404."""
    _set_common_mocks(monkeypatch, tmp_path)

    client = TestClient(app)
    token = _token(client, role="admin")
    resp = client.post(
        "/api/posture/assess",
        headers=_headers(token),
        json={"matter_id": "matter-1", "framework_id": "nonexistent"},
    )
    assert resp.status_code == 404


def test_posture_drift_needs_two_snapshots(monkeypatch, tmp_path):
    """POST /api/posture/drift requires at least two snapshots."""
    _set_common_mocks(monkeypatch, tmp_path)

    client = TestClient(app)
    token = _token(client, role="admin")
    resp = client.post(
        "/api/posture/drift",
        headers=_headers(token),
        json={
            "matter_id": "matter-1",
            "framework_id": "dora-2025",
        },
    )
    assert resp.status_code == 400
