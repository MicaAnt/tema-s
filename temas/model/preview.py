"""Preview artifact builders for morphing workbench results."""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO
from typing import Any

from temas.model.morphing import MorphResult

DEFAULT_SAMPLE_RATE = 44_100
DEFAULT_STEPS_PER_SECOND = 8.0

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


def build_preview_artifacts(result: MorphResult) -> MorphPreviewArtifacts:
    """Build UI-ready preview artifacts from a decoded morph result."""

    decoded = result.decoded_output
    symbolic_notes = list(decoded.payload.get("symbolic_notes", []))
    midi_obj = _pretty_midi_from_symbolic_notes(symbolic_notes)
    audio = _build_audio_preview(midi_obj, note_count=len(symbolic_notes))
    piano_roll = _build_piano_roll_preview(midi_obj, note_count=len(symbolic_notes))
    return MorphPreviewArtifacts(
        result_id=result.result_id,
        audio=audio,
        piano_roll=piano_roll,
        summary_lines=_build_summary_lines(result, audio, piano_roll, note_count=len(symbolic_notes)),
    )


def _pretty_midi_from_symbolic_notes(symbolic_notes: list[dict[str, Any]]) -> Any | None:
    if pretty_midi is None:
        return None

    midi_obj = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(program=0, name="Morph Preview")
    for note in symbolic_notes:
        start = float(note.get("start_step", 0)) / DEFAULT_STEPS_PER_SECOND
        duration_steps = max(int(note.get("duration_steps", 1)), 1)
        end = start + (duration_steps / DEFAULT_STEPS_PER_SECOND)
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


def _build_audio_preview(midi_obj: Any | None, *, note_count: int) -> AudioPreviewArtifact:
    if midi_obj is None:
        return AudioPreviewArtifact(
            status="unavailable",
            detail="pretty_midi is not available; audio preview metadata only.",
            sample_count=0,
        )

    try:
        samples = midi_obj.synthesize(fs=DEFAULT_SAMPLE_RATE)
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
        detail=f"Synthesized preview for {note_count} symbolic notes.",
    )


def _build_piano_roll_preview(midi_obj: Any | None, *, note_count: int) -> PianoRollPreviewArtifact:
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
    axis.set_title("Morph Preview Piano Roll")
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
