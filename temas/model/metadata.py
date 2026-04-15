"""Metadata about the current supported VAE model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ModelMetadata:
    model_name: str
    authors: tuple[str, ...]
    provenance: str
    weights_path: str | None = None
    notes: str | None = None


DEFAULT_MODEL_METADATA = ModelMetadata(
    model_name="PolyDisVAE",
    authors=("Ziyu Wang", "Danni Liu", "Yizhou Wang", "Guanliang Chen", "Roger B. Dannenberg"),
    provenance="Wang et al., Learning interpretable representation for controllable polyphonic music generation, ISMIR 2020.",
    weights_path="temas/model/vendor/poly_dis/model_param/polydis-v1.pt",
    notes="TEMA-S uses a local PolyDis checkpoint when available there by default; the public repository may require an explicit compatible .pt override.",
)
