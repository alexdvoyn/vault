"""Posture router: continuous compliance posture assessment, history, drift, and reporting."""
from __future__ import annotations

import os
import sys
from dataclasses import asdict
from pathlib import Path
from typing import List, Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT))

from apps.server.audit import log_event, read_log
from apps.server.auth import require_role
from apps.server.deps import get_retriever
from apps.server.matter import ensure_matter_has_indexed_docs
from packages.core.frameworks import list_frameworks, load_framework
from packages.core.posture import (
    DriftAlert,
    FreshnessRule,
    PostureScore,
    PostureSnapshot,
    PostureStore,
    detect_drift,
    utc_rfc3339,
)
from packages.core.posture_engine import (
    assess_framework,
    render_posture_report,
    _call_ollama,
)

router = APIRouter()

_POSTURE_DIR = os.getenv("POSTURE_STORE_PATH", "./data/posture")
_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def _get_posture_store() -> PostureStore:
    return PostureStore(_POSTURE_DIR)


# ── Request / Response models ─────────────────────────────────────────────────


class PostureAssessRequest(BaseModel):
    matter_id: str
    framework_id: str


class PostureScoreOut(BaseModel):
    framework_id: str
    control_id: str
    matter_id: str
    score: float
    status: str
    evidence_refs: List[str]
    assessed_at: str
    drift_from_previous: float
    freshness_expiry: str | None
    confidence: float
    finding: str
    gaps: List[str]
    recommendations: List[str]


class DriftAlertOut(BaseModel):
    alert_id: str
    control_id: str
    drift_type: str
    previous_status: str
    previous_score: float
    current_status: str
    current_score: float
    root_cause: str
    recommended_action: str
    created_at: str


class PostureSnapshotOut(BaseModel):
    snapshot_id: str
    framework_id: str
    matter_id: str
    captured_at: str
    overall_score: float
    overall_status: str
    total_controls: int
    compliant_count: int
    partial_count: int
    gap_count: int
    stale_count: int
    model: str
    audit_hash: str | None
    control_scores: List[PostureScoreOut]
    drift_alerts: List[DriftAlertOut]


class PostureSnapshotSummary(BaseModel):
    snapshot_id: str
    framework_id: str
    matter_id: str
    captured_at: str
    overall_score: float
    overall_status: str
    total_controls: int
    compliant_count: int
    partial_count: int
    gap_count: int
    stale_count: int
    drift_alert_count: int


class PostureDashboard(BaseModel):
    matter_id: str
    frameworks: List[PostureDashboardFramework]


class PostureDashboardFramework(BaseModel):
    framework_id: str
    framework_name: str
    latest_score: float | None
    latest_status: str | None
    latest_snapshot_id: str | None
    latest_captured_at: str | None
    total_controls: int
    compliant_count: int
    partial_count: int
    gap_count: int
    stale_count: int
    drift_alert_count: int
    trend: List[PostureTrendPoint]


# Fix forward reference issue – redefine PostureDashboard after its dependency
class PostureTrendPoint(BaseModel):
    captured_at: str
    overall_score: float
    overall_status: str


class PostureDashboardFramework(BaseModel):
    framework_id: str
    framework_name: str
    latest_score: float | None
    latest_status: str | None
    latest_snapshot_id: str | None
    latest_captured_at: str | None
    total_controls: int
    compliant_count: int
    partial_count: int
    gap_count: int
    stale_count: int
    drift_alert_count: int
    trend: List[PostureTrendPoint]


class PostureDashboard(BaseModel):
    matter_id: str
    frameworks: List[PostureDashboardFramework]


class FreshnessRuleIn(BaseModel):
    evidence_type: str
    max_age_days: int
    framework_id: str = "*"
    control_ids: List[str] = []


class FreshnessRuleOut(BaseModel):
    evidence_type: str
    max_age_days: int
    framework_id: str
    control_ids: List[str]


class PostureReportRequest(BaseModel):
    matter_id: str
    snapshot_id: str


class PostureDriftRequest(BaseModel):
    matter_id: str
    framework_id: str
    snapshot_id_a: str | None = None
    snapshot_id_b: str | None = None


