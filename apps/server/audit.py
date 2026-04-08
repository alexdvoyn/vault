"""Audit log helpers (append-only JSON lines)."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

_AUDIT_PATH = Path(os.getenv("AUDIT_LOG_PATH", "./data/audit.log"))


def log_event(
    user: str,
    action: str,
    matter_id: str | None = None,
    files: list[str] | None = None,
    model: str | None = None,
    extra: dict | None = None,
) -> None:
    _AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user": user,
        "action": action,
        "matter_id": matter_id,
        "files": files or [],
        "model": model or os.getenv("OLLAMA_MODEL", "llama3"),
        **(extra or {}),
    }
    with _AUDIT_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def read_log() -> list[dict]:
    if not _AUDIT_PATH.exists():
        return []
    entries: list[dict] = []
    with _AUDIT_PATH.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return entries
