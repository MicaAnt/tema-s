"""Warning-aware MIDI analysis helpers for TEMA-S Phase 1."""

from __future__ import annotations

from pathlib import Path

from .types import ApproximationNote, MidiSource, WarningRecord

DEFAULT_SEGMENT_BARS = 2
DEFAULT_TRAINED_METERS = {"2/4", "4/4"}
DEFAULT_GRID = "1/16"


def _warn(code: str, message: str, stage: str, detail: str | None = None) -> WarningRecord:
    return WarningRecord(code=code, message=message, stage=stage, detail=detail)


def analyze_source(source: MidiSource) -> MidiSource:
    path = source.path
    metadata = dict(source.metadata)
    warnings = list(source.warnings)
    approximations = list(source.approximations)

    metadata.setdefault("meter", "unknown")
    metadata.setdefault("quantization", DEFAULT_GRID)
    metadata.setdefault("segment_bars", DEFAULT_SEGMENT_BARS)

    if path.suffix.lower() not in {".mid", ".midi"}:
        warnings.append(
            _warn(
                "file-extension",
                "Input does not use a standard MIDI extension.",
                "upload",
                f"Expected .mid or .midi, got {path.suffix or 'no extension'}.",
            )
        )

    if not path.exists():
        warnings.append(
            _warn(
                "missing-file",
                "File was provided but is not available on disk.",
                "upload",
                str(path),
            )
        )
        approximations.append(
            ApproximationNote(
                code="analysis-limited",
                message="Deep analysis is approximate because the file could not be opened.",
                detail="Upload succeeded conceptually, but local file inspection could not continue.",
            )
        )
    else:
        size = path.stat().st_size
        metadata["file_size_bytes"] = size
        if size == 0:
            warnings.append(
                _warn(
                    "empty-file",
                    "File is empty or unreadable as musical material.",
                    "upload",
                    str(path),
                )
            )

    meter = str(metadata.get("meter", "unknown"))
    if meter not in DEFAULT_TRAINED_METERS:
        warnings.append(
            _warn(
                "meter-mismatch",
                "Meter differs from the model's training setup. Results may be approximate.",
                "analysis",
                f"Observed meter: {meter}. Expected one of {sorted(DEFAULT_TRAINED_METERS)}.",
            )
        )

    quantization = str(metadata.get("quantization", DEFAULT_GRID))
    if quantization != DEFAULT_GRID:
        warnings.append(
            _warn(
                "quantization-adjustment",
                "Input will be quantized to semiquaver resolution.",
                "analysis",
                f"Observed quantization: {quantization}. Target grid: {DEFAULT_GRID}.",
            )
        )

    segment_bars = int(metadata.get("segment_bars", DEFAULT_SEGMENT_BARS))
    if segment_bars > DEFAULT_SEGMENT_BARS:
        warnings.append(
            _warn(
                "segment-length",
                "This file exceeds the native segment length. Chunked reconstruction will be used.",
                "analysis",
                f"Observed bars: {segment_bars}. Native expectation: {DEFAULT_SEGMENT_BARS} bars.",
            )
        )
        approximations.append(
            ApproximationNote(
                code="chunked-reconstruction",
                message="Long-form material will use chunking/concatenation in later phases.",
                detail=f"Observed {segment_bars} bars against a {DEFAULT_SEGMENT_BARS}-bar native scope.",
            )
        )

    source.metadata = metadata
    source.warnings = warnings
    source.approximations = approximations
    return source
