from __future__ import annotations

from pathlib import Path

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"
LONG_MIDI = FIXTURES_DIR / "long_four_bar.mid"


def _pair(path_a: Path, path_b: Path, *, bars: int):
    return load_two_sources(
        path_a,
        path_b,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
    )


def test_real_morph_pipeline_produces_decoded_results() -> None:
    adapter = TemaSModelAdapter().load_model()
    run = adapter.morph(_pair(SHORT_MIDI, SHORT_MIDI, bars=2), morph_count=2)

    assert len(run.results) == 2
    assert all(result.decoded_output.payload["status"] == "decoded-morph-real" for result in run.results)
    assert all(result.decoded_output.payload["symbolic_notes"] for result in run.results)
    assert all(result.decoded_output.payload["symbolic_summary"]["bpm"] > 0 for result in run.results)
    assert all("bpm" in result.decoded_output.payload["symbolic_notes"][0] for result in run.results)
    assert all(result.encoded_chunks[0]["latent_summary"]["source_a"]["z_chd_shape"] == [1, 256] for result in run.results)


def test_real_morph_pipeline_keeps_exact_intermediate_order() -> None:
    adapter = TemaSModelAdapter().load_model()
    run = adapter.morph(_pair(SHORT_MIDI, SHORT_MIDI, bars=2), morph_count=3)

    assert [result.result_id for result in run.results] == ["01-of-03", "02-of-03", "03-of-03"]
    assert [round(result.interpolation_position, 6) for result in run.results] == [0.25, 0.5, 0.75]
    assert all(result.decoded_output.payload["symbolic_summary"]["morph_count"] == 3 for result in run.results)


def test_real_morph_pipeline_preserves_chunk_reporting_for_long_form() -> None:
    adapter = TemaSModelAdapter().load_model()
    run = adapter.morph(_pair(LONG_MIDI, LONG_MIDI, bars=4), morph_count=1)

    assert run.chunk_plan is not None
    assert run.chunk_plan.uses_chunking is True
    assert run.results[0].chunk_count == 2
    assert run.results[0].decoded_output.payload["symbolic_summary"]["chunk_count"] == 2
    assert len(run.results[0].encoded_chunks) == 2


def test_real_morph_pipeline_warns_on_beat_count_mismatch() -> None:
    adapter = TemaSModelAdapter().load_model()
    pair = load_two_sources(
        SHORT_MIDI,
        LONG_MIDI,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 4},
    )
    run = adapter.morph(pair, morph_count=1)

    assert any(warning.code == "beat-count-mismatch" for warning in run.warnings)
