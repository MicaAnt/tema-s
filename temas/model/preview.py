"""Preview artifact builders for morphing workbench results."""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO
import os
from pathlib import Path
from typing import Any

import numpy as np

from temas.midi.types import MidiSource
from temas.model.morphing import MorphResult

DEFAULT_SAMPLE_RATE = 22_050
DEFAULT_BPM = 80.0
PIANO_PROGRAM = 0
DEFAULT_SOUNDFONT_CANDIDATES = (
    "/usr/share/sounds/sf2/FluidR3_GM.sf2",
    "/usr/share/soundfonts/default.sf2",
    "/usr/share/soundfonts/FluidR3_GM.sf2",
)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/temas-matplotlib")

try:
    import matplotlib.pyplot as plt
except ImportError:  # pragma: no cover - environment dependent
    plt = None

try:
    import pretty_midi
except ImportError:  # pragma: no cover - environment dependent
    pretty_midi = None


@dataclass(slots=True)
class AudioPreviewArtifact:
    status: str
    sample_rate: int | None = None
    samples: Any | None = None
    format: str = "gradio-audio-tuple"
    detail: str | None = None
    sample_count: int = 0


@dataclass(slots=True)
class PianoRollPreviewArtifact:
    status: str
    figure: Any | None = None
    image_bytes: bytes | None = None
    detail: str | None = None
    note_count: int = 0
    dimensions: tuple[int, int] | None = None


@dataclass(slots=True)
class MorphPreviewArtifacts:
    result_id: str
    audio: AudioPreviewArtifact
    piano_roll: PianoRollPreviewArtifact
    summary_lines: list[str] = field(default_factory=list)


@dataclass(slots=True)
class SourcePreviewArtifacts:
    source_id: str
    original_name: str
    audio: AudioPreviewArtifact
    piano_roll: PianoRollPreviewArtifact
    midi_bytes: bytes | None = None
    summary_lines: list[str] = field(default_factory=list)


def build_preview_artifacts(result: MorphResult, *, include_audio: bool = False) -> MorphPreviewArtifacts:
    """Build UI-ready preview artifacts from a decoded morph result."""

    decoded = result.decoded_output
    symbolic_notes = list(decoded.payload.get("symbolic_notes", []))
    midi_obj = _pretty_midi_from_symbolic_notes(symbolic_notes)
    audio = _build_audio_preview(midi_obj, note_count=len(symbolic_notes)) if include_audio else _deferred_audio_preview()
    piano_roll = _build_piano_roll_preview(midi_obj, note_count=len(symbolic_notes))
    return MorphPreviewArtifacts(
        result_id=result.result_id,
        audio=audio,
        piano_roll=piano_roll,
        summary_lines=_build_summary_lines(result, audio, piano_roll, note_count=len(symbolic_notes)),
    )


def build_source_preview(source: MidiSource, *, include_audio: bool = False) -> SourcePreviewArtifacts:
    midi_obj = _load_source_pretty_midi(source.path)
    note_count = sum(len(inst.notes) for inst in midi_obj.instruments) if midi_obj is not None else 0
    audio = _build_audio_preview(midi_obj, note_count=note_count) if include_audio else _deferred_audio_preview()
    piano_roll = _build_piano_roll_preview(midi_obj, note_count=note_count, title=source.original_name)
    return SourcePreviewArtifacts(
        source_id=source.source_id,
        original_name=source.original_name,
        audio=audio,
        piano_roll=piano_roll,
        midi_bytes=_midi_to_bytes(midi_obj),
        summary_lines=[
            f"Source: {source.original_name}",
            f"Audio preview: {audio.status}",
            f"Piano roll: {piano_roll.status}",
            f"Warnings carried: {len(source.warnings)}",
        ],
    )


def build_audio_from_symbolic_notes(symbolic_notes: list[dict[str, Any]]) -> AudioPreviewArtifact:
    midi_obj = _pretty_midi_from_symbolic_notes(symbolic_notes)
    return _build_audio_preview(midi_obj, note_count=len(symbolic_notes))


def build_audio_from_source(source: MidiSource) -> AudioPreviewArtifact:
    midi_obj = _load_source_pretty_midi(source.path)
    note_count = sum(len(inst.notes) for inst in midi_obj.instruments) if midi_obj is not None else 0
    return _build_audio_preview(midi_obj, note_count=note_count)