class PostureDriftResponse(BaseModel):
    framework_id: str
    matter_id: str
    snapshot_a_id: str
    snapshot_b_id: str
    drift_alerts: List[DriftAlertOut]


# ── Helpers ───────────────────────────────────────────────────────────────────


def _snapshot_to_out(s: PostureSnapshot) -> PostureSnapshotOut:
    return PostureSnapshotOut(
        snapshot_id=s.snapshot_id,
        framework_id=s.framework_id,
        matter_id=s.matter_id,
        captured_at=s.captured_at,
        overall_score=s.overall_score,
        overall_status=s.overall_status,
        total_controls=s.total_controls,
        compliant_count=s.compliant_count,
        partial_count=s.partial_count,
        gap_count=s.gap_count,
        stale_count=s.stale_count,
        model=s.model,
        audit_hash=s.audit_hash,
        control_scores=[
            PostureScoreOut(**asdict(cs)) for cs in s.control_scores
        ],
        drift_alerts=[
            DriftAlertOut(**asdict(da)) for da in s.drift_alerts
        ],
    )


def _snapshot_to_summary(s: PostureSnapshot) -> PostureSnapshotSummary:
    return PostureSnapshotSummary(
        snapshot_id=s.snapshot_id,
        framework_id=s.framework_id,
        matter_id=s.matter_id,
        captured_at=s.captured_at,
        overall_score=s.overall_score,
        overall_status=s.overall_status,
        total_controls=s.total_controls,
        compliant_count=s.compliant_count,
        partial_count=s.partial_count,
        gap_count=s.gap_count,
        stale_count=s.stale_count,
        drift_alert_count=len(s.drift_alerts),
    )


# ── Endpoints ─────────────────────────────────────────────────────────────────


