from __future__ import annotations

from pathlib import Path

import pretty_midi

from temas.midi.intake import load_two_sources
from temas.model.preview import build_audio_from_symbolic_notes, build_source_preview, build_symbolic_midi_bytes


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"


def test_build_source_preview_is_midi_first_by_default() -> None:
    pair = load_two_sources(
        SHORT_MIDI,
        SHORT_MIDI,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )
    preview = build_source_preview(pair.source_a)

    assert preview.original_name == SHORT_MIDI.name
    assert preview.audio.status == "deferred"
    assert preview.midi_bytes is not None
    assert preview.midi_bytes[:4] == b"MThd"
    assert preview.audio.detail is not None
    assert "deferred" in preview.audio.detail
    assert preview.piano_roll.status == "ready"
    assert preview.piano_roll.image_bytes is not None


def test_build_audio_from_symbolic_notes_is_available_on_demand() -> None:
    preview = build_audio_from_symbolic_notes(
        [
            {"pitch": 60, "start_step": 0, "duration_steps": 4, "velocity": 90},
            {"pitch": 64, "start_step": 4, "duration_steps": 4, "velocity": 90},
        ]
    )

    assert preview.status == "ready"
    assert preview.detail is not None
    assert "piano" in preview.detail.lower()
    assert "symbolic notes" in preview.detail


def test_build_symbolic_midi_bytes_returns_midi_payload() -> None:
    payload = build_symbolic_midi_bytes(
        [
            {"pitch": 60, "start_step": 0, "duration_steps": 4, "velocity": 90},
            {"pitch": 64, "start_step": 4, "duration_steps": 4, "velocity": 90},
        ]
    )

    assert payload is not None
    assert payload[:4] == b"MThd"


def test_build_symbolic_midi_bytes_preserves_symbolic_note_bpm(tmp_path: Path) -> None:
    payload = build_symbolic_midi_bytes(
        [
            {"pitch": 60, "start_step": 0, "duration_steps": 4, "velocity": 90, "bpm": 96.0},
            {"pitch": 64, "start_step": 4, "duration_steps": 4, "velocity": 90, "bpm": 96.0},
        ]
    )

    assert payload is not None
    midi_path = tmp_path / "tempo-check.mid"
    midi_path.write_bytes(payload)
    midi_obj = pretty_midi.PrettyMIDI(str(midi_path))
    _, tempi = midi_obj.get_tempo_changes()

    assert tempi.size
    assert round(float(tempi[0])) == 96
