"""Tests for built-in compliance control frameworks."""
from __future__ import annotations

import pytest

from packages.core.frameworks import list_frameworks, load_framework


@pytest.mark.parametrize("framework_id", ["dora-2025", "aml-cdd-2024"])
def test_load_framework_from_json(framework_id: str):
    framework = load_framework(framework_id)
    assert framework.framework_id == framework_id
    assert framework.name
    assert framework.version
    assert framework.source_url
    assert framework.controls


def test_required_fields_present_for_each_control():
    for summary in list_frameworks():
        framework = load_framework(summary.framework_id)
        for control in framework.controls:
            assert control.control_id
            assert control.title
            assert control.description
            assert control.regulation_reference
            assert control.evidence_guidance
            assert control.category
            assert control.criticality in {"high", "medium", "low"}


def test_control_ids_are_unique_within_framework():
    for summary in list_frameworks():
        framework = load_framework(summary.framework_id)
        control_ids = [control.control_id for control in framework.controls]
        assert len(control_ids) == len(set(control_ids))


def test_load_framework_unknown_raises_value_error():
    with pytest.raises(ValueError, match="Unknown framework_id"):
        load_framework("nonexistent")
