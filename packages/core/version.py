"""Shared application version helpers."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _version_file_value() -> str:
    version_path = Path(__file__).resolve().parents[2] / "VERSION"
    try:
        version = version_path.read_text(encoding="utf-8").strip()
    except OSError:
        return "0.1.0"
    return version or "0.1.0"


def get_app_version() -> str:
    """Return application version, preferring APP_VERSION override."""
    return os.getenv("APP_VERSION", _version_file_value())
