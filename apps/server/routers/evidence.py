"""Evidence pack router: generate, assemble, and export compliance evidence."""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from apps.server.audit import log_event, read_log  # noqa: E402
from apps.server.deps import get_retriever  # noqa: E402
from apps.server.matter import ensure_matter_has_indexed_docs  # noqa: E402
from apps.server.auth import require_role  # noqa: E402
from packages.core.version import get_app_version  # noqa: E402

router = APIRouter()

_OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
_TIMEOUT = 180.0

_PACKS: dict[str, "EvidencePackResponse"] = {}
_STATUS_ORDER = {
    "compliant": 0,
    "partial": 1,
    "insufficient_evidence": 2,
    "non_compliant": 3,
}


class EvidenceExcerpt(BaseModel):
    source_file: str
    page: int | None = None
    excerpt: str
    relevance_note: str


class EvidenceGenerateRequest(BaseModel):
    matter_id: str
    control_id: str
    question: str
    user: str = "admin"
    output_format: Literal["json", "pdf", "docx"] = "json"


class EvidenceGenerateResponse(BaseModel):
    control_id: str
    question: str
    finding: str
    status: Literal["compliant", "non_compliant", "partial", "insufficient_evidence"]
    evidence_excerpts: list[EvidenceExcerpt]
    gaps: list[str]
    recommendations: list[str]
    model: str


class EvidencePackRequest(BaseModel):
    matter_id: str
    pack_name: str
    control_ids: list[str]
    user: str = "admin"


class EvidencePackMetadata(BaseModel):
    generator_version: str
    model_used: str
    total_sources_cited: int
    audit_hash: str | None = None


class EvidencePackResponse(BaseModel):
    pack_id: str
    generated_at: str
    matter_id: str
    pack_name: str
    overall_status: Literal["compliant", "non_compliant", "partial", "insufficient_evidence"]
    controls: list[EvidenceGenerateResponse]
    metadata: EvidencePackMetadata


class EvidenceExportRequest(BaseModel):
    matter_id: str
    pack_id: str
    format: Literal["json", "markdown"]


class _EvidenceLLMResponse(BaseModel):
    finding: str
    status: Literal["compliant", "non_compliant", "partial", "insufficient_evidence"]
    evidence_excerpts: list[EvidenceExcerpt]
    gaps: list[str]
    recommendations: list[str]


