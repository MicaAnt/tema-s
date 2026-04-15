from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from temas.midi.intake import load_two_sources
from temas.model.features import (
    build_beat_table,
    build_harmony_features,
    build_texture_piano_roll,
    parse_harmony_metadata,
    prepare_model_inputs,
)


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"
LONG_MIDI = FIXTURES_DIR / "long_four_bar.mid"


def _build_source(path: Path, *, bars: int):
    pair = load_two_sources(
        path,
        path,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
    )
    return pair.source_a


def test_prepare_model_inputs_for_short_fixture() -> None:
    source = _build_source(SHORT_MIDI, bars=2)
    features = prepare_model_inputs(source)

    assert features.source_id == "source_a"
    assert features.quantized_notes.shape[1] == 8
    assert features.piano_roll.shape == (32, 128)
    assert features.chord_features.shape == (8, 36)
    assert features.beat_table.shape == (8, 6)
    assert features.metadata["prepared_beat_count"] == 8
    assert features.metadata["prepared_subdivisions"] == 4
    assert features.metadata["source_bpm"] > 0
    assert any(note.code == "heuristic-harmony-derivation" for note in features.approximations)


def test_prepare_model_inputs_for_long_fixture_preserves_analysis_context() -> None:
    source = _build_source(LONG_MIDI, bars=4)
    features = prepare_model_inputs(source)

    assert features.piano_roll.shape == (64, 128)
    assert features.chord_features.shape == (16, 36)
    assert any(warning.code == "segment-length" for warning in features.warnings)
    assert any(note.code == "chunked-reconstruction" for note in features.approximations)


def test_prepare_model_inputs_accepts_harmony_metadata_override() -> None:
    pair = load_two_sources(
        SHORT_MIDI,
        SHORT_MIDI,
        metadata_a={
            "meter": "4/4",
            "quantization": "1/16",
            "segment_bars": 2,
            "harmony": ["C", "F", "G", "C", "Am", "Dm", "G7", "C"],
        },
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )
    features = prepare_model_inputs(pair.source_a)

    assert features.metadata["harmony_source"] == "metadata"
    assert features.chord_features[0, 0] == 1
    assert features.chord_features[1, 5] == 1
    assert features.chord_features[2, 7] == 1
    assert any(note.code == "metadata-harmony-override" for note in features.approximations)


def test_prepare_model_inputs_raises_for_missing_file() -> None:
    source = _build_source(Path("/tmp/does-not-exist.mid"), bars=2)

    with pytest.raises(FileNotFoundError):
        prepare_model_inputs(source)


def test_texture_piano_roll_marks_quantized_onsets() -> None:
    notes = np.asarray(
        [
            [1, 0, 4, 1, 2, 4, 60, 100],
            [2, 1, 4, 2, 3, 4, 64, 100],
        ],
        dtype=np.int32,
    )

    piano_roll = build_texture_piano_roll(notes, beat_count=8)

    assert piano_roll.shape == (32, 128)
    assert piano_roll[0, 60] == 1
    assert piano_roll[5, 64] == 1


def test_harmony_features_fill_root_chroma_and_relative_bass() -> None:
    notes = np.asarray(
        [
            [1, 0, 4, 1, 2, 4, 60, 100],  # C
            [1, 1, 4, 1, 3, 4, 64, 90],   # E
            [1, 2, 4, 2, 0, 4, 67, 80],   # G
        ],
        dtype=np.int32,
    )

    harmony = build_harmony_features(notes, beat_count=8)

    assert harmony.shape == (8, 36)
    assert harmony[0, 0] == 1
    assert harmony[0, 12 + 0] == 1
    assert harmony[0, 12 + 4] == 1
    assert harmony[0, 12 + 7] == 1
    assert harmony[0, 24 + 0] == 1


def test_harmony_features_can_use_metadata_roots() -> None:
    notes = np.asarray(
        [
            [1, 0, 4, 1, 2, 4, 60, 100],
            [1, 1, 4, 1, 3, 4, 64, 90],
        ],
        dtype=np.int32,
    )

    harmony = build_harmony_features(notes, beat_count=8, harmony_roots=[5] + [0] * 7)

    assert harmony[0, 5] == 1
    assert harmony[0, 24 + 7] == 1


def test_parse_harmony_metadata_accepts_string_or_list() -> None:
    assert parse_harmony_metadata({"harmony": "C, F, G, C, Am, Dm, G7, C"}, beat_count=8) == [0, 5, 7, 0, 9, 2, 7, 0]
    assert parse_harmony_metadata({"chord_progression": ["C", "F", "G", "C", "Am", "Dm", "G7", "C"]}, beat_count=8) == [0, 5, 7, 0, 9, 2, 7, 0]


def test_beat_table_matches_expected_shape() -> None:
    beat_table = build_beat_table(8)

    assert beat_table.shape == (8, 6)
    assert beat_table.dtype == np.int32
    assert beat_table[0].tolist() == [0, 0, 2, 0, 0, 4]
