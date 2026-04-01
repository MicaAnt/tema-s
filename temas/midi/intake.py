"""Two-MIDI intake helpers for TEMA-S."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .analysis import analyze_source
from .types import MidiSource, SourcePair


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
    return SourcePair(source_a=analyzed_a, source_b=analyzed_b)
