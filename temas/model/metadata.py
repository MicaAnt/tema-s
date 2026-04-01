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
    model_name="Current supported VAE",
    authors=("Original VAE authors",),
    provenance="Referenced from the original project assets and demos.",
    weights_path=None,
    notes="Update authors and weights path as the clean TEMA-S repo stabilizes.",
)
