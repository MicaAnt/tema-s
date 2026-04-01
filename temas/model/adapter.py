"""Stable adapter boundary for the current TEMA-S VAE workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from temas.midi.types import DecodeResult, EncodeResult, MidiSource

from .metadata import DEFAULT_MODEL_METADATA, ModelMetadata


@dataclass(slots=True)
class TemaSModelAdapter:
    metadata: ModelMetadata = DEFAULT_MODEL_METADATA
    model_handle: Any | None = None
    weights_path: Path | None = None
    settings: dict[str, Any] = field(default_factory=dict)

    def load_model(self, weights_path: str | Path | None = None, **settings: Any) -> "TemaSModelAdapter":
        """Register model settings and an optional weights path for the current VAE."""

        self.weights_path = Path(weights_path) if weights_path is not None else None
        self.settings.update(settings)
        self.model_handle = {
            "weights_path": str(self.weights_path) if self.weights_path else None,
            "settings": dict(self.settings),
        }
        return self

    def encode(self, source: MidiSource) -> EncodeResult:
        """Encode a source into a stable, inspectable placeholder representation."""

        payload = {
            "source_id": source.source_id,
            "path": str(source.path),
            "original_name": source.original_name,
            "metadata": dict(source.metadata),
            "model_loaded": self.model_handle is not None,
        }
        return EncodeResult(
            source_id=source.source_id,
            payload=payload,
            warnings=list(source.warnings),
            approximations=list(source.approximations),
        )

    def decode(self, encoded: EncodeResult) -> DecodeResult:
        """Decode a stable inspectable representation back into a UI-facing result."""

        payload = {
            "source_id": encoded.source_id,
            "decoded_from": encoded.payload,
            "status": "decoded-placeholder",
        }
        return DecodeResult(
            source_id=encoded.source_id,
            payload=payload,
            warnings=list(encoded.warnings),
            approximations=list(encoded.approximations),
        )
