from __future__ import annotations

from pathlib import Path

import pytest


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"
LONG_MIDI = FIXTURES_DIR / "long_four_bar.mid"


def _require_wave_zero_fixture(path: Path) -> None:
    assert path.exists()
    assert path.suffix == ".mid"
    assert path.stat().st_size > 0


def test_adapter_morphs_source_pair() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: adapter-owned morph pipeline lands in Task 1.")


def test_morph_count_means_number_of_intermediates() -> None:
    _require_wave_zero_fixture(SHORT_MIDI)
    pytest.xfail("Wave 0 scaffold: morph-count semantics land in Task 2.")


def test_chunked_morph_run_carries_approximation_notes() -> None:
    _require_wave_zero_fixture(LONG_MIDI)
    pytest.xfail("Wave 0 scaffold: chunk-note behavior lands in Task 2.")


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
