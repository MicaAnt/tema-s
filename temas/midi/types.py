"""Shared typed structures for MIDI intake and warning-aware preprocessing."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

SourceId = Literal["source_a", "source_b"]


@dataclass(slots=True)
class WarningRecord:
    code: str
    message: str
    severity: Literal["info", "warning"] = "warning"
    detail: str | None = None
    stage: Literal["upload", "analysis"] = "upload"
    source_label: str | None = None


@dataclass(slots=True)
class ApproximationNote:
    code: str
    message: str
    detail: str | None = None


@dataclass(slots=True)
class MidiSource:
    source_id: SourceId
    path: Path
    original_name: str
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class SourcePair:
    source_a: MidiSource
    source_b: MidiSource


@dataclass(slots=True)
class EncodeResult:
    source_id: SourceId
    payload: dict[str, Any]
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)


@dataclass(slots=True)
class DecodeResult:
    source_id: SourceId
    payload: dict[str, Any]
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)
