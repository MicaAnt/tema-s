from __future__ import annotations

from pathlib import Path

import pytest

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"
LONG_MIDI = FIXTURES_DIR / "long_four_bar.mid"


def _require_wave_zero_fixture(path: Path) -> None:
    assert path.exists()
    assert path.suffix == ".mid"
    assert path.stat().st_size > 0


def _build_pair(*, long_form: bool = False):
    source = LONG_MIDI if long_form else SHORT_MIDI
    _require_wave_zero_fixture(source)
    bars = 4 if long_form else 2
    return load_two_sources(
        source,
        source,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
    )


def test_adapter_morphs_source_pair() -> None:
    pair = _build_pair()
    run = TemaSModelAdapter().load_model().morph(pair, morph_count=3)

    assert run.source_pair == pair
    assert run.morph_count == 3
    assert len(run.results) == 3
    assert all(result.decoded_output.payload["status"] == "decoded-morph-placeholder" for result in run.results)
    assert all(result.decoded_output.payload["symbolic_notes"] for result in run.results)


def test_morph_count_means_number_of_intermediates() -> None:
    pair = _build_pair()
    run = TemaSModelAdapter().morph(pair, morph_count=5)

    assert run.morph_count == 5
    assert len(run.results) == 5
    assert [result.position for result in run.results] == [1, 2, 3, 4, 5]
    assert [result.result_id for result in run.results] == [
        "01-of-05",
        "02-of-05",
        "03-of-05",
        "04-of-05",
        "05-of-05",
    ]
    assert [result.interpolation_position for result in run.results] == [
        pytest.approx(1 / 6),
        pytest.approx(2 / 6),
        pytest.approx(3 / 6),
        pytest.approx(4 / 6),
        pytest.approx(5 / 6),
    ]
    assert all(result.decoded_output.payload["symbolic_summary"]["morph_count"] == 5 for result in run.results)


def test_chunked_morph_run_carries_approximation_notes() -> None:
    pair = _build_pair(long_form=True)
    run = TemaSModelAdapter().morph(pair, morph_count=2)

    assert run.chunk_plan is not None
    assert run.chunk_plan.uses_chunking is True
    assert len(run.chunk_plan.chunks) == 2
    assert any("2-bar" in note.message or "2-bar" in (note.detail or "") for note in run.approximations)
    assert any(note.code == "chunked-morph-concatenation" for note in run.approximations)
    assert all(result.chunk_count == 2 for result in run.results)
    assert all(result.decoded_output.payload["symbolic_summary"]["chunk_count"] == 2 for result in run.results)


def test_preview_audio_artifact_is_generated() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: preview audio arrives in Plan 02.")


def test_piano_roll_figure_is_generated() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: piano-roll rendering arrives in Plan 02.")


def test_compare_payload_contains_sources_and_results() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    _require_wave_zero_fixture(LONG_MIDI)
    pytest.xfail("Wave 0 scaffold: comparison payload arrives in Plan 02.")


def test_session_exposes_multiple_variants() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: session variant inspection arrives in Plan 02.")


def test_session_accumulates_runs() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: session accumulation arrives in Plan 02.")
