"""Built-in compliance control frameworks."""
from __future__ import annotations

import json
from pathlib import Path

from packages.core.controls import Control, ControlFramework, FrameworkSummary

_FRAMEWORK_DIR = Path(__file__).resolve().parent


def _framework_file_map() -> dict[str, Path]:
    mapping: dict[str, Path] = {}
    for path in _FRAMEWORK_DIR.glob("*.json"):
        with path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        framework_id = payload.get("framework_id")
        if isinstance(framework_id, str) and framework_id:
            mapping[framework_id] = path
    return mapping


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
    mapping = _framework_file_map()
    framework_path = mapping.get(framework_id)
    if framework_path is None:
        raise ValueError(f"Unknown framework_id: {framework_id}")
    with framework_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    return _from_payload(payload)


def list_frameworks() -> list[FrameworkSummary]:
    frameworks: list[FrameworkSummary] = []
    for framework_id in sorted(_framework_file_map()):
        framework = load_framework(framework_id)
        frameworks.append(
            FrameworkSummary(
                framework_id=framework.framework_id,
                name=framework.name,
                version=framework.version,
                control_count=len(framework.controls),
            )
        )
    return frameworks
