"""Lightweight UI-facing structures for Phase 1."""

from __future__ import annotations

from dataclasses import dataclass, field

from temas.midi.types import DecodeResult, SourcePair, WarningRecord


@dataclass(slots=True)
class SourceSummary:
    source_id: str
    original_name: str
    warning_count: int
    approximation_count: int


@dataclass(slots=True)
class InspectionSummary:
    source_id: str
    title: str
    lines: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PhaseOneSession:
    pair: SourcePair
    decoded_results: list[DecodeResult]
    warnings: list[WarningRecord]
    credits_text: str
