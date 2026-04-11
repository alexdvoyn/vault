"""Compliance control framework data structures."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Control:
    control_id: str
    title: str
    description: str
    regulation_reference: str
    evidence_guidance: str
    category: str
    criticality: Literal["high", "medium", "low"]


@dataclass(frozen=True)
class ControlFramework:
    framework_id: str
    name: str
    version: str
    source_url: str
    controls: list[Control]


@dataclass(frozen=True)
class FrameworkSummary:
    framework_id: str
    name: str
    version: str
    control_count: int
