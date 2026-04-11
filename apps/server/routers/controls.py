"""Read-only compliance control framework endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from packages.core.frameworks import list_frameworks, load_framework

router = APIRouter()


@router.get("/frameworks")
async def get_frameworks() -> list[dict]:
    return [summary.__dict__ for summary in list_frameworks()]


@router.get("/frameworks/{framework_id}")
async def get_framework(framework_id: str) -> dict:
    try:
        framework = load_framework(framework_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Framework not found.") from exc
    return {
        "framework_id": framework.framework_id,
        "name": framework.name,
        "version": framework.version,
        "source_url": framework.source_url,
        "controls": [control.__dict__ for control in framework.controls],
    }


@router.get("/frameworks/{framework_id}/{control_id}")
async def get_control(framework_id: str, control_id: str) -> dict:
    try:
        framework = load_framework(framework_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Framework not found.") from exc

    for control in framework.controls:
        if control.control_id == control_id:
            return control.__dict__
    raise HTTPException(status_code=404, detail="Control not found.")
