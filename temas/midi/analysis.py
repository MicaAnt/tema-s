"""Warning-aware MIDI analysis helpers for TEMA-S Phase 1."""

from __future__ import annotations

from pathlib import Path
import warnings

import numpy as np
import pretty_midi

from .types import ApproximationNote, MidiSource, WarningRecord

DEFAULT_SEGMENT_BARS = 2
DEFAULT_TRAINED_METERS = {"2/4", "4/4"}
UNKNOWN_METER_VALUES = {"", "unknown", "none", "null", "n/a"}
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
                "Path does not use a standard MIDI extension.",
                "upload",
                f"TEMA-S will still inspect the file content if possible. Observed suffix: {path.suffix or 'no extension'}.",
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
        else:
            _append_content_warnings(path, metadata, warnings)

    meter = str(metadata.get("meter", "unknown")).strip()
    normalized_meter = meter.lower()
    if normalized_meter in UNKNOWN_METER_VALUES:
        warnings.append(
            _warn(
                "meter-unknown",
                "Meter could not be inferred from the MIDI metadata.",
                "analysis",
                "This is not treated as a meter incompatibility. Add meter metadata if you need explicit meter validation.",
            )
        )
    elif meter not in DEFAULT_TRAINED_METERS:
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
    for warning in warnings:
        if warning.source_label is None:
            warning.source_label = source.original_name
    source.warnings = warnings
    source.approximations = approximations
    return source


def _append_content_warnings(path: Path, metadata: dict[str, object], warnings_list: list[WarningRecord]) -> None:
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", RuntimeWarning)
            midi_obj = pretty_midi.PrettyMIDI(str(path))
    except Exception as exc:
        warnings_list.append(
            _warn(
                "midi-parse-failed",
                "File could not be parsed cleanly as MIDI content.",
                "analysis",
                str(exc),
            )
        )
        return

    metadata["instrument_count"] = len(midi_obj.instruments)
    metadata["note_count"] = sum(len(inst.notes) for inst in midi_obj.instruments)

    for caught_warning in caught:
        text = str(caught_warning.message)
        if "Tempo, Key or Time signature change events found on non-zero tracks" in text:
            warnings_list.append(
                _warn(
                    "midi-structure",
                    "MIDI metadata events are stored in non-standard tracks.",
                    "analysis",
                    "Tempo, key, or meter interpretation may be approximate.",
                )
            )

    if _has_tuplet_like_timing(midi_obj):
        warnings_list.append(
            _warn(
                "tuplet-grid-mismatch",
                "Tuplet-like timing was detected against the current semiquaver grid.",
                "analysis",
                "At least one onset or release fits a triplet grid better than a 1/16 grid.",
            )
        )


def _has_tuplet_like_timing(midi_obj: pretty_midi.PrettyMIDI) -> bool:
    notes = [note for inst in midi_obj.instruments for note in inst.notes]
    if not notes:
        return False

    beat_times = _build_beat_times(midi_obj)
    if beat_times.size < 2:
        return False

    for note in notes:
        if _time_prefers_triplet_grid(note.start, beat_times) or _time_prefers_triplet_grid(note.end, beat_times):
            return True
    return False


def _build_beat_times(midi_obj: pretty_midi.PrettyMIDI) -> np.ndarray:
    onsets = midi_obj.get_onsets()
    first_onset = float(onsets[0]) if len(onsets) else 0.0
    beats = np.asarray(midi_obj.get_beats(first_onset), dtype=float)
    if beats.size == 0:
        beats = np.asarray([0.0, 0.5], dtype=float)
    if beats.size == 1:
        beats = np.append(beats, beats[0] + _estimate_beat_interval(beats, midi_obj))
    return beats


def _estimate_beat_interval(beats: np.ndarray, midi_obj: pretty_midi.PrettyMIDI) -> float:
    if beats.size >= 2:
        diffs = np.diff(beats)
        positive = diffs[diffs > 0]
        if positive.size:
            return float(np.median(positive))
    _, tempi = midi_obj.get_tempo_changes()
    if tempi.size:
        return float(60.0 / tempi[0])
    return 0.5


def _time_prefers_triplet_grid(value: float, beat_times: np.ndarray) -> bool:
    beat_index = int(np.searchsorted(beat_times, value, side="right") - 1)
    beat_index = max(0, min(beat_index, len(beat_times) - 2))
    start = float(beat_times[beat_index])
    end = float(beat_times[beat_index + 1])
    if end <= start:
        return False
    interval = end - start
    phase = (value - start) / interval
    if phase <= 1e-6 or phase >= 1.0 - 1e-6:
        return False

    sixteenth_positions = np.asarray([0.0, 0.25, 0.5, 0.75, 1.0], dtype=float)
    triplet_positions = np.asarray([0.0, 1 / 3, 2 / 3, 1.0], dtype=float)
    distance_to_sixteenth = float(np.min(np.abs(sixteenth_positions - phase)))
    distance_to_triplet = float(np.min(np.abs(triplet_positions - phase)))
    return distance_to_triplet < 0.04 and distance_to_sixteenth > 0.06