def _utc_rfc3339() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _call_ollama(prompt: str) -> str:
    resp = httpx.post(
        f"{_OLLAMA_BASE}/api/generate",
        json={"model": _MODEL, "prompt": prompt, "stream": False},
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get("response", "").strip()


def _build_prompt(matter_id: str, control_id: str, question: str, context: str) -> str:
    return (
        "You are a compliance evidence analyst for CBI-regulated fintech firms.\n"
        "Use ONLY the provided context and produce strict JSON (no markdown).\n\n"
        f"Matter ID: {matter_id}\n"
        f"Control ID: {control_id}\n"
        f"Question: {question}\n\n"
        "Output schema:\n"
        "{\n"
        '  "finding": "2-3 sentence compliance finding",\n'
        '  "status": "compliant|non_compliant|partial|insufficient_evidence",\n'
        '  "evidence_excerpts": [\n'
        '    {"source_file": "...", "page": 1, "excerpt": "...", "relevance_note": "..."}\n'
        "  ],\n"
        '  "gaps": ["..."],\n'
        '  "recommendations": ["..."]\n'
        "}\n\n"
        "If evidence is weak or absent, set status to insufficient_evidence.\n"
        "Never invent files, pages, or excerpts.\n\n"
        f"Context:\n{context}\n"
    )


def _extract_json(raw: str) -> dict:
    text = raw.strip()
    try:
        loaded = json.loads(text)
        if isinstance(loaded, dict):
            return loaded
    except json.JSONDecodeError:
        pass
    decoder = json.JSONDecoder()
    start = text.find("{")
    while start != -1:
        try:
            loaded, _ = decoder.raw_decode(text[start:])
            if isinstance(loaded, dict):
                return loaded
        except json.JSONDecodeError:
            pass
        start = text.find("{", start + 1)
    raise ValueError("Model did not return a valid JSON object.")


def _generate_control_result(
    *,
    matter_id: str,
    control_id: str,
    question: str,
    user: str,
    output_format: str,
    pack_id: str | None = None,
) -> EvidenceGenerateResponse:
    retriever = get_retriever()
    ensure_matter_has_indexed_docs(retriever, matter_id)
    result = retriever.retrieve(question, matter_id=matter_id)
    prompt = _build_prompt(matter_id, control_id, question, result.context_text)

    try:
        raw = _call_ollama(prompt)
    except Exception:
        raise HTTPException(status_code=502, detail="Ollama request failed.")

    try:
        parsed = _EvidenceLLMResponse.model_validate(_extract_json(raw))
    except Exception:
        raise HTTPException(status_code=502, detail="Failed to parse structured LLM output.")

    files = [citation.file_path for citation in result.citations]
    log_event(
        user=user,
        action="evidence_generate",
        matter_id=matter_id,
        files=files,
        model=_MODEL,
        extra={
            "control_id": control_id,
            "question": question,
            "output_format": output_format,
            "pack_id": pack_id,
        },
    )

    return EvidenceGenerateResponse(
        control_id=control_id,
        question=question,
        finding=parsed.finding,
        status=parsed.status,
        evidence_excerpts=parsed.evidence_excerpts,
        gaps=parsed.gaps,
        recommendations=parsed.recommendations,
        model=_MODEL,
    )


def _worst_status(controls: list[EvidenceGenerateResponse]) -> str:
    if not controls:
        return "insufficient_evidence"
    return max(controls, key=lambda control: _STATUS_ORDER[control.status]).status


def _sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
    return cleaned or "evidence_pack"


def _pack_audit_entries(matter_id: str, pack_id: str) -> list[dict]:
    entries = read_log()
    return [
        entry
        for entry in entries
        if entry.get("matter_id") == matter_id and entry.get("extra", {}).get("pack_id") == pack_id
    ]


def _status_badge(status: str) -> str:
    badges = {
        "compliant": "✅ Compliant",
        "partial": "🟡 Partial",
        "insufficient_evidence": "⚪ Insufficient Evidence",
        "non_compliant": "❌ Non-Compliant",
    }
    return badges.get(status, status)


def _control_anchor(control_id: str) -> str:
    return control_id.lower().replace(".", "")


def _md_escape(value: str) -> str:
    return value.replace("|", r"\|").replace("\n", " ")


def _render_markdown(pack: EvidencePackResponse) -> str:
    entries = _pack_audit_entries(pack.matter_id, pack.pack_id)
    lines: list[str] = [
        f"# Evidence Pack: {pack.pack_name}",
        "",
        f"- **Generated At:** {pack.generated_at}",
        f"- **Matter ID:** {pack.matter_id}",
        f"- **Pack ID:** {pack.pack_id}",
        f"- **Overall Status:** {_status_badge(pack.overall_status)}",
        "",
        "## Table of Contents",
    ]
    for control in pack.controls:
        lines.append(f"- [{control.control_id}](#{_control_anchor(control.control_id)})")

    for control in pack.controls:
        lines.extend(
            [
                "",
                f"## {control.control_id}",
                "",
                f"**Status:** {_status_badge(control.status)}",
                "",
                "### Finding",
                control.finding,
                "",
                "### Evidence Excerpts",
                "",
                "| Source File | Page | Excerpt | Relevance |",
                "| --- | ---: | --- | --- |",
            ]
        )
        for excerpt in control.evidence_excerpts:
            lines.append(
                f"| {_md_escape(excerpt.source_file)} | "
                f"{excerpt.page if excerpt.page is not None else ''} | "
                f"{_md_escape(excerpt.excerpt)} | {_md_escape(excerpt.relevance_note)} |"
            )
        lines.extend(["", "### Gaps"])
        if control.gaps:
            lines.extend([f"- {gap}" for gap in control.gaps])
        else:
            lines.append("- None")
        lines.extend(["", "### Recommendations"])
        if control.recommendations:
            lines.extend([f"- {item}" for item in control.recommendations])
        else:
            lines.append("- None")

    lines.extend(["", "## Appendix: Audit Trail Entries", ""])
    if entries:
        for entry in entries:
            lines.extend(["```json", json.dumps(entry, indent=2, ensure_ascii=False), "```", ""])
    else:
        lines.append("_No matching audit entries found for this pack._")
    lines.extend(
        [
            "",
            f"---\nIntegrity Hash: `{pack.metadata.audit_hash or 'unavailable'}`",
        ]
    )
    return "\n".join(lines)


@router.post("/generate", response_model=EvidenceGenerateResponse)
async def generate_evidence(req: EvidenceGenerateRequest, token_payload: dict = Depends(require_role("user", "admin"))):
    user = token_payload.get("username", "unknown")
    return _generate_control_result(
        matter_id=req.matter_id,
        control_id=req.control_id,
        question=req.question,
        user=user,
        output_format=req.output_format,
    )


@router.post("/pack", response_model=EvidencePackResponse)
async def generate_pack(req: EvidencePackRequest, token_payload: dict = Depends(require_role("user", "admin"))):
    user = token_payload.get("username", "unknown")
    if not req.control_ids:
        raise HTTPException(status_code=422, detail="control_ids must not be empty.")

    pack_id = str(uuid4())
    controls: list[EvidenceGenerateResponse] = []
    for control_id in req.control_ids:
        question = f"Assess compliance posture for control {control_id}."
        controls.append(
            _generate_control_result(
                matter_id=req.matter_id,
                control_id=control_id,
                question=question,
                user=user,
                output_format="json",
                pack_id=pack_id,
            )
        )

    log_event(
        user=user,
        action="evidence_pack",
        matter_id=req.matter_id,
        files=[excerpt.source_file for control in controls for excerpt in control.evidence_excerpts],
        model=_MODEL,
        extra={"pack_id": pack_id, "pack_name": req.pack_name, "control_ids": req.control_ids},
    )
    pack_entries = _pack_audit_entries(req.matter_id, pack_id)
    audit_hash = pack_entries[-1].get("hash") if pack_entries else None

    pack = EvidencePackResponse(
        pack_id=pack_id,
        generated_at=_utc_rfc3339(),
        matter_id=req.matter_id,
        pack_name=req.pack_name,
        overall_status=_worst_status(controls),
        controls=controls,
        metadata=EvidencePackMetadata(
            generator_version=get_app_version(),
            model_used=_MODEL,
            total_sources_cited=sum(len(control.evidence_excerpts) for control in controls),
            audit_hash=audit_hash,
        ),
    )
    _PACKS[pack_id] = pack
    return pack


@router.post("/export")
async def export_pack(req: EvidenceExportRequest):
    pack = _PACKS.get(req.pack_id)
    if not pack or pack.matter_id != req.matter_id:
        raise HTTPException(status_code=404, detail="Evidence pack not found.")

    safe_name = _sanitize_filename(pack.pack_name)
    if req.format == "json":
        return Response(
            content=pack.model_dump_json(indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}_{pack.pack_id}.json"'},
        )

    markdown = _render_markdown(pack)
    return Response(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_{pack.pack_id}.md"'},
    )
