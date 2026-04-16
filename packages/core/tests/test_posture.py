"""Unit tests for packages/core/posture.py – data models, persistence, drift."""
from __future__ import annotations

from packages.core.posture import (
    DriftAlert,
    FreshnessRule,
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


# ---------------------------------------------------------------------------
# Data model helpers
# ---------------------------------------------------------------------------


def _make_score(
    control_id: str = "CTRL-1",
    status: str = "compliant",
    score: float = 1.0,
    **kwargs,
) -> PostureScore:
    defaults = dict(
        framework_id="test-fw",
        control_id=control_id,
        matter_id="m1",
        score=score,
        status=status,
        assessed_at=utc_rfc3339(),
    )
    defaults.update(kwargs)
    return PostureScore(**defaults)


def _make_snapshot(
    scores: list[PostureScore] | None = None,
    **kwargs,
) -> PostureSnapshot:
    scores = scores or []
    defaults = dict(
        snapshot_id="snap-1",
        framework_id="test-fw",
        matter_id="m1",
        captured_at=utc_rfc3339(),
        overall_score=compute_overall_score(scores),
        overall_status=derive_overall_status(scores),
        control_scores=scores,
        total_controls=len(scores),
    )
    defaults.update(kwargs)
    return PostureSnapshot(**defaults)


# ---------------------------------------------------------------------------
# Tests – score computation
# ---------------------------------------------------------------------------


def test_compute_overall_score_all_compliant():
    scores = [_make_score(score=1.0) for _ in range(5)]
    assert compute_overall_score(scores) == 1.0


def test_compute_overall_score_mixed():
    scores = [_make_score(score=1.0), _make_score(score=0.5), _make_score(score=0.0)]
    assert compute_overall_score(scores) == 0.5


def test_compute_overall_score_empty():
    assert compute_overall_score([]) == 0.0


def test_derive_overall_status_all_compliant():
    scores = [_make_score(status="compliant") for _ in range(3)]
    assert derive_overall_status(scores) == "compliant"


def test_derive_overall_status_with_gap():
    scores = [_make_score(status="compliant"), _make_score(status="gap")]
    assert derive_overall_status(scores) == "gap"


def test_derive_overall_status_with_partial():
    scores = [_make_score(status="compliant"), _make_score(status="partial")]
    assert derive_overall_status(scores) == "partial"


def test_derive_overall_status_empty():
    assert derive_overall_status([]) == "not_assessed"


# ---------------------------------------------------------------------------
# Tests – status mapping
# ---------------------------------------------------------------------------


def test_status_to_score():
    assert status_to_score("compliant") == 1.0
    assert status_to_score("partial") == 0.5
    assert status_to_score("non_compliant") == 0.0
    assert status_to_score("insufficient_evidence") == 0.0
    assert status_to_score("unknown") == 0.0


def test_map_evidence_status():
    assert map_evidence_status("compliant") == "compliant"
    assert map_evidence_status("partial") == "partial"
    assert map_evidence_status("non_compliant") == "gap"
    assert map_evidence_status("insufficient_evidence") == "gap"
    assert map_evidence_status("unknown") == "not_assessed"


# ---------------------------------------------------------------------------
# Tests – drift detection
# ---------------------------------------------------------------------------


def test_detect_drift_no_previous():
    current = _make_snapshot(scores=[_make_score()])
    alerts = detect_drift(None, current)
    assert alerts == []


def test_detect_drift_score_decrease():
    prev_scores = [_make_score(control_id="C1", status="compliant", score=1.0)]
    curr_scores = [_make_score(control_id="C1", status="partial", score=0.5)]
    prev = _make_snapshot(scores=prev_scores, snapshot_id="s1")
    curr = _make_snapshot(scores=curr_scores, snapshot_id="s2")

    alerts = detect_drift(prev, curr)
    assert len(alerts) == 1
    assert alerts[0].control_id == "C1"
    assert alerts[0].previous_score == 1.0
    assert alerts[0].current_score == 0.5
    assert alerts[0].drift_type == "status_degraded"


def test_detect_drift_new_gap():
    prev_scores = [_make_score(control_id="C1", status="partial", score=0.5)]
    curr_scores = [_make_score(control_id="C1", status="gap", score=0.0)]
    prev = _make_snapshot(scores=prev_scores, snapshot_id="s1")
    curr = _make_snapshot(scores=curr_scores, snapshot_id="s2")

    alerts = detect_drift(prev, curr)
    assert len(alerts) == 1
    assert alerts[0].drift_type == "new_gap"


def test_detect_drift_no_change():
    scores = [_make_score(control_id="C1", status="compliant", score=1.0)]
    prev = _make_snapshot(scores=scores, snapshot_id="s1")
    curr = _make_snapshot(scores=scores, snapshot_id="s2")
    alerts = detect_drift(prev, curr)
    assert len(alerts) == 0


def test_detect_drift_improvement_no_alert():
    prev_scores = [_make_score(control_id="C1", status="gap", score=0.0)]
    curr_scores = [_make_score(control_id="C1", status="compliant", score=1.0)]
    prev = _make_snapshot(scores=prev_scores, snapshot_id="s1")
    curr = _make_snapshot(scores=curr_scores, snapshot_id="s2")
    alerts = detect_drift(prev, curr)
    assert len(alerts) == 0  # improvements don't generate alerts


# ---------------------------------------------------------------------------
# Tests – PostureStore persistence
# ---------------------------------------------------------------------------


def test_posture_store_save_and_retrieve(tmp_path):
    store = PostureStore(tmp_path / "posture")
    scores = [_make_score(control_id="C1"), _make_score(control_id="C2")]
    snap = _make_snapshot(scores=scores, snapshot_id="snap-abc")
    store.save_snapshot(snap)

    retrieved = store.get_snapshot("snap-abc")
    assert retrieved is not None
    assert retrieved.snapshot_id == "snap-abc"
    assert len(retrieved.control_scores) == 2


def test_posture_store_list_snapshots(tmp_path):
    store = PostureStore(tmp_path / "posture")

    snap1 = _make_snapshot(snapshot_id="s1", captured_at="2025-01-01T00:00:00.000Z")
    snap2 = _make_snapshot(snapshot_id="s2", captured_at="2025-06-01T00:00:00.000Z")
    store.save_snapshot(snap1)
    store.save_snapshot(snap2)

    history = store.list_snapshots("m1", "test-fw")
    assert len(history) == 2
    assert history[0].snapshot_id == "s2"  # newest first
    assert history[1].snapshot_id == "s1"


def test_posture_store_get_latest(tmp_path):
    store = PostureStore(tmp_path / "posture")
    snap1 = _make_snapshot(snapshot_id="s1", captured_at="2025-01-01T00:00:00.000Z")
    snap2 = _make_snapshot(snapshot_id="s2", captured_at="2025-06-01T00:00:00.000Z")
    store.save_snapshot(snap1)
    store.save_snapshot(snap2)

    latest = store.get_latest_snapshot("m1", "test-fw")
    assert latest is not None
    assert latest.snapshot_id == "s2"


def test_posture_store_returns_none_for_missing(tmp_path):
    store = PostureStore(tmp_path / "posture")
    assert store.get_snapshot("nonexistent") is None
    assert store.get_latest_snapshot("m1", "test-fw") is None


def test_posture_store_scopes_by_matter(tmp_path):
    store = PostureStore(tmp_path / "posture")
    snap_m1 = _make_snapshot(snapshot_id="s1", matter_id="m1")
    snap_m2 = _make_snapshot(snapshot_id="s2", matter_id="m2")
    store.save_snapshot(snap_m1)
    store.save_snapshot(snap_m2)

    assert len(store.list_snapshots("m1")) == 1
    assert len(store.list_snapshots("m2")) == 1
    assert store.list_snapshots("m1")[0].snapshot_id == "s1"


# ---------------------------------------------------------------------------
# Tests – Freshness rules
# ---------------------------------------------------------------------------


def test_freshness_rules_default(tmp_path):
    store = PostureStore(tmp_path / "posture")
    rules = store.load_rules()
    assert len(rules) >= 4
    assert any(r.evidence_type == "penetration_test" for r in rules)


def test_freshness_rules_add_and_load(tmp_path):
    store = PostureStore(tmp_path / "posture")
    new_rule = FreshnessRule(
        evidence_type="soc2_report",
        max_age_days=365,
        framework_id="*",
    )
    rules = store.add_rule(new_rule)
    assert any(r.evidence_type == "soc2_report" for r in rules)

    reloaded = store.load_rules()
    assert any(r.evidence_type == "soc2_report" for r in reloaded)


# ---------------------------------------------------------------------------
# Tests – utc_rfc3339
# ---------------------------------------------------------------------------


def test_utc_rfc3339_format():
    ts = utc_rfc3339()
    assert ts.endswith("Z")
    assert "T" in ts
