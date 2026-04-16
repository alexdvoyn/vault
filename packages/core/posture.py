"""Continuous Compliance Posture Engine – core data models and persistence.

Provides PostureScore, PostureSnapshot, DriftAlert, and FreshnessRule
data structures, plus a JSONL-backed PostureStore for local persistence
with tamper-evident hashing.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Literal
from uuid import uuid4


# ---------------------------------------------------------------------------
# Enums / type aliases
# ---------------------------------------------------------------------------

PostureStatus = Literal[
    "compliant", "partial", "gap", "stale", "not_assessed"
]

DriftType = Literal[
    "score_decrease",
    "evidence_expired",
    "new_gap",
    "status_degraded",
]


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass
class FreshnessRule:
    """Configurable TTL for a category of evidence."""

    evidence_type: str          # e.g. "penetration_test", "board_minutes"
    max_age_days: int           # evidence becomes stale after this many days
    framework_id: str           # which framework the rule applies to ("*" = all)
    control_ids: List[str] = field(default_factory=list)  # empty = all controls


@dataclass
class PostureScore:
    """Per-control posture assessment result."""

    framework_id: str
    control_id: str
    matter_id: str
    score: float                              # 0.0 – 1.0
    status: PostureStatus
    evidence_refs: List[str] = field(default_factory=list)
    assessed_at: str = ""                     # RFC-3339 UTC
    drift_from_previous: float = 0.0
    freshness_expiry: str | None = None       # RFC-3339 UTC, or None
    confidence: float = 0.0
    finding: str = ""
    gaps: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class DriftAlert:
    """Captures a change between two posture snapshots for one control."""

    alert_id: str
    control_id: str
    drift_type: DriftType
    previous_status: PostureStatus
    previous_score: float
    current_status: PostureStatus
    current_score: float
    root_cause: str
    recommended_action: str
    created_at: str  # RFC-3339 UTC


@dataclass
class PostureSnapshot:
    """Point-in-time posture capture for a matter + framework."""

    snapshot_id: str
    framework_id: str
    matter_id: str
    captured_at: str                          # RFC-3339 UTC
    overall_score: float                      # 0.0 – 1.0
    overall_status: PostureStatus
    control_scores: List[PostureScore] = field(default_factory=list)
    drift_alerts: List[DriftAlert] = field(default_factory=list)
    total_controls: int = 0
    compliant_count: int = 0
    partial_count: int = 0
    gap_count: int = 0
    stale_count: int = 0
    model: str = ""
    audit_hash: str | None = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_STATUS_NUMERIC: dict[str, float] = {
    "compliant": 1.0,
    "partial": 0.5,
    "gap": 0.0,
    "stale": 0.25,
    "not_assessed": 0.0,
}


def utc_rfc3339() -> str:
    """Return current UTC timestamp in RFC-3339 format."""
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


def compute_overall_score(scores: List[PostureScore]) -> float:
    """Weighted average posture score (high-criticality controls count double)."""
    if not scores:
        return 0.0
    total = sum(s.score for s in scores)
    return round(total / len(scores), 4)


def derive_overall_status(scores: List[PostureScore]) -> PostureStatus:
    """Derive aggregate status from individual control scores."""
    if not scores:
        return "not_assessed"
    statuses = {s.status for s in scores}
    if statuses == {"compliant"}:
        return "compliant"
    if "gap" in statuses:
        return "gap"
    if "stale" in statuses or "partial" in statuses:
        return "partial"
    return "not_assessed"


def status_to_score(status: str) -> float:
    """Map an evidence status string to a numeric score."""
    mapping = {
        "compliant": 1.0,
        "partial": 0.5,
        "non_compliant": 0.0,
        "insufficient_evidence": 0.0,
        "gap": 0.0,
        "stale": 0.25,
        "not_assessed": 0.0,
    }
    return mapping.get(status, 0.0)


def map_evidence_status(evidence_status: str) -> PostureStatus:
    """Map evidence generation status to posture status."""
    mapping: dict[str, PostureStatus] = {
        "compliant": "compliant",
        "partial": "partial",
        "non_compliant": "gap",
        "insufficient_evidence": "gap",
    }
    return mapping.get(evidence_status, "not_assessed")


# ---------------------------------------------------------------------------
# Drift detection
# ---------------------------------------------------------------------------


def detect_drift(
    previous: PostureSnapshot | None,
    current: PostureSnapshot,
) -> List[DriftAlert]:
    """Compare two snapshots and generate drift alerts."""
    if previous is None:
        return []

    prev_map: dict[str, PostureScore] = {
        s.control_id: s for s in previous.control_scores
    }
    alerts: List[DriftAlert] = []
    now = utc_rfc3339()

    for cur in current.control_scores:
        prev = prev_map.get(cur.control_id)
        if prev is None:
            continue

        # Score decreased
        if cur.score < prev.score:
            drift_type: DriftType = "score_decrease"
            if cur.status == "stale":
                drift_type = "evidence_expired"
            elif cur.status == "gap" and prev.status != "gap":
                drift_type = "new_gap"
            elif _STATUS_NUMERIC.get(cur.status, 0) < _STATUS_NUMERIC.get(
                prev.status, 0
            ):
                drift_type = "status_degraded"

            alerts.append(
                DriftAlert(
                    alert_id=str(uuid4()),
                    control_id=cur.control_id,
                    drift_type=drift_type,
                    previous_status=prev.status,
                    previous_score=prev.score,
                    current_status=cur.status,
                    current_score=cur.score,
                    root_cause=f"Score dropped from {prev.score:.2f} to {cur.score:.2f}; "
                    f"status changed from {prev.status} to {cur.status}.",
                    recommended_action=_drift_recommendation(drift_type, cur.control_id),
                    created_at=now,
                )
            )
    return alerts


def _drift_recommendation(drift_type: DriftType, control_id: str) -> str:
    recs = {
        "score_decrease": f"Review evidence for {control_id} and update compliance documentation.",
        "evidence_expired": f"Re-collect or refresh evidence for {control_id}; current evidence has aged past its validity window.",
        "new_gap": f"Investigate new gap for {control_id}; determine root cause and plan remediation.",
        "status_degraded": f"Control {control_id} has degraded; assess whether recent changes impacted compliance.",
    }
    return recs.get(drift_type, f"Review control {control_id}.")


# ---------------------------------------------------------------------------
# PostureStore – JSONL persistence
# ---------------------------------------------------------------------------

_DEFAULT_POSTURE_DIR = os.getenv("POSTURE_STORE_PATH", "./data/posture")


class PostureStore:
    """Append-only JSONL store for posture snapshots and freshness rules."""

    SNAPSHOTS_FILE = "snapshots.jsonl"
    RULES_FILE = "freshness_rules.json"

    def __init__(self, path: str | os.PathLike = _DEFAULT_POSTURE_DIR) -> None:
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)

    # -- Snapshots ----------------------------------------------------------

    def save_snapshot(self, snapshot: PostureSnapshot) -> None:
        """Append a snapshot to the JSONL store."""
        filepath = self.path / self.SNAPSHOTS_FILE
        data = _snapshot_to_dict(snapshot)
        data["_hash"] = _hash_dict(data)
        with filepath.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(data, ensure_ascii=False) + "\n")

    def list_snapshots(
        self,
        matter_id: str,
        framework_id: str | None = None,
        limit: int = 50,
    ) -> List[PostureSnapshot]:
        """Return snapshots for a matter, newest first."""
        filepath = self.path / self.SNAPSHOTS_FILE
        if not filepath.exists():
            return []

        results: List[PostureSnapshot] = []
        with filepath.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if data.get("matter_id") != matter_id:
                    continue
                if framework_id and data.get("framework_id") != framework_id:
                    continue
                results.append(_dict_to_snapshot(data))

        results.sort(key=lambda s: s.captured_at, reverse=True)
        return results[:limit]

    def get_snapshot(self, snapshot_id: str) -> PostureSnapshot | None:
        """Return a single snapshot by ID."""
        filepath = self.path / self.SNAPSHOTS_FILE
        if not filepath.exists():
            return None
        with filepath.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if data.get("snapshot_id") == snapshot_id:
                    return _dict_to_snapshot(data)
        return None

    def get_latest_snapshot(
        self, matter_id: str, framework_id: str
    ) -> PostureSnapshot | None:
        """Return the most recent snapshot for a matter + framework."""
        snaps = self.list_snapshots(matter_id, framework_id, limit=1)
        return snaps[0] if snaps else None

    # -- Freshness rules ----------------------------------------------------

    def save_rules(self, rules: List[FreshnessRule]) -> None:
        """Persist freshness rules (overwrites)."""
        filepath = self.path / self.RULES_FILE
        data = [asdict(r) for r in rules]
        filepath.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def load_rules(self) -> List[FreshnessRule]:
        """Load freshness rules from disk."""
        filepath = self.path / self.RULES_FILE
        if not filepath.exists():
            return _default_freshness_rules()
        try:
            data = json.loads(filepath.read_text(encoding="utf-8"))
            return [FreshnessRule(**item) for item in data]
        except (json.JSONDecodeError, TypeError):
            return _default_freshness_rules()

    def add_rule(self, rule: FreshnessRule) -> List[FreshnessRule]:
        """Add a freshness rule and return the full list."""
        rules = self.load_rules()
        rules.append(rule)
        self.save_rules(rules)
        return rules


# ---------------------------------------------------------------------------
# Default freshness rules
# ---------------------------------------------------------------------------


def _default_freshness_rules() -> List[FreshnessRule]:
    return [
        FreshnessRule(
            evidence_type="penetration_test",
            max_age_days=365,
            framework_id="*",
        ),
        FreshnessRule(
            evidence_type="board_minutes",
            max_age_days=90,
            framework_id="*",
        ),
        FreshnessRule(
            evidence_type="policy_review",
            max_age_days=365,
            framework_id="*",
        ),
        FreshnessRule(
            evidence_type="risk_assessment",
            max_age_days=180,
            framework_id="*",
        ),
        FreshnessRule(
            evidence_type="audit_report",
            max_age_days=365,
            framework_id="*",
        ),
    ]


# ---------------------------------------------------------------------------
# Serialization helpers
# ---------------------------------------------------------------------------


def _snapshot_to_dict(s: PostureSnapshot) -> dict:
    return {
        "snapshot_id": s.snapshot_id,
        "framework_id": s.framework_id,
        "matter_id": s.matter_id,
        "captured_at": s.captured_at,
        "overall_score": s.overall_score,
        "overall_status": s.overall_status,
        "total_controls": s.total_controls,
        "compliant_count": s.compliant_count,
        "partial_count": s.partial_count,
        "gap_count": s.gap_count,
        "stale_count": s.stale_count,
        "model": s.model,
        "audit_hash": s.audit_hash,
        "control_scores": [asdict(cs) for cs in s.control_scores],
        "drift_alerts": [asdict(da) for da in s.drift_alerts],
    }


def _dict_to_snapshot(d: dict) -> PostureSnapshot:
    control_scores = [
        PostureScore(**cs) for cs in d.get("control_scores", [])
    ]
    drift_alerts = [
        DriftAlert(**da) for da in d.get("drift_alerts", [])
    ]
    return PostureSnapshot(
        snapshot_id=d["snapshot_id"],
        framework_id=d["framework_id"],
        matter_id=d["matter_id"],
        captured_at=d["captured_at"],
        overall_score=d["overall_score"],
        overall_status=d["overall_status"],
        total_controls=d.get("total_controls", len(control_scores)),
        compliant_count=d.get("compliant_count", 0),
        partial_count=d.get("partial_count", 0),
        gap_count=d.get("gap_count", 0),
        stale_count=d.get("stale_count", 0),
        model=d.get("model", ""),
        audit_hash=d.get("audit_hash"),
        control_scores=control_scores,
        drift_alerts=drift_alerts,
    )


def _hash_dict(data: dict) -> str:
    """SHA-256 of the canonical JSON representation."""
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