def _pretty_midi_from_symbolic_notes(symbolic_notes: list[dict[str, Any]]) -> Any | None:
    if pretty_midi is None:
        return None

    bpm = _symbolic_notes_bpm(symbolic_notes)
    midi_obj = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    instrument = pretty_midi.Instrument(program=PIANO_PROGRAM, name="Morph Preview")
    for note in symbolic_notes:
        step_seconds = 60.0 / float(note.get("bpm", bpm)) / 4.0
        start = float(note.get("start_step", 0)) * step_seconds
        duration_steps = max(int(note.get("duration_steps", 1)), 1)
        end = start + (duration_steps * step_seconds)
        instrument.notes.append(
            pretty_midi.Note(
                velocity=int(note.get("velocity", 80)),
                pitch=int(note.get("pitch", 60)),
                start=start,
                end=end,
            )
        )
    midi_obj.instruments.append(instrument)
    return midi_obj


def _symbolic_notes_bpm(symbolic_notes: list[dict[str, Any]]) -> float:
    for note in symbolic_notes:
        try:
            bpm = float(note.get("bpm", DEFAULT_BPM))
        except (TypeError, ValueError):
            continue
        if bpm > 0:
            return bpm
    return DEFAULT_BPM


def _load_source_pretty_midi(path: Path) -> Any | None:
    if pretty_midi is None:
        return None
    try:
        return pretty_midi.PrettyMIDI(str(path))
    except Exception:
        return None


def _build_audio_preview(midi_obj: Any | None, *, note_count: int) -> AudioPreviewArtifact:
    if midi_obj is None:
        return AudioPreviewArtifact(
            status="unavailable",
            detail="pretty_midi is not available; audio preview metadata only.",
            sample_count=0,
        )

    try:
        samples, renderer_detail = _render_audio_samples(midi_obj, sample_rate=DEFAULT_SAMPLE_RATE)
    except Exception as exc:  # pragma: no cover - synth backend dependent
        return AudioPreviewArtifact(
            status="error",
            detail=f"Audio preview synthesis failed: {exc}",
            sample_count=0,
        )

    sample_count = int(getattr(samples, "shape", [len(samples)])[0]) if samples is not None else 0
    return AudioPreviewArtifact(
        status="ready",
        sample_rate=DEFAULT_SAMPLE_RATE,
        samples=samples,
        sample_count=sample_count,
        detail=f"{renderer_detail} for {note_count} symbolic notes.",
    )


def _deferred_audio_preview() -> AudioPreviewArtifact:
    return AudioPreviewArtifact(
        status="deferred",
        detail="Audio rendering is deferred until requested.",
        sample_count=0,
    )


def _build_piano_roll_preview(midi_obj: Any | None, *, note_count: int, title: str = "Morph Preview Piano Roll") -> PianoRollPreviewArtifact:
    if midi_obj is None or plt is None:
        missing = []
        if pretty_midi is None:
            missing.append("pretty_midi")
        if plt is None:
            missing.append("matplotlib")
        return PianoRollPreviewArtifact(
            status="unavailable",
            detail=f"{', '.join(missing)} not available; piano-roll metadata only.",
            note_count=note_count,
        )

    piano_roll = midi_obj.get_piano_roll(fs=32)
    figure, axis = plt.subplots(figsize=(8, 3))
    axis.imshow(piano_roll, aspect="auto", origin="lower", interpolation="nearest")
    axis.set_xlabel("Frames")
    axis.set_ylabel("MIDI pitch")
    axis.set_title(title)
    buffer = BytesIO()
    figure.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)
    return PianoRollPreviewArtifact(
        status="ready",
        figure=figure,
        image_bytes=buffer.getvalue(),
        note_count=note_count,
        dimensions=tuple(int(value) for value in piano_roll.shape),
        detail="Static piano-roll rendering generated from decoded symbolic notes.",
    )


def build_result_midi_bytes(result: MorphResult) -> bytes | None:
    midi_obj = _pretty_midi_from_symbolic_notes(list(result.decoded_output.payload.get("symbolic_notes", [])))
    return _midi_to_bytes(midi_obj)


def build_symbolic_midi_bytes(symbolic_notes: list[dict[str, Any]]) -> bytes | None:
    midi_obj = _pretty_midi_from_symbolic_notes(symbolic_notes)
    return _midi_to_bytes(midi_obj)


