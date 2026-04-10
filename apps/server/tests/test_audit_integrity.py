"""Tests for audit chain integrity."""
from __future__ import annotations

import json
from pathlib import Path

from apps.server import audit


def _read_entries(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_log_event_writes_chained_entries(tmp_path, monkeypatch):
    audit_path = tmp_path / "audit.log"
    monkeypatch.setattr(audit, "_AUDIT_PATH", audit_path)
    monkeypatch.setenv("APP_VERSION", "1.2.3")
    monkeypatch.setenv("OLLAMA_MODEL", "fallback-model")

    audit.log_event(
        user="alice",
        action="query",
        matter_id="m-1",
        files=["/tmp/a.txt"],
        model="llama3",
        extra={"q": "hello"},
    )
    audit.log_event(user="alice", action="weekly_report", matter_id="m-1")

    entries = _read_entries(audit_path)
    assert len(entries) == 2

    first, second = entries
    assert first["timestamp"].endswith("Z")
    assert first["user"] == "alice"
    assert first["action"] == "query"
    assert first["model"] == "llama3"
    assert first["files"] == ["/tmp/a.txt"]
    assert first["extra"] == {"q": "hello"}
    assert first["app_version"] == "1.2.3"
    assert first["prev_hash"] is None
    assert isinstance(first["hash"], str) and first["hash"]

    assert second["prev_hash"] == first["hash"]
    assert second["files"] == []
    assert second["extra"] == {}
    assert second["model"] == "fallback-model"


def test_verify_chain_detects_tampering(tmp_path, monkeypatch):
    audit_path = tmp_path / "audit.log"
    monkeypatch.setattr(audit, "_AUDIT_PATH", audit_path)

    audit.log_event(user="alice", action="query", matter_id="m-1")
    audit.log_event(user="alice", action="weekly_report", matter_id="m-1")
    assert audit.verify_chain() == {"status": "ok", "first_bad_line": None}

    entries = _read_entries(audit_path)
    entries[1]["action"] = "tampered"
    audit_path.write_text("\n".join(json.dumps(entry) for entry in entries) + "\n", encoding="utf-8")

    assert audit.verify_chain() == {"status": "failed", "first_bad_line": 2}


def test_verify_chain_detects_deleted_middle_entry(tmp_path, monkeypatch):
    audit_path = tmp_path / "audit.log"
    monkeypatch.setattr(audit, "_AUDIT_PATH", audit_path)

    audit.log_event(user="alice", action="a1", matter_id="m-1")
    audit.log_event(user="alice", action="a2", matter_id="m-1")
    audit.log_event(user="alice", action="a3", matter_id="m-1")

    entries = _read_entries(audit_path)
    tampered_entries = [entries[0], entries[2]]
    audit_path.write_text("\n".join(json.dumps(entry) for entry in tampered_entries) + "\n", encoding="utf-8")

    assert audit.verify_chain() == {"status": "failed", "first_bad_line": 2}
