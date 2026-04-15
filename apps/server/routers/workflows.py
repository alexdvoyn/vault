"""Workflow router: summarise a file or generate a weekly report."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from packages.core.parsers import parse_document
from apps.server.deps import get_retriever
from apps.server.audit import log_event
from apps.server.matter import ensure_matter_has_indexed_docs
from apps.server.auth import require_role

router = APIRouter()

_OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
_TIMEOUT = 180.0


def _call_ollama(prompt: str) -> str:
    resp = httpx.post(
        f"{_OLLAMA_BASE}/api/generate",
        json={"model": _MODEL, "prompt": prompt, "stream": False},
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get("response", "").strip()


def _read_file_text(file_path: str) -> str:
    pages = parse_document(file_path)
    return "\n\n".join(text for _, text in pages)


# ── Summarise file ────────────────────────────────────────────────────────────

class SummariseRequest(BaseModel):
    matter_id: str
    file_path: str
    user: str = "admin"


class SummariseResponse(BaseModel):
    summary: str
    key_risks: List[str]
    action_items: List[str]
    model: str


_SUMMARISE_PROMPT = """\
You are a structured document analyst. Analyse the following document and produce:

1. A concise executive summary (3–5 sentences).
2. A list of KEY RISKS or concerns (bullet points).
3. A list of ACTION ITEMS or next steps (bullet points).

Respond in this exact format:

## Summary
<summary here>

## Key Risks
- <risk 1>
- <risk 2>

## Action Items
- <item 1>
- <item 2>

Document:
{text}
"""


def _parse_structured(raw: str) -> dict:
    """Parse the structured LLM output into sections."""
    import re
    sections = re.split(r"^##\s+", raw, flags=re.MULTILINE)
    result = {"summary": "", "key_risks": [], "action_items": []}
    for section in sections:
        if not section.strip():
            continue
        lines = section.strip().splitlines()
        heading = lines[0].strip().lower()
        body = "\n".join(lines[1:]).strip()
        bullets = [
            line.lstrip("- ").strip() for line in body.splitlines() if line.strip()
        ]
        if heading in ("summary", "bullet summary"):
            result["summary"] = body
        elif "risk" in heading or heading == "top changes":
            result["key_risks"] = bullets
        elif "action" in heading or heading in ("outstanding items", "outstanding"):
            result["action_items"] = bullets
    return result


@router.post("/summarise", response_model=SummariseResponse)
async def summarise_file(req: SummariseRequest, token_payload: dict = Depends(require_role("user", "admin"))):
    user = token_payload.get("username", "unknown")
    if not Path(req.file_path).exists():
        raise HTTPException(status_code=404, detail=f"File not found: {req.file_path}")
    try:
        text = _read_file_text(req.file_path)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Parse error: {exc}")

    prompt = _SUMMARISE_PROMPT.format(text=text[:8000])  # Trim to fit context
    try:
        raw = _call_ollama(prompt)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    parsed = _parse_structured(raw)
    log_event(
        user=user,
        action="summarise",
        matter_id=req.matter_id,
        files=[req.file_path],
        model=_MODEL,
    )

    return SummariseResponse(
        summary=parsed["summary"] or raw,
        key_risks=parsed["key_risks"],
        action_items=parsed["action_items"],
        model=_MODEL,
    )


# ── Weekly report ─────────────────────────────────────────────────────────────

class WeeklyReportRequest(BaseModel):
    matter_id: str
    user: str = "admin"


class WeeklyReportResponse(BaseModel):
    bullet_summary: List[str]
    top_changes: List[str]
    outstanding_items: List[str]
    model: str


_REPORT_PROMPT = """\
You are an AI analyst generating a concise weekly knowledge-base report.
Analyse the following document excerpts and produce:

1. A BULLET SUMMARY of the most important topics covered.
2. TOP CHANGES or key developments this period.
3. OUTSTANDING ITEMS or open questions.

Format:

## Bullet Summary
- <item>

## Top Changes
- <item>

## Outstanding Items
- <item>

Documents:
{context}
"""


@router.post("/weekly-report", response_model=WeeklyReportResponse)
async def weekly_report(req: WeeklyReportRequest, token_payload: dict = Depends(require_role("user", "admin"))):
    user = token_payload.get("username", "unknown")
    retriever = get_retriever()
    ensure_matter_has_indexed_docs(retriever, req.matter_id)

    # Sample up to 20 chunks as a cross-section of the knowledge base
    samples = retriever.store.get_chunks_by_matter(req.matter_id, limit=20)
    context = "\n\n---\n\n".join(
        f"[{i+1}] {c.file_path}:\n{c.text}" for i, c in enumerate(samples)
    )

    prompt = _REPORT_PROMPT.format(context=context[:10000])
    try:
        raw = _call_ollama(prompt)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ollama error: {exc}")

    parsed = _parse_structured(raw)
    log_event(user=user, action="weekly_report", matter_id=req.matter_id, model=_MODEL)

    return WeeklyReportResponse(
        bullet_summary=parsed.get("summary", "").splitlines() or [raw],
        top_changes=parsed.get("key_risks", []),
        outstanding_items=parsed.get("action_items", []),
        model=_MODEL,
    )
