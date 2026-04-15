"""MIDI-to-model feature preparation for TEMA-S."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pretty_midi

from temas.midi.types import ApproximationNote, MidiSource, WarningRecord


DEFAULT_SUBDIVISIONS = 4
DEFAULT_BEATS_PER_BAR = 4
DEFAULT_SEGMENT_BARS = 2
DEFAULT_BEAT_COUNT = DEFAULT_SEGMENT_BARS * DEFAULT_BEATS_PER_BAR
NOTE_TO_PC = {
    "C": 0,
    "C#": 1,
    "DB": 1,
    "D": 2,
    "D#": 3,
    "EB": 3,
    "E": 4,
    "F": 5,
    "F#": 6,
    "GB": 6,
    "G": 7,
    "G#": 8,
    "AB": 8,
    "A": 9,
    "A#": 10,
    "BB": 10,
    "B": 11,
}


@dataclass(slots=True)
class ModelInputFeatures:
    source_id: str
    source_path: Path
    quantized_notes: np.ndarray
    piano_roll: np.ndarray
    chord_features: np.ndarray
    beat_table: np.ndarray
    beat_times: np.ndarray
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def payload(self) -> dict[str, Any]:
        return {
            "quantized_notes_shape": tuple(int(v) for v in self.quantized_notes.shape),
            "piano_roll_shape": tuple(int(v) for v in self.piano_roll.shape),
            "chord_features_shape": tuple(int(v) for v in self.chord_features.shape),
            "beat_table_shape": tuple(int(v) for v in self.beat_table.shape),
            "metadata": dict(self.metadata),
        }


def prepare_model_inputs(source: MidiSource) -> ModelInputFeatures:
    metadata = dict(source.metadata)
    warnings = list(source.warnings)
    approximations = list(source.approximations)

    beat_count = int(metadata.get("segment_bars", DEFAULT_SEGMENT_BARS)) * DEFAULT_BEATS_PER_BAR
    midi_obj = pretty_midi.PrettyMIDI(str(source.path))
    beat_times = _build_beat_times(midi_obj, beat_count=beat_count)
    source_bpm = _estimate_source_bpm(midi_obj, beat_times)
    quantized_notes = _quantize_notes(midi_obj, beat_times, subdivisions=DEFAULT_SUBDIVISIONS)
    piano_roll = build_texture_piano_roll(quantized_notes, beat_count=beat_count, subdivisions=DEFAULT_SUBDIVISIONS)
    harmony_roots = parse_harmony_metadata(metadata, beat_count=beat_count)
    chord_features = build_harmony_features(quantized_notes, beat_count=beat_count, harmony_roots=harmony_roots)
    beat_table = build_beat_table(beat_count)

    if harmony_roots is None:
        approximations.append(
            ApproximationNote(
                code="heuristic-harmony-derivation",
                message="Chord/root features are derived heuristically from the MIDI note content.",
                detail="This Phase 2 path does not yet depend on external chord annotations or CSV metadata.",
            )
        )
    else:
        approximations.append(
            ApproximationNote(
                code="metadata-harmony-override",
                message="Root harmony is guided by metadata provided with the source.",
                detail="Root one-hot comes from supplied harmony labels; chroma and bass still reflect MIDI note content.",
            )
        )

    metadata.update(
        {
            "prepared_beat_count": beat_count,
            "prepared_subdivisions": DEFAULT_SUBDIVISIONS,
            "source_bpm": source_bpm,
            "feature_source": "temas.model.features",
            "harmony_source": "metadata" if harmony_roots is not None else "heuristic",
        }
    )
    return ModelInputFeatures(
        source_id=source.source_id,
        source_path=source.path,
        quantized_notes=quantized_notes.astype(np.int32),
        piano_roll=piano_roll.astype(np.float32),
        chord_features=chord_features.astype(np.float32),
        beat_table=beat_table.astype(np.int32),
        beat_times=beat_times.astype(np.float64),
        warnings=warnings,
        approximations=approximations,
        metadata=metadata,
    )


def build_beat_table(beat_count: int) -> np.ndarray:
    table: list[list[int]] = []
    for i in range(beat_count):
        beat_2 = i // 2
        bar_2 = beat_2 // 4
        beat_4 = i % 4
        bar_4 = i // 4
        table.append([i % 2, beat_2, 2, beat_4, bar_4, 4])
    return np.asarray(table, dtype=np.int32)


def build_texture_piano_roll(
    quantized_notes: np.ndarray,
    *,
    beat_count: int,
    subdivisions: int = DEFAULT_SUBDIVISIONS,
    pitch_count: int = 128,
) -> np.ndarray:
    piano_roll = np.zeros((beat_count * subdivisions, pitch_count), dtype=np.int32)
    if quantized_notes.size == 0:
        return piano_roll
    beats = quantized_notes[:, 0].astype(int) - 1
    subs = quantized_notes[:, 1].astype(int)
    pitches = quantized_notes[:, 6].astype(int)
    rows = beats * subdivisions + subs
    valid = (0 <= rows) & (rows < piano_roll.shape[0]) & (0 <= pitches) & (pitches < pitch_count)
    piano_roll[rows[valid], pitches[valid]] = 1
    return piano_roll


def build_harmony_features(
    quantized_notes: np.ndarray,
    *,
    beat_count: int,
    harmony_roots: list[int] | None = None,
) -> np.ndarray:
    """Derive an (n_beats, 36) harmony matrix directly from quantized note content."""

    harmony = np.zeros((beat_count, 36), dtype=np.int32)
    if quantized_notes.size == 0 and harmony_roots is None:
        return harmony

    if quantized_notes.size == 0:
        beat_on = np.asarray([], dtype=float)
        beat_off = np.asarray([], dtype=float)
        pitches = np.asarray([], dtype=int)
    else:
        beat_on = quantized_notes[:, 0] + quantized_notes[:, 1] / np.maximum(quantized_notes[:, 2], 1)
        beat_off = quantized_notes[:, 3] + quantized_notes[:, 4] / np.maximum(quantized_notes[:, 5], 1)
        pitches = quantized_notes[:, 6].astype(int)

    for beat in range(1, beat_count + 1):
        active = (beat_on < beat + 1) & (beat_off > beat)
        active_pitches = pitches[active]
        root_pc = harmony_roots[beat - 1] if harmony_roots is not None else None

        if active_pitches.size == 0 and root_pc is None:
            continue

        if active_pitches.size == 0:
            pitch_classes = np.asarray([], dtype=int)
            if root_pc is None:
                continue
            bass_pc = root_pc
        else:
            pitch_classes = active_pitches % 12
            if root_pc is None:
                root_pc = _choose_root_pc(pitch_classes)
            bass_pc = int(active_pitches.min() % 12)
        rel_bass = (bass_pc - int(root_pc)) % 12

        idx = beat - 1
        harmony[idx, int(root_pc)] = 1
        if pitch_classes.size:
            harmony[idx, 12 + np.unique(pitch_classes)] = 1
        harmony[idx, 24 + rel_bass] = 1
    return harmony


def parse_harmony_metadata(metadata: dict[str, Any], *, beat_count: int) -> list[int] | None:
    raw = metadata.get("harmony")
    if raw is None:
        raw = metadata.get("chord_progression")
    if raw is None:
        return None

    labels: list[str]
    if isinstance(raw, str):
        cleaned = raw.replace("|", ",").replace("\n", ",")
        labels = [item.strip() for item in cleaned.split(",") if item.strip()]
    elif isinstance(raw, (list, tuple)):
        labels = [str(item).strip() for item in raw if str(item).strip()]
    else:
        raise ValueError("Harmony metadata must be a string, list, or tuple.")

    if not labels:
        return None
    if len(labels) != beat_count:
        raise ValueError(f"Harmony metadata length mismatch: expected {beat_count} labels, got {len(labels)}.")
    return [_chord_label_to_pc(label) for label in labels]


def _chord_label_to_pc(label: str) -> int:
    token = label.strip().upper()
    if len(token) >= 2 and token[1] in {"#", "B"}:
        root = token[:2]
    else:
        root = token[:1]
    if root not in NOTE_TO_PC:
        raise ValueError(f"Unsupported harmony label: {label}")
    return NOTE_TO_PC[root]


def _choose_root_pc(pitch_classes: np.ndarray) -> int:
    counts = np.bincount(pitch_classes, minlength=12)
    return int(counts.argmax())


def _build_beat_times(midi_obj: pretty_midi.PrettyMIDI, *, beat_count: int) -> np.ndarray:
    onsets = midi_obj.get_onsets()
    first_onset = float(onsets[0]) if len(onsets) else 0.0
    beats = np.asarray(midi_obj.get_beats(first_onset), dtype=float)
    if beats.size == 0:
        beats = np.arange(0, beat_count + 1, dtype=float)
    interval = _estimate_beat_interval(beats, midi_obj)
    while beats.size < beat_count + 1:
        next_value = beats[-1] + interval if beats.size else float(len(beats)) * interval
        beats = np.append(beats, next_value)
    return beats[: beat_count + 1]


def _estimate_beat_interval(beats: np.ndarray, midi_obj: pretty_midi.PrettyMIDI) -> float:
    if beats.size >= 2:
        diffs = np.diff(beats)
        positive = diffs[diffs > 0]
        if positive.size:
            return float(np.median(positive))
    tempo_times, tempi = midi_obj.get_tempo_changes()
    if tempi.size:
        return float(60.0 / tempi[0])
    return 0.5


def _estimate_source_bpm(midi_obj: pretty_midi.PrettyMIDI, beat_times: np.ndarray) -> float:
    tempo_times, tempi = midi_obj.get_tempo_changes()
    if tempi.size:
        return float(tempi[0])
    if beat_times.size >= 2:
        positive = np.diff(beat_times)
        positive = positive[positive > 0]
        if positive.size:
            return float(60.0 / np.median(positive))
    return 80.0


def _quantize_notes(
    midi_obj: pretty_midi.PrettyMIDI,
    beat_times: np.ndarray,
    *,
    subdivisions: int,
) -> np.ndarray:
    notes = [note for inst in midi_obj.instruments for note in inst.notes]
    notes.sort(key=lambda note: (note.start, note.pitch, note.end))
    if not notes:
        return np.empty((0, 8), dtype=np.int32)

    rows: list[list[int]] = []
    for note in notes:
        start_beat, start_sub = _quantize_time_value(note.start, beat_times, subdivisions=subdivisions)
        end_beat, end_sub = _quantize_time_value(note.end, beat_times, subdivisions=subdivisions)
        if (end_beat, end_sub) <= (start_beat, start_sub):
            end_beat, end_sub = _advance_step(start_beat, start_sub, subdivisions=subdivisions)
        rows.append([start_beat, start_sub, subdivisions, end_beat, end_sub, subdivisions, note.pitch, note.velocity])
    return np.asarray(rows, dtype=np.int32)


def _quantize_time_value(value: float, beat_times: np.ndarray, *, subdivisions: int) -> tuple[int, int]:
    if value <= beat_times[0]:
        return 1, 0

    for idx in range(len(beat_times) - 1):
        start = beat_times[idx]
        end = beat_times[idx + 1]
        if value <= end or idx == len(beat_times) - 2:
            step = (end - start) / subdivisions if end > start else 1.0 / subdivisions
            offset = value - start
            sub = int(np.clip(round(offset / step), 0, subdivisions))
            if sub == subdivisions:
                return idx + 2, 0
            return idx + 1, sub
    return len(beat_times) - 1, subdivisions - 1


def _advance_step(beat: int, sub: int, *, subdivisions: int) -> tuple[int, int]:
    if sub + 1 < subdivisions:
        return beat, sub + 1
    return beat + 1, 0