@router.post("/assess", response_model=PostureSnapshotOut)
async def assess_posture(
    req: PostureAssessRequest,
    token_payload: dict = Depends(require_role("user", "admin")),
):
    """Run a full posture assessment for a matter against a framework."""
    user = token_payload.get("username", "unknown")

    try:
        framework = load_framework(req.framework_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Framework not found.")

    retriever = get_retriever()
    ensure_matter_has_indexed_docs(retriever, req.matter_id)

    store = _get_posture_store()

    snapshot = assess_framework(
        framework=framework,
        matter_id=req.matter_id,
        retriever=retriever,
        store=store,
    )

    # Audit log
    log_event(
        user=user,
        action="posture_assess",
        matter_id=req.matter_id,
        model=_MODEL,
        extra={
            "framework_id": req.framework_id,
            "snapshot_id": snapshot.snapshot_id,
            "overall_score": snapshot.overall_score,
            "overall_status": snapshot.overall_status,
            "drift_alert_count": len(snapshot.drift_alerts),
        },
    )

    return _snapshot_to_out(snapshot)


@router.get("/snapshot/{snapshot_id}", response_model=PostureSnapshotOut)
async def get_snapshot(snapshot_id: str):
    """Retrieve a specific posture snapshot by ID."""
    store = _get_posture_store()
    snap = store.get_snapshot(snapshot_id)
    if snap is None:
        raise HTTPException(status_code=404, detail="Snapshot not found.")
    return _snapshot_to_out(snap)


@router.get("/history", response_model=List[PostureSnapshotSummary])
async def posture_history(
    matter_id: str,
    framework_id: str | None = None,
    limit: int = 50,
):
    """List posture snapshots for a matter, newest first."""
    store = _get_posture_store()
    snaps = store.list_snapshots(matter_id, framework_id, limit=limit)
    return [_snapshot_to_summary(s) for s in snaps]


@router.post("/drift", response_model=PostureDriftResponse)
async def compute_drift(req: PostureDriftRequest):
    """Compare two snapshots and return drift alerts.

    If snapshot IDs are omitted, compares the two most recent snapshots for
    the given matter + framework.
    """
    store = _get_posture_store()

    if req.snapshot_id_a and req.snapshot_id_b:
        snap_a = store.get_snapshot(req.snapshot_id_a)
        snap_b = store.get_snapshot(req.snapshot_id_b)
        if not snap_a or not snap_b:
            raise HTTPException(status_code=404, detail="One or both snapshots not found.")
    else:
        snaps = store.list_snapshots(req.matter_id, req.framework_id, limit=2)
        if len(snaps) < 2:
            raise HTTPException(
                status_code=400,
                detail="Need at least two snapshots to compute drift.",
            )
        snap_b = snaps[0]  # newest
        snap_a = snaps[1]  # previous

    alerts = detect_drift(snap_a, snap_b)
    return PostureDriftResponse(
        framework_id=req.framework_id,
        matter_id=req.matter_id,
        snapshot_a_id=snap_a.snapshot_id,
        snapshot_b_id=snap_b.snapshot_id,
        drift_alerts=[DriftAlertOut(**asdict(a)) for a in alerts],
    )


@router.get("/dashboard", response_model=PostureDashboard)
async def posture_dashboard(matter_id: str):
    """Return current posture heatmap data for all frameworks."""
    store = _get_posture_store()
    frameworks_data: List[PostureDashboardFramework] = []

    for fw_summary in list_frameworks():
        snaps = store.list_snapshots(
            matter_id, fw_summary.framework_id, limit=10
        )
        if snaps:
            latest = snaps[0]
            trend = [
                PostureTrendPoint(
                    captured_at=s.captured_at,
                    overall_score=s.overall_score,
                    overall_status=s.overall_status,
                )
                for s in reversed(snaps)  # oldest first for trend
            ]
            frameworks_data.append(
                PostureDashboardFramework(
                    framework_id=fw_summary.framework_id,
                    framework_name=fw_summary.name,
                    latest_score=latest.overall_score,
                    latest_status=latest.overall_status,
                    latest_snapshot_id=latest.snapshot_id,
                    latest_captured_at=latest.captured_at,
                    total_controls=latest.total_controls,
                    compliant_count=latest.compliant_count,
                    partial_count=latest.partial_count,
                    gap_count=latest.gap_count,
                    stale_count=latest.stale_count,
                    drift_alert_count=len(latest.drift_alerts),
                    trend=trend,
                )
            )
        else:
            frameworks_data.append(
                PostureDashboardFramework(
                    framework_id=fw_summary.framework_id,
                    framework_name=fw_summary.name,
                    latest_score=None,
                    latest_status=None,
                    latest_snapshot_id=None,
                    latest_captured_at=None,
                    total_controls=fw_summary.control_count,
                    compliant_count=0,
                    partial_count=0,
                    gap_count=0,
                    stale_count=0,
                    drift_alert_count=0,
                    trend=[],
                )
            )

    return PostureDashboard(matter_id=matter_id, frameworks=frameworks_data)


@router.post("/freshness-rules", response_model=List[FreshnessRuleOut])
async def add_freshness_rule(
    rule: FreshnessRuleIn,
    token_payload: dict = Depends(require_role("admin")),
):
    """Add a new evidence freshness rule."""
    store = _get_posture_store()
    new_rule = FreshnessRule(
        evidence_type=rule.evidence_type,
        max_age_days=rule.max_age_days,
        framework_id=rule.framework_id,
        control_ids=rule.control_ids,
    )
    rules = store.add_rule(new_rule)
    return [FreshnessRuleOut(**asdict(r)) for r in rules]


@router.get("/freshness-rules", response_model=List[FreshnessRuleOut])
async def list_freshness_rules():
    """List all configured evidence freshness rules."""
    store = _get_posture_store()
    rules = store.load_rules()
    return [FreshnessRuleOut(**asdict(r)) for r in rules]


@router.post("/report")
async def export_posture_report(req: PostureReportRequest):
    """Export a posture snapshot as a Markdown report."""
    store = _get_posture_store()
    snap = store.get_snapshot(req.snapshot_id)
    if snap is None or snap.matter_id != req.matter_id:
        raise HTTPException(status_code=404, detail="Snapshot not found.")

    markdown = render_posture_report(snap)
    filename = f"posture_report_{snap.framework_id}_{snap.snapshot_id[:8]}.md"
    return Response(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
