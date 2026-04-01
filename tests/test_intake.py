from pathlib import Path

from temas.midi.intake import load_two_sources


def test_load_two_sources_preserves_source_identity(tmp_path: Path):
    a = tmp_path / "a.mid"
    b = tmp_path / "b.mid"
    a.write_bytes(b"MThd")
    b.write_bytes(b"MThd")

    pair = load_two_sources(a, b)

    assert pair.source_a.source_id == "source_a"
    assert pair.source_b.source_id == "source_b"
    assert pair.source_a.original_name == "a.mid"
    assert pair.source_b.original_name == "b.mid"


def test_analysis_exposes_warning_and_approximation_fields(tmp_path: Path):
    a = tmp_path / "a.mid"
    b = tmp_path / "b.mid"
    a.write_bytes(b"MThd")
    b.write_bytes(b"MThd")

    pair = load_two_sources(
        a,
        b,
        metadata_a={"meter": "3/4", "quantization": "1/8", "segment_bars": 8},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    assert any(w.stage in {"upload", "analysis"} for w in pair.source_a.warnings)
    assert any("approximate" in (w.message.lower() + (w.detail or "").lower()) for w in pair.source_a.warnings)
    assert pair.source_a.approximations
