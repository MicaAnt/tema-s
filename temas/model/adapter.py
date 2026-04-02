"""Stable adapter boundary for the current TEMA-S VAE workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from temas.midi.types import DecodeResult, EncodeResult, MidiSource, SourcePair

from .metadata import DEFAULT_MODEL_METADATA, ModelMetadata
from .morphing import (
    MorphResult,
    MorphRun,
    build_chunk_encoded_result,
    build_chunk_plan,
    build_run_approximations,
    concatenate_decoded_chunks,
    merge_source_approximations,
    merge_source_warnings,
    new_run_id,
)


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

    def morph(self, pair: SourcePair, morph_count: int) -> MorphRun:
        """Return the full ordered family of morph intermediates for an analyzed source pair."""

        if morph_count < 1:
            raise ValueError("morph_count must be at least 1.")

        encoded_a = self.encode(pair.source_a)
        encoded_b = self.encode(pair.source_b)
        chunk_plan = build_chunk_plan(pair)
        run_approximations = [
            *merge_source_approximations(pair),
            *build_run_approximations(chunk_plan),
        ]
        run_warnings = merge_source_warnings(pair)

        results: list[MorphResult] = []
        for position in range(1, morph_count + 1):
            encoded_chunks: list[dict[str, Any]] = []
            decoded_chunks: list[DecodeResult] = []
            for chunk in chunk_plan.chunks:
                encoded_chunk = build_chunk_encoded_result(
                    encoded_a,
                    encoded_b,
                    chunk=chunk,
                    position=position,
                    morph_count=morph_count,
                )
                encoded_chunks.append(encoded_chunk.payload)
                decoded_chunks.append(self.decode(encoded_chunk))

            decoded_output = concatenate_decoded_chunks(
                decoded_chunks,
                pair=pair,
                morph_count=morph_count,
                position=position,
                plan=chunk_plan,
            )
            results.append(
                MorphResult(
                    result_id=f"{position:02d}-of-{morph_count:02d}",
                    position=position,
                    interpolation_position=position / (morph_count + 1),
                    chunk_count=len(chunk_plan.chunks),
                    decoded_output=decoded_output,
                    encoded_chunks=encoded_chunks,
                    warnings=list(decoded_output.warnings),
                    approximations=[*run_approximations, *decoded_output.approximations],
                )
            )

        return MorphRun(
            run_id=new_run_id(),
            source_pair=pair,
            morph_count=morph_count,
            results=results,
            warnings=run_warnings,
            approximations=run_approximations,
            chunk_plan=chunk_plan,
        )
