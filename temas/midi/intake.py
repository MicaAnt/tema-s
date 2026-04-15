"""Two-MIDI intake helpers for TEMA-S."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .analysis import analyze_source
from .types import MidiSource, SourcePair, WarningRecord


def _build_source(source_id: str, midi_input: str | Path, metadata: dict[str, Any] | None = None) -> MidiSource:
    path = Path(midi_input)
    source = MidiSource(
        source_id=source_id,  # type: ignore[arg-type]
        path=path,
        original_name=path.name,
        metadata=dict(metadata or {}),
    )
    return analyze_source(source)


def load_two_sources(
    source_a: str | Path,
    source_b: str | Path,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> SourcePair:
    """Load and analyze two source MIDIs while preserving source identity."""

    analyzed_a = _build_source("source_a", source_a, metadata_a)
    analyzed_b = _build_source("source_b", source_b, metadata_b)
    _append_pair_warnings(analyzed_a, analyzed_b)
    return SourcePair(source_a=analyzed_a, source_b=analyzed_b)


def _append_pair_warnings(source_a: MidiSource, source_b: MidiSource) -> None:
    beats_a = int(source_a.metadata.get("segment_bars", 2)) * 4
    beats_b = int(source_b.metadata.get("segment_bars", 2)) * 4
    if beats_a == beats_b:
        return

    detail = (
        f"{source_a.original_name}: {beats_a} beats | "
        f"{source_b.original_name}: {beats_b} beats. "
        "This can destabilize morphing and projection."
    )
    source_a.warnings.append(
        WarningRecord(
            code="beat-count-mismatch",
            message="Source pair has different total beat counts.",
            detail=detail,
            stage="analysis",
            source_label=source_a.original_name,
        )
    )
    source_b.warnings.append(
        WarningRecord(
            code="beat-count-mismatch",
            message="Source pair has different total beat counts.",
            detail=detail,
            stage="analysis",
            source_label=source_b.original_name,
        )
    )
