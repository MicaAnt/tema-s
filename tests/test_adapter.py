from pathlib import Path

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter


def test_adapter_exposes_core_methods():
    adapter = TemaSModelAdapter()
    assert hasattr(adapter, "load_model")
    assert hasattr(adapter, "encode")
    assert hasattr(adapter, "decode")


def test_adapter_reuses_cached_backend_for_same_weights():
    adapter_a = TemaSModelAdapter().load_model()
    adapter_b = TemaSModelAdapter().load_model()

    assert adapter_a.model_handle is adapter_b.model_handle


def test_adapter_round_trip_smoke(tmp_path: Path):
    midi = tmp_path / "piece.mid"
    midi.write_bytes(b"MThd")

    source = load_two_sources(midi, midi).source_a
    adapter = TemaSModelAdapter().load_model()
    encoded = adapter.encode(source)
    decoded = adapter.decode(encoded)

    assert encoded.source_id == "source_a"
    assert decoded.source_id == "source_a"
    assert decoded.payload["status"] == "decoded-source-summary"
