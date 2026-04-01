from pathlib import Path

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter


def test_adapter_exposes_core_methods():
    adapter = TemaSModelAdapter()
    assert hasattr(adapter, "load_model")
    assert hasattr(adapter, "encode")
    assert hasattr(adapter, "decode")


def test_adapter_round_trip_smoke(tmp_path: Path):
    midi = tmp_path / "piece.mid"
    midi.write_bytes(b"MThd")

    source = load_two_sources(midi, midi).source_a
    adapter = TemaSModelAdapter().load_model(tmp_path / "weights.pt")
    encoded = adapter.encode(source)
    decoded = adapter.decode(encoded)

    assert encoded.source_id == "source_a"
    assert decoded.source_id == "source_a"
    assert decoded.payload["status"] == "decoded-placeholder"
