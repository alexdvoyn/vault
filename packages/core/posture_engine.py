"""Posture assessment engine – evaluates controls against indexed evidence.

Orchestrates the LLM-based assessment of every control in a compliance
framework against documents indexed for a given matter, producing a
PostureSnapshot with per-control scores, drift alerts, and freshness
tracking.
"""

from __future__ import annotations

import json
import os
from typing import List
from uuid import uuid4

import httpx

from packages.core.controls import ControlFramework
from packages.core.posture import (
    PostureScore,
    PostureSnapshot,
    PostureStore,
    compute_overall_score,
    derive_overall_status,
    detect_drift,
    map_evidence_status,
    status_to_score,
    utc_rfc3339,
)
from packages.core.retriever import Retriever

_OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
_TIMEOUT = 180.0


# ---------------------------------------------------------------------------
# LLM interaction
# ---------------------------------------------------------------------------


def _call_ollama(prompt: str) -> str:
    resp = httpx.post(
        f"{_OLLAMA_BASE}/api/generate",
        json={"model": _MODEL, "prompt": prompt, "stream": False},
        timeout=_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json().get("response", "").strip()


def _build_assessment_prompt(
    control_id: str,
    control_title: str,
    control_description: str,
    evidence_guidance: str,
    context: str,
) -> str:
    return (
        "You are a compliance posture analyst for regulated financial institutions.\n"
        "Assess the following control against the provided evidence excerpts.\n"
        "Use ONLY the provided context. Produce strict JSON (no markdown fences).\n\n"
        f"Control ID: {control_id}\n"
        f"Control Title: {control_title}\n"
        f"Control Description: {control_description}\n"
        f"Evidence Guidance: {evidence_guidance}\n\n"
        "Output schema:\n"
        "{\n"
        '  "finding": "2-3 sentence compliance finding",\n'
        '  "status": "compliant|non_compliant|partial|insufficient_evidence",\n'
        '  "confidence": 0.0 to 1.0,\n'
        '  "gaps": ["..."],\n'
        '  "recommendations": ["..."]\n'
        "}\n\n"
        "If evidence is weak, absent, or does not address the control, "
        "set status to insufficient_evidence and confidence to a low value.\n"
        "Never fabricate evidence.\n\n"
        f"Evidence context:\n{context}\n"
    )


def _extract_json(raw: str) -> dict:
    """Best-effort JSON extraction from LLM output."""
    text = raw.strip()
    try:
        loaded = json.loads(text)
        if isinstance(loaded, dict):
            return loaded
    except json.JSONDecodeError:
        pass
    # Fallback: find first { ... } block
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
    raise ValueError("LLM did not return valid JSON.")


# ---------------------------------------------------------------------------
# Single-control assessment
# ---------------------------------------------------------------------------


def assess_control(
    control_id: str,
    control_title: str,
    control_description: str,
    evidence_guidance: str,
    matter_id: str,
    framework_id: str,
    retriever: Retriever,
    call_llm=None,
) -> PostureScore:
    """Assess a single control against the indexed evidence for a matter."""
    call_llm = call_llm or _call_ollama

    # Retrieve relevant evidence
    query = f"{control_title}: {evidence_guidance}"
    result = retriever.retrieve(query, matter_id=matter_id)

    prompt = _build_assessment_prompt(
        control_id=control_id,
        control_title=control_title,
        control_description=control_description,
        evidence_guidance=evidence_guidance,
        context=result.context_text if result.context_text else "No evidence found.",
    )

    try:
        raw = call_llm(prompt)
        parsed = _extract_json(raw)
    except Exception:
        # LLM failure → insufficient evidence
        return PostureScore(
            framework_id=framework_id,
            control_id=control_id,
            matter_id=matter_id,
            score=0.0,
            status="not_assessed",
            assessed_at=utc_rfc3339(),
            confidence=0.0,
            finding="Assessment could not be completed due to LLM error.",
            evidence_refs=[c.file_path for c in result.citations],
        )

    evidence_status = parsed.get("status", "insufficient_evidence")
    posture_status = map_evidence_status(evidence_status)
    score = status_to_score(evidence_status)
    confidence = min(max(float(parsed.get("confidence", 0.0)), 0.0), 1.0)

    return PostureScore(
        framework_id=framework_id,
        control_id=control_id,
        matter_id=matter_id,
        score=round(score, 4),
        status=posture_status,
        evidence_refs=[c.file_path for c in result.citations],
        assessed_at=utc_rfc3339(),
        confidence=round(confidence, 4),
        finding=parsed.get("finding", ""),
        gaps=parsed.get("gaps", []),
        recommendations=parsed.get("recommendations", []),
    )


# ---------------------------------------------------------------------------
# Full-framework assessment
# ---------------------------------------------------------------------------


def assess_framework(
    framework: ControlFramework,
    matter_id: str,
    retriever: Retriever,
    store: PostureStore,
    call_llm=None,
    audit_hash: str | None = None,
) -> PostureSnapshot:
    """Assess every control in a framework, producing a PostureSnapshot.

    Compares against the latest existing snapshot to generate drift alerts.
    """
    call_llm = call_llm or _call_ollama

    control_scores: List[PostureScore] = []
    for control in framework.controls:
        ps = assess_control(
            control_id=control.control_id,
            control_title=control.title,
            control_description=control.description,
            evidence_guidance=control.evidence_guidance,
            matter_id=matter_id,
            framework_id=framework.framework_id,
            retriever=retriever,
            call_llm=call_llm,
        )
        control_scores.append(ps)

    # Compute aggregates
    overall_score = compute_overall_score(control_scores)
    overall_status = derive_overall_status(control_scores)

    compliant = sum(1 for s in control_scores if s.status == "compliant")
    partial = sum(1 for s in control_scores if s.status == "partial")
    gap = sum(1 for s in control_scores if s.status == "gap")
    stale = sum(1 for s in control_scores if s.status == "stale")

    snapshot = PostureSnapshot(
        snapshot_id=str(uuid4()),
        framework_id=framework.framework_id,
        matter_id=matter_id,
        captured_at=utc_rfc3339(),
        overall_score=overall_score,
        overall_status=overall_status,
        control_scores=control_scores,
        total_controls=len(control_scores),
        compliant_count=compliant,
        partial_count=partial,
        gap_count=gap,
        stale_count=stale,
        model=_MODEL,
        audit_hash=audit_hash,
    )

    # Drift detection
    previous = store.get_latest_snapshot(matter_id, framework.framework_id)
    drift_alerts = detect_drift(previous, snapshot)
    snapshot.drift_alerts = drift_alerts

    # Compute per-control drift_from_previous
    if previous:
        prev_map = {s.control_id: s for s in previous.control_scores}
        for cs in snapshot.control_scores:
            prev_cs = prev_map.get(cs.control_id)
            if prev_cs:
                cs.drift_from_previous = round(cs.score - prev_cs.score, 4)

    # Persist
    store.save_snapshot(snapshot)

    return snapshot


# ---------------------------------------------------------------------------
# Posture report rendering
# ---------------------------------------------------------------------------

_STATUS_BADGE = {
    "compliant": "✅ Compliant",
    "partial": "🟡 Partial",
    "gap": "❌ Gap",
    "stale": "⏰ Stale",
    "not_assessed": "⚪ Not Assessed",
}


def render_posture_report(snapshot: PostureSnapshot) -> str:
    """Render a PostureSnapshot as a Markdown posture report."""
    lines: list[str] = [
        "# Compliance Posture Report",
        "",
        f"- **Framework:** {snapshot.framework_id}",
        f"- **Matter:** {snapshot.matter_id}",
        f"- **Snapshot ID:** {snapshot.snapshot_id}",
        f"- **Captured At:** {snapshot.captured_at}",
        f"- **Overall Score:** {snapshot.overall_score:.0%}",
        f"- **Overall Status:** {_STATUS_BADGE.get(snapshot.overall_status, snapshot.overall_status)}",
        f"- **Model:** {snapshot.model}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "| --- | ---: |",
        f"| Total Controls | {snapshot.total_controls} |",
        f"| Compliant | {snapshot.compliant_count} |",
        f"| Partial | {snapshot.partial_count} |",
        f"| Gap | {snapshot.gap_count} |",
        f"| Stale | {snapshot.stale_count} |",
        "",
    ]

    # Drift alerts
    if snapshot.drift_alerts:
        lines.extend(
            [
                "## Drift Alerts",
                "",
                "| Control | Type | Previous | Current | Action |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for da in snapshot.drift_alerts:
            lines.append(
                f"| {da.control_id} | {da.drift_type} | "
                f"{da.previous_status} ({da.previous_score:.0%}) | "
                f"{da.current_status} ({da.current_score:.0%}) | "
                f"{da.recommended_action} |"
            )
        lines.append("")

    # Per-control detail
    lines.extend(["## Control Details", ""])
    for cs in snapshot.control_scores:
        badge = _STATUS_BADGE.get(cs.status, cs.status)
        drift_indicator = ""
        if cs.drift_from_previous > 0:
            drift_indicator = f" ↑ +{cs.drift_from_previous:.0%}"
        elif cs.drift_from_previous < 0:
            drift_indicator = f" ↓ {cs.drift_from_previous:.0%}"

        lines.extend(
            [
                f"### {cs.control_id}",
                "",
                f"**Status:** {badge} | **Score:** {cs.score:.0%} | "
                f"**Confidence:** {cs.confidence:.0%}{drift_indicator}",
                "",
                f"**Finding:** {cs.finding}",
                "",
            ]
        )
        if cs.gaps:
            lines.append("**Gaps:**")
            for g in cs.gaps:
                lines.append(f"- {g}")
            lines.append("")
        if cs.recommendations:
            lines.append("**Recommendations:**")
            for r in cs.recommendations:
                lines.append(f"- {r}")
            lines.append("")
        if cs.evidence_refs:
            lines.append("**Evidence Sources:**")
            for ref in cs.evidence_refs:
                lines.append(f"- `{ref}`")
            lines.append("")

    # Footer
    lines.extend(
        [
            "---",
            f"Integrity Hash: `{snapshot.audit_hash or 'unavailable'}`",
        ]
    )
    return "\n".join(lines)
