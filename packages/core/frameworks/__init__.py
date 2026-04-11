"""Built-in compliance control frameworks."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from packages.core.controls import Control, ControlFramework, FrameworkSummary

_FRAMEWORK_DIR = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def _framework_payloads() -> dict[str, dict]:
    payloads: dict[str, dict] = {}
    for path in _FRAMEWORK_DIR.glob("*.json"):
        with path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        framework_id = payload.get("framework_id")
        if isinstance(framework_id, str) and framework_id:
            payloads[framework_id] = payload
    return payloads


def _from_payload(payload: dict) -> ControlFramework:
    controls = [Control(**control_payload) for control_payload in payload["controls"]]
    return ControlFramework(
        framework_id=payload["framework_id"],
        name=payload["name"],
        version=payload["version"],
        source_url=payload["source_url"],
        controls=controls,
    )


def load_framework(framework_id: str) -> ControlFramework:
    payload = _framework_payloads().get(framework_id)
    if payload is None:
        raise ValueError(f"Unknown framework_id: {framework_id}")
    return _from_payload(payload)


def list_frameworks() -> list[FrameworkSummary]:
    payloads = _framework_payloads()
    frameworks: list[FrameworkSummary] = []
    for framework_id in sorted(payloads):
        payload = payloads[framework_id]
        frameworks.append(
            FrameworkSummary(
                framework_id=payload["framework_id"],
                name=payload["name"],
                version=payload["version"],
                control_count=len(payload["controls"]),
            )
        )
    return frameworks
