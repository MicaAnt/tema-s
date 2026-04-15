from __future__ import annotations

from pathlib import Path

import pytest

from temas.model.backend_polydis import (
    PolyDisBackend,
    PolyDisBackendError,
    PolyDisDependencyError,
    PolyDisWeightsError,
    VENDORED_POLYDIS_ROOT,
    ensure_polydis_runtime,
)


class _FakeModel:
    def __init__(self) -> None:
        self.loaded_path: str | None = None

    def load_model(self, model_path: str) -> None:
        self.loaded_path = model_path

    def chd_encode(self, value, sample: bool = False):
        return ("chd", value, sample)

    def txt_encode(self, value, sample: bool = False):
        return ("txt", value, sample)

    def pnotree_decode(self, z_chd, z_txt):
        return ("decode", z_chd, z_txt)

    def pnotree_to_notes(self, pnotree, bpm: float, start: float = 0.0):
        return ("notes", pnotree, bpm, start)


def test_resolve_weights_from_explicit_path(tmp_path: Path) -> None:
    explicit = tmp_path / "weights.pt"
    explicit.write_bytes(b"weights")

    backend = PolyDisBackend(reference_roots=(tmp_path,))

    assert backend.resolve_weights_path(explicit) == explicit


def test_resolve_weights_from_default_candidate(tmp_path: Path) -> None:
    candidate = tmp_path / "model_param" / "polydis-v1.pt"
    candidate.parent.mkdir(parents=True)
    candidate.write_bytes(b"weights")

    backend = PolyDisBackend(reference_roots=(tmp_path,))

    assert backend.resolve_weights_path() == candidate


def test_missing_weights_raise_clear_error(tmp_path: Path) -> None:
    backend = PolyDisBackend(reference_roots=(tmp_path,))

    with pytest.raises(PolyDisWeightsError) as exc:
        backend.resolve_weights_path()

    assert "Could not resolve PolyDis weights automatically" in str(exc.value)


def test_missing_reference_root_raises_clear_error(tmp_path: Path) -> None:
    backend = PolyDisBackend(reference_roots=(tmp_path / "missing",))

    with pytest.raises(PolyDisBackendError) as exc:
        backend.resolve_reference_root()

    assert "No PolyDis reference root found" in str(exc.value)


def test_contract_summary_reports_expected_entrypoints(tmp_path: Path) -> None:
    backend = PolyDisBackend(reference_roots=(tmp_path,))

    summary = backend.contract_summary()

    assert summary["loaded"] is False
    assert "load" in summary["entrypoints"]
    assert "decode_pnotree" in summary["entrypoints"]


def test_load_uses_factory_and_records_metadata(tmp_path: Path) -> None:
    candidate = tmp_path / "model_param" / "polydis-v1.pt"
    candidate.parent.mkdir(parents=True)
    candidate.write_bytes(b"weights")
    fake_model = _FakeModel()

    backend = PolyDisBackend(
        reference_roots=(tmp_path,),
        model_factory=lambda device, root: fake_model,
    )

    loaded = backend.load()

    assert loaded is backend
    assert backend.model is fake_model
    assert backend.weights_path == candidate
    assert backend.reference_root == tmp_path
    assert backend.metadata["weights_path"] == str(candidate)
    assert fake_model.loaded_path == str(candidate)


def test_encode_and_decode_require_loaded_model() -> None:
    backend = PolyDisBackend(reference_roots=(Path("/tmp"),))

    with pytest.raises(PolyDisBackendError):
        backend.encode_chord("c")

    backend.model = _FakeModel()

    assert backend.encode_chord("c") == ("chd", "c", False)
    assert backend.encode_texture("t", sample=True) == ("txt", "t", True)
    assert backend.decode_pnotree("a", "b") == ("decode", "a", "b")
    assert backend.pnotree_to_notes("ptree", bpm=80.0, start=0.5) == ("notes", "ptree", 80.0, 0.5)


def test_missing_torch_dependency_is_explained(monkeypatch: pytest.MonkeyPatch) -> None:
    def _raise(name: str):
        raise ModuleNotFoundError(name)

    monkeypatch.setattr("temas.model.backend_polydis.importlib.import_module", _raise)

    with pytest.raises(PolyDisDependencyError) as exc:
        ensure_polydis_runtime()

    assert "lightweight environment flow" in str(exc.value)


def test_default_backend_is_internal_to_tema_s() -> None:
    backend = PolyDisBackend()

    assert backend.reference_roots == (VENDORED_POLYDIS_ROOT,)
    assert VENDORED_POLYDIS_ROOT.exists()
    assert backend.resolve_weights_path() == VENDORED_POLYDIS_ROOT / "model_param" / "polydis-v1.pt"
