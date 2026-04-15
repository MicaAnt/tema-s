from __future__ import annotations

from pathlib import Path

import pretty_midi

from temas.midi.intake import load_two_sources
from temas.midi.analysis import analyze_source
from temas.midi.types import MidiSource


def _write_midi(path: Path, notes: list[tuple[int, float, float]]) -> None:
    midi = pretty_midi.PrettyMIDI(initial_tempo=120)
    instrument = pretty_midi.Instrument(program=0)
    for pitch, start, end in notes:
        instrument.notes.append(pretty_midi.Note(velocity=100, pitch=pitch, start=start, end=end))
    midi.instruments.append(instrument)
    midi.write(str(path))


def test_analysis_warns_when_triplet_timing_is_detected(tmp_path: Path) -> None:
    midi_path = tmp_path / "triplet.mid"
    _write_midi(
        midi_path,
        [
            (60, 0.0, 0.16),
            (64, 1 / 6, 2 / 6),
            (67, 2 / 6, 0.5),
        ],
    )

    source = MidiSource(
        source_id="source_a",
        path=midi_path,
        original_name=midi_path.name,
        metadata={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )
    analyzed = analyze_source(source)

    assert any(warning.code == "tuplet-grid-mismatch" for warning in analyzed.warnings)


def test_analysis_extension_warning_is_non_blocking_and_content_aware(tmp_path: Path) -> None:
    midi_path = tmp_path / "renamed-source.bin"
    _write_midi(midi_path, [(60, 0.0, 0.25)])

    source = MidiSource(
        source_id="source_a",
        path=midi_path,
        original_name=midi_path.name,
        metadata={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )
    analyzed = analyze_source(source)

    extension_warning = next(warning for warning in analyzed.warnings if warning.code == "file-extension")
    assert "still inspect the file content" in (extension_warning.detail or "")
    assert not any(warning.code == "midi-parse-failed" for warning in analyzed.warnings)


def test_load_two_sources_warns_on_total_beat_mismatch(tmp_path: Path) -> None:
    source_a = tmp_path / "a.mid"
    source_b = tmp_path / "b.mid"
    _write_midi(source_a, [(60, 0.0, 0.25)])
    _write_midi(source_b, [(60, 0.0, 0.25)])

    pair = load_two_sources(
        source_a,
        source_b,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 4},
    )

    assert any(warning.code == "beat-count-mismatch" for warning in pair.source_a.warnings)
    assert any(warning.code == "beat-count-mismatch" for warning in pair.source_b.warnings)


def test_unknown_meter_is_not_reported_as_training_mismatch(tmp_path: Path) -> None:
    midi_path = tmp_path / "unknown-meter.mid"
    _write_midi(midi_path, [(60, 0.0, 0.25)])

    source = MidiSource(
        source_id="source_a",
        path=midi_path,
        original_name=midi_path.name,
        metadata={"quantization": "1/16", "segment_bars": 2},
    )
    analyzed = analyze_source(source)

    assert any(warning.code == "meter-unknown" for warning in analyzed.warnings)
    assert not any(warning.code == "meter-mismatch" for warning in analyzed.warnings)
    meter_warning = next(warning for warning in analyzed.warnings if warning.code == "meter-unknown")
    assert "not treated as a meter incompatibility" in (meter_warning.detail or "")
    assert meter_warning.source_label == midi_path.name


def test_explicit_non_binary_meter_is_reported_as_training_mismatch(tmp_path: Path) -> None:
    midi_path = tmp_path / "three-four.mid"
    _write_midi(midi_path, [(60, 0.0, 0.25)])

    source = MidiSource(
        source_id="source_a",
        path=midi_path,
        original_name=midi_path.name,
        metadata={"meter": "3/4", "quantization": "1/16", "segment_bars": 2},
    )
    analyzed = analyze_source(source)

    assert any(warning.code == "meter-mismatch" for warning in analyzed.warnings)
    mismatch = next(warning for warning in analyzed.warnings if warning.code == "meter-mismatch")
    assert "Observed meter: 3/4" in (mismatch.detail or "")
