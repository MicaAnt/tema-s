"""Clean PolyDis backend wrapper for TEMA-S."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import importlib
from types import ModuleType
from typing import Any, Callable

VENDORED_POLYDIS_ROOT = Path(__file__).resolve().parent / "vendor" / "poly_dis"


class PolyDisBackendError(RuntimeError):
    """Base error for backend setup problems."""


class PolyDisDependencyError(PolyDisBackendError):
    """Raised when an optional runtime dependency required by the backend is missing."""


class PolyDisWeightsError(PolyDisBackendError):
    """Raised when the backend cannot resolve or load model weights."""


@dataclass(slots=True)
class PolyDisBackend:
    """TEMA-S owned wrapper around the reference PolyDis model contract."""

    reference_roots: tuple[Path, ...] = (VENDORED_POLYDIS_ROOT,)
    weights_candidates: tuple[str, ...] = ("model_param/polydis-v1.pt",)
    device: str | None = None
    model: Any | None = None
    weights_path: Path | None = None
    reference_root: Path | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    model_factory: Callable[[str | None, Path], Any] | None = None

    def available_reference_roots(self) -> list[Path]:
        return [root for root in self.reference_roots if root.exists()]

    def contract_summary(self) -> dict[str, Any]:
        return {
            "available_reference_roots": [str(path) for path in self.available_reference_roots()],
            "weights_candidates": list(self.weights_candidates),
            "loaded": self.model is not None,
            "weights_path": str(self.weights_path) if self.weights_path else None,
            "entrypoints": ["load", "encode_chord", "encode_texture", "decode_pnotree", "pnotree_to_notes"],
        }

    def resolve_reference_root(self, reference_root: str | Path | None = None) -> Path:
        if reference_root is not None:
            root = Path(reference_root)
            if not root.exists():
                raise PolyDisBackendError(f"Reference root does not exist: {root}")
            return root

        available = self.available_reference_roots()
        if not available:
            searched = ", ".join(str(path) for path in self.reference_roots)
            raise PolyDisBackendError(f"No PolyDis reference root found. Searched: {searched}")
        return available[0]

    def resolve_weights_path(self, weights_path: str | Path | None = None, *, reference_root: str | Path | None = None) -> Path:
        if weights_path is not None:
            resolved = Path(weights_path)
            if not resolved.exists():
                raise PolyDisWeightsError(f"Weights file does not exist: {resolved}")
            return resolved

        root = self.resolve_reference_root(reference_root)
        for relative in self.weights_candidates:
            candidate = root / relative
            if candidate.exists():
                return candidate
        searched = ", ".join(str(root / relative) for relative in self.weights_candidates)
        raise PolyDisWeightsError(
            "Could not resolve PolyDis weights automatically. "
            f"Looked for: {searched}. Pass an explicit weights_path or place the vendored weights inside TEMA-S."
        )

    def load(
        self,
        weights_path: str | Path | None = None,
        *,
        reference_root: str | Path | None = None,
        device: str | None = None,
    ) -> "PolyDisBackend":
        """Instantiate the backend model and load its weights."""

        root = self.resolve_reference_root(reference_root)
        resolved_weights = self.resolve_weights_path(weights_path, reference_root=root)
        factory = self.model_factory or _default_model_factory
        self.model = factory(device or self.device, root)
        try:
            self.model.load_model(str(resolved_weights))
        except FileNotFoundError as exc:  # pragma: no cover - defensive pass-through
            raise PolyDisWeightsError(f"Failed to load PolyDis weights: {resolved_weights}") from exc
        self.reference_root = root
        self.weights_path = resolved_weights
        self.metadata = {
            "reference_root": str(root),
            "weights_path": str(resolved_weights),
            "device": device or self.device,
        }
        return self

    def encode_chord(self, chord_features: Any, *, sample: bool = False) -> Any:
        self._require_model()
        return self.model.chd_encode(chord_features, sample=sample)

    def encode_texture(self, texture_features: Any, *, sample: bool = False) -> Any:
        self._require_model()
        return self.model.txt_encode(texture_features, sample=sample)

    def decode_pnotree(self, z_chd: Any, z_txt: Any) -> Any:
        self._require_model()
        return self.model.pnotree_decode(z_chd, z_txt)

    def pnotree_to_notes(self, pnotree: Any, *, bpm: float, start: float = 0.0) -> Any:
        self._require_model()
        return self.model.pnotree_to_notes(pnotree, bpm=bpm, start=start)

    def _require_model(self) -> None:
        if self.model is None:
            raise PolyDisBackendError("PolyDis backend is not loaded. Call load() before encode/decode operations.")


def ensure_polydis_runtime() -> ModuleType:
    """Import torch lazily and raise a clear installation hint when absent."""

    try:
        return importlib.import_module("torch")
    except ModuleNotFoundError as exc:
        raise PolyDisDependencyError(
            "PolyDis backend requires the optional torch runtime. "
            "Use the lightweight environment flow so the TEMA-S venv can see the container torch install."
        ) from exc


def _default_model_factory(device: str | None, reference_root: Path) -> Any:
    ensure_polydis_runtime()
    model_cls = _load_reference_model_class(reference_root)
    return model_cls.init_model(device=device)


def _load_reference_model_class(reference_root: Path) -> type[Any]:
    if reference_root != VENDORED_POLYDIS_ROOT:
        raise PolyDisBackendError(f"Unsupported PolyDis root outside TEMA-S: {reference_root}")
    module = importlib.import_module("temas.model.vendor.poly_dis.model")
    return getattr(module, "PolyDisVAE")
