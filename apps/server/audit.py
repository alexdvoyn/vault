"""Audit log helpers (append-only JSON lines)."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from packages.core.version import get_app_version

try:
    import fcntl  # Unix
except ImportError:
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt  # Windows
except ImportError:
    msvcrt = None  # type: ignore[assignment]


def _lock_file(fh, exclusive: bool = True) -> None:
    """Acquire an advisory file lock (cross-platform)."""
    if fcntl is not None:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
    elif msvcrt is not None:
        # msvcrt.locking requires the file position at byte 0 for whole-file lock
        msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
    # If neither is available, proceed without locking (single-process fallback).


def _unlock_file(fh) -> None:
    """Release an advisory file lock (cross-platform)."""
    if fcntl is not None:
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    elif msvcrt is not None:
        try:
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass

_AUDIT_PATH = Path(os.getenv("AUDIT_LOG_PATH", "./data/audit.log"))
_DEFAULT_MODEL = "llama3"
_HASH_ALGORITHM = "sha256"
_REQUIRED_CHAIN_FIELDS = {"timestamp", "user", "action", "files", "extra", "app_version", "prev_hash", "hash"}


def _app_version() -> str:
    return get_app_version()


def _utc_rfc3339() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _entry_payload(
    user: str,
    action: str,
    matter_id: str | None = None,
    files: list[str] | None = None,
    model: str | None = None,
    extra: dict | None = None,
) -> dict:
    resolved_model = model or os.getenv("OLLAMA_MODEL", _DEFAULT_MODEL)
    return {
        "timestamp": _utc_rfc3339(),
        "user": user,
        "action": action,
        "matter_id": matter_id,
        "files": files or [],
        "model": resolved_model,
        "extra": extra or {},
        "app_version": _app_version(),
    }


def _canonical_json(data: dict) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _hash_entry(entry_data: dict) -> str:
    return hashlib.new(_HASH_ALGORITHM, _canonical_json(entry_data).encode("utf-8")).hexdigest()


def _last_hash_from_lines(lines: list[str]) -> str | None:
    last_hash: str | None = None
    for line_num, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue
        entry = json.loads(line)
        if not isinstance(entry, dict) or "hash" not in entry:
            raise ValueError(f"Audit log contains malformed entry at line {line_num}.")
        last_hash = entry["hash"]
    return last_hash


def _hashable_entry(entry: dict) -> dict:
    return {
        "timestamp": entry["timestamp"],
        "user": entry["user"],
        "action": entry["action"],
        "matter_id": entry.get("matter_id"),
        "files": entry["files"],
        "model": entry.get("model"),
        "extra": entry["extra"],
        "app_version": entry["app_version"],
        "prev_hash": entry["prev_hash"],
    }


def log_event(
    user: str,
    action: str,
    matter_id: str | None = None,
    files: list[str] | None = None,
    model: str | None = None,
    extra: dict | None = None,
) -> None:
    _AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _AUDIT_PATH.open("a+", encoding="utf-8") as fh:
        # Single-host advisory lock to serialize read+append writes.
        # This relies on cooperating processes and does not protect against
        # non-cooperating writers or multi-host concurrent writes.
        _lock_file(fh, exclusive=True)
        try:
            fh.seek(0)
            lines = fh.readlines()
            prev_hash = _last_hash_from_lines(lines)
            entry = _entry_payload(
                user=user,
                action=action,
                matter_id=matter_id,
                files=files,
                model=model,
                extra=extra,
            )
            entry["prev_hash"] = prev_hash
            entry["hash"] = _hash_entry(_hashable_entry(entry))
            fh.seek(0, os.SEEK_END)
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        finally:
            _unlock_file(fh)


def verify_chain() -> dict:
    if not _AUDIT_PATH.exists():
        return {"status": "ok", "first_bad_line": None}

    prev_hash: str | None = None
    with _AUDIT_PATH.open("r", encoding="utf-8") as fh:
        _lock_file(fh, exclusive=False)
        try:
            for line_num, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    return {"status": "failed", "first_bad_line": line_num}

                if not isinstance(entry, dict):
                    return {"status": "failed", "first_bad_line": line_num}

                if not _REQUIRED_CHAIN_FIELDS.issubset(entry.keys()):
                    return {"status": "failed", "first_bad_line": line_num}
                if (
                    not isinstance(entry["timestamp"], str)
                    or not isinstance(entry["user"], str)
                    or not isinstance(entry["action"], str)
                    or not isinstance(entry["app_version"], str)
                    or not isinstance(entry["files"], list)
                    or not isinstance(entry["extra"], dict)
                    or (entry["prev_hash"] is not None and not isinstance(entry["prev_hash"], str))
                    or not isinstance(entry["hash"], str)
                ):
                    return {"status": "failed", "first_bad_line": line_num}

                if entry.get("prev_hash") != prev_hash:
                    return {"status": "failed", "first_bad_line": line_num}

                stored_hash = entry.get("hash")
                if stored_hash != _hash_entry(_hashable_entry(entry)):
                    return {"status": "failed", "first_bad_line": line_num}

                prev_hash = stored_hash
        finally:
            _unlock_file(fh)

    return {"status": "ok", "first_bad_line": None}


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
