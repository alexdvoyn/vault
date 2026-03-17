"""Audit log router."""
from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
import json

from apps.server.audit import read_log

router = APIRouter()


@router.get("/", summary="List audit log entries")
async def list_audit() -> list[dict]:
    return read_log()


@router.get("/export", response_class=PlainTextResponse, summary="Download raw audit log")
async def export_audit() -> str:
    entries = read_log()
    return "\n".join(json.dumps(e) for e in entries)
