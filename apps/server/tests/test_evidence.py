"""Tests for evidence generation, pack assembly, and export."""
from __future__ import annotations

import json

from fastapi.testclient import TestClient

from apps.server import audit as server_audit
from apps.server.main import app
from apps.server.routers import evidence as evidence_router
from packages.core.chunker import Chunk
from packages.core.retriever import Citation, RetrievalResult


class _FakeStore:
    def list_files_by_matter(self, matter_id: str) -> list[str]:
        return [f"/tmp/{matter_id}.pdf"]


class _FakeRetriever:
    def __init__(self) -> None:
        self.store = _FakeStore()

    def retrieve(self, query: str, matter_id: str) -> RetrievalResult:  # noqa: ARG002
        chunk = Chunk(
            text="Policy confirms KYC checks and periodic monitoring are performed.",
            file_path=f"/tmp/{matter_id}.pdf",
            chunk_index=0,
            char_start=0,
            char_end=72,
            page=3,
            metadata={"matter_id": matter_id},
        )
        citation = Citation(
            file_path=chunk.file_path,
            chunk_index=chunk.chunk_index,
            page=chunk.page,
            excerpt=chunk.text,
            score=0.12,
        )
        return RetrievalResult(
            chunks=[chunk],
            citations=[citation],
            context_text=f"[1] Source: {chunk.file_path} (page {chunk.page})\n{chunk.text}",
        )


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _token(client: TestClient, role: str = "user") -> str:
    resp = client.post("/api/auth/dev-token", json={"username": "alice", "role": role})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def _set_common_mocks(monkeypatch, tmp_path):
    monkeypatch.setenv("DEV_MODE", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret-012345678901234567890123")
    monkeypatch.setattr(server_audit, "_AUDIT_PATH", tmp_path / "audit.log")
    evidence_router._PACKS.clear()
    monkeypatch.setattr(evidence_router, "get_retriever", lambda: _FakeRetriever())


def test_evidence_generate_endpoint_with_mocked_ollama(monkeypatch, tmp_path):
    _set_common_mocks(monkeypatch, tmp_path)

    def _mock_ollama_compliant_response(prompt: str) -> str:  # noqa: ARG001
        return json.dumps(
            {
                "finding": "Control appears largely implemented based on documented KYC processes.",
                "status": "compliant",
                "evidence_excerpts": [
                    {
                        "source_file": "/tmp/matter-1.pdf",
                        "page": 3,
                        "excerpt": "KYC checks and periodic monitoring are performed.",
                        "relevance_note": "Directly supports AML control execution.",
                    }
                ],
                "gaps": [],
                "recommendations": ["Keep quarterly evidence snapshots."],
            }
        )

    monkeypatch.setattr(evidence_router, "_call_ollama", _mock_ollama_compliant_response)

    client = TestClient(app)
    token = _token(client, role="user")
    resp = client.post(
        "/api/evidence/generate",
        headers=_headers(token),
        json={
            "matter_id": "matter-1",
            "control_id": "AML-4.1",
            "question": "Is AML monitoring evidence sufficient?",
            "user": "alice",
            "output_format": "json",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["control_id"] == "AML-4.1"
    assert body["status"] == "compliant"
    assert body["evidence_excerpts"][0]["source_file"] == "/tmp/matter-1.pdf"

    entries = server_audit.read_log()
    assert entries[-1]["action"] == "evidence_generate"
    assert entries[-1]["extra"]["control_id"] == "AML-4.1"


def test_evidence_pack_assembly_and_audit_logging(monkeypatch, tmp_path):
    _set_common_mocks(monkeypatch, tmp_path)

    def _mock_ollama_status_based_response(prompt: str) -> str:
        status = "non_compliant" if "AML-4.1" in prompt else "compliant"
        finding = "Gap identified." if status == "non_compliant" else "Control appears satisfied."
        return json.dumps(
            {
                "finding": finding,
                "status": status,
                "evidence_excerpts": [
                    {
                        "source_file": "/tmp/matter-2.pdf",
                        "page": 2,
                        "excerpt": "Sample evidence line.",
                        "relevance_note": "Supports the assessed control.",
                    }
                ],
                "gaps": ["Missing control attestation"] if status == "non_compliant" else [],
                "recommendations": ["Collect attestation"] if status == "non_compliant" else ["Continue control monitoring"],
            }
        )

    monkeypatch.setattr(evidence_router, "_call_ollama", _mock_ollama_status_based_response)

    client = TestClient(app)
    token = _token(client, role="admin")
    resp = client.post(
        "/api/evidence/pack",
        headers=_headers(token),
        json={
            "matter_id": "matter-2",
            "pack_name": "Weekly CBI Evidence",
            "control_ids": ["AML-4.1", "DORA-ICT-7.2"],
            "user": "alice",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["matter_id"] == "matter-2"
    assert body["overall_status"] == "non_compliant"
    assert len(body["controls"]) == 2
    assert body["metadata"]["total_sources_cited"] == 2
    assert body["metadata"]["audit_hash"]

    entries = server_audit.read_log()
    actions = [entry["action"] for entry in entries]
    assert actions.count("evidence_generate") == 2
    assert actions.count("evidence_pack") == 1
    pack_entry = [entry for entry in entries if entry["action"] == "evidence_pack"][0]
    assert pack_entry["extra"]["pack_id"] == body["pack_id"]


def test_evidence_markdown_export(monkeypatch, tmp_path):
    _set_common_mocks(monkeypatch, tmp_path)

    def _mock_ollama_partial_response(prompt: str) -> str:  # noqa: ARG001
        return json.dumps(
            {
                "finding": "Control is partially met based on current evidence.",
                "status": "partial",
                "evidence_excerpts": [
                    {
                        "source_file": "/tmp/matter-3.pdf",
                        "page": 5,
                        "excerpt": "Monitoring is documented but approvals are missing.",
                        "relevance_note": "Shows partial compliance.",
                    }
                ],
                "gaps": ["Missing signed approval records."],
                "recommendations": ["Introduce sign-off workflow for approvals."],
            }
        )

    monkeypatch.setattr(evidence_router, "_call_ollama", _mock_ollama_partial_response)

    client = TestClient(app)
    token = _token(client, role="user")
    pack_resp = client.post(
        "/api/evidence/pack",
        headers=_headers(token),
        json={
            "matter_id": "matter-3",
            "pack_name": "Board Pack",
            "control_ids": ["DORA-ICT-7.2"],
            "user": "alice",
        },
    )
    assert pack_resp.status_code == 200
    pack_id = pack_resp.json()["pack_id"]

    export_resp = client.post(
        "/api/evidence/export",
        headers=_headers(token),
        json={"matter_id": "matter-3", "pack_id": pack_id, "format": "markdown"},
    )
    assert export_resp.status_code == 200
    assert "attachment; filename=" in export_resp.headers["content-disposition"]
    text = export_resp.text
    assert "# Evidence Pack: Board Pack" in text
    assert "## Table of Contents" in text
    assert "## DORA-ICT-7.2" in text
    assert "## Appendix: Audit Trail Entries" in text
    assert "Integrity Hash:" in text