def write_symbolic_midi_file(symbolic_notes: list[dict[str, Any]], destination: str | Path) -> Path | None:
    payload = build_symbolic_midi_bytes(symbolic_notes)
    if payload is None:
        return None
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


def _midi_to_bytes(midi_obj: Any | None) -> bytes | None:
    if midi_obj is None:
        return None
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile(suffix=".mid") as handle:
        midi_obj.write(handle.name)
        handle.seek(0)
        return handle.read()


def write_result_midi_file(result: MorphResult, destination: str | Path) -> Path | None:
    payload = build_result_midi_bytes(result)
    if payload is None:
        return None
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


def _build_summary_lines(
    result: MorphResult,
    audio: AudioPreviewArtifact,
    piano_roll: PianoRollPreviewArtifact,
    *,
    note_count: int,
) -> list[str]:
    return [
        f"Result: {result.result_id}",
        f"Interpolation: {result.interpolation_position:.3f}",
        f"Symbolic notes: {note_count}",
        f"Audio preview: {audio.status}",
        f"Piano roll: {piano_roll.status}",
    ]


def _synthesize_piano_like_audio(midi_obj: Any, *, sample_rate: int) -> np.ndarray:
    end_time = 0.0
    notes = []
    for instrument in midi_obj.instruments:
        for note in instrument.notes:
            notes.append(note)
            end_time = max(end_time, float(note.end))
    if not notes or end_time <= 0.0:
        return np.zeros(1, dtype=np.float32)

    total_samples = max(1, int(end_time * sample_rate) + 1)
    audio = np.zeros(total_samples, dtype=np.float32)
    for note in notes:
        start_idx = max(0, int(float(note.start) * sample_rate))
        end_idx = min(total_samples, max(start_idx + 1, int(float(note.end) * sample_rate)))
        note_audio = _render_piano_note(note.pitch, note.velocity, end_idx - start_idx, sample_rate)
        audio[start_idx:end_idx] += note_audio[: end_idx - start_idx]
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 0:
        audio = audio / peak * 0.85
    return audio.astype(np.float32)


def _render_audio_samples(midi_obj: Any, *, sample_rate: int) -> tuple[np.ndarray, str]:
    soundfont_path = _find_soundfont_path()
    if soundfont_path is not None and hasattr(midi_obj, "fluidsynth"):
        try:
            samples = midi_obj.fluidsynth(fs=sample_rate, sf2_path=str(soundfont_path))
            return np.asarray(samples, dtype=np.float32), f"SoundFont piano/GM preview via {soundfont_path}"
        except Exception:
            pass
    return _synthesize_piano_like_audio(midi_obj, sample_rate=sample_rate), "Lightweight piano-like synthesized preview (not a sampled piano)"


def _find_soundfont_path() -> Path | None:
    configured = os.environ.get("TEMA_S_SOUNDFONT")
    candidates = [configured] if configured else []
    candidates.extend(DEFAULT_SOUNDFONT_CANDIDATES)
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate)
        if path.exists():
            return path
    return None


def _render_piano_note(pitch: int, velocity: int, sample_count: int, sample_rate: int) -> np.ndarray:
    t = np.arange(sample_count, dtype=np.float32) / float(sample_rate)
    frequency = 440.0 * (2.0 ** ((int(pitch) - 69) / 12.0))
    amplitude = max(0.05, min(1.0, int(velocity) / 127.0))
    envelope = (1.0 - np.exp(-40.0 * t)) * np.exp(-3.2 * t)
    shimmer = 0.55 * np.sin(2.0 * np.pi * frequency * t)
    upper_2 = 0.22 * np.sin(2.0 * np.pi * frequency * 2.0 * t + 0.1)
    upper_3 = 0.12 * np.sin(2.0 * np.pi * frequency * 3.0 * t + 0.2)
    upper_4 = 0.05 * np.sin(2.0 * np.pi * frequency * 4.0 * t + 0.3)
    hammer = 0.03 * np.sin(2.0 * np.pi * frequency * 6.8 * t) * np.exp(-18.0 * t)
    return (amplitude * envelope * (shimmer + upper_2 + upper_3 + upper_4 + hammer)).astype(np.float32)
