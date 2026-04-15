"""Stable adapter boundary for the current TEMA-S VAE workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from temas.midi.types import DecodeResult, EncodeResult, MidiSource, SourcePair, WarningRecord

from .backend_polydis import PolyDisBackend
from .decode import decode_symbolic_notes_batch
from .features import prepare_model_inputs
from .latents import chunk_features, encode_chunk, interpolate_latents
from .metadata import DEFAULT_MODEL_METADATA, ModelMetadata
from .morphing import (
    MorphResult,
    MorphRun,
    build_chunk_plan,
    build_run_approximations,
    merge_source_approximations,
    merge_source_warnings,
    new_run_id,
)

_BACKEND_CACHE: dict[tuple[str | None, str | None], PolyDisBackend] = {}


@dataclass(slots=True)
class TemaSModelAdapter:
    metadata: ModelMetadata = DEFAULT_MODEL_METADATA
    model_handle: Any | None = None
    weights_path: Path | None = None
    settings: dict[str, Any] = field(default_factory=dict)

    def load_model(self, weights_path: str | Path | None = None, **settings: Any) -> "TemaSModelAdapter":
        """Load the current PolyDis-backed model inside the stable adapter boundary."""

        self.weights_path = Path(weights_path) if weights_path is not None else None
        self.settings.update(settings)
        cache_key = (
            str(self.weights_path) if self.weights_path is not None else None,
            str(self.settings.get("device")) if self.settings.get("device") is not None else None,
        )
        backend = _BACKEND_CACHE.get(cache_key)
        if backend is None:
            backend = PolyDisBackend(device=self.settings.get("device"))
            backend.load(self.weights_path)
            _BACKEND_CACHE[cache_key] = backend
        self.model_handle = backend
        return self

    def encode(self, source: MidiSource) -> EncodeResult:
        """Prepare model-facing inputs for one source and return an inspectable payload."""

        try:
            features = prepare_model_inputs(source)
            warnings = list(features.warnings)
            approximations = list(features.approximations)
            prepared_payload: dict[str, Any] = features.payload
        except Exception as exc:
            warnings = [
                *list(source.warnings),
                WarningRecord(
                    code="feature-preparation-failed",
                    message="Feature preparation failed; using inspection-only source summary.",
                    detail=str(exc),
                    stage="analysis",
                ),
            ]
            approximations = list(source.approximations)
            prepared_payload = {"error": str(exc)}
        payload = {
            "source_id": source.source_id,
            "path": str(source.path),
            "original_name": source.original_name,
            "metadata": dict(source.metadata),
            "model_loaded": self.model_handle is not None,
            "prepared_features": prepared_payload,
        }
        return EncodeResult(
            source_id=source.source_id,
            payload=payload,
            warnings=warnings,
            approximations=approximations,
        )

    def decode(self, encoded: EncodeResult) -> DecodeResult:
        """Return an inspectable source-level decode summary."""

        payload = {
            "source_id": encoded.source_id,
            "decoded_from": encoded.payload,
            "status": "decoded-source-summary",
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
        if self.model_handle is None:
            self.load_model(self.weights_path)

        features_a = prepare_model_inputs(pair.source_a)
        features_b = prepare_model_inputs(pair.source_b)
        decode_bpm = float(self.settings.get("bpm") or features_a.metadata.get("source_bpm") or 80.0)
        chunk_plan = build_chunk_plan(pair)
        run_approximations = [
            *merge_source_approximations(pair),
            *build_run_approximations(chunk_plan),
        ]
        run_warnings = merge_source_warnings(pair)
        beat_count_a = int(features_a.metadata.get("prepared_beat_count", 0))
        beat_count_b = int(features_b.metadata.get("prepared_beat_count", 0))
        if beat_count_a != beat_count_b:
            run_warnings.append(
                WarningRecord(
                    code="beat-count-mismatch",
                    message="Source pair has different total beat counts; morphing and projection may be less reliable.",
                    detail=(
                        f"{pair.source_a.original_name}: {beat_count_a} beats | "
                        f"{pair.source_b.original_name}: {beat_count_b} beats."
                    ),
                    stage="analysis",
                    source_label=f"{pair.source_a.original_name} vs {pair.source_b.original_name}",
                )
            )

        encoded_chunk_pairs: list[tuple[Any, Any, int]] = []
        for chunk in chunk_plan.chunks:
            source_a_chunk = chunk_features(features_a, chunk)
            source_b_chunk = chunk_features(features_b, chunk)
            latents_a = encode_chunk(self.model_handle, source_a_chunk)
            latents_b = encode_chunk(self.model_handle, source_b_chunk)
            encoded_chunk_pairs.append((latents_a, latents_b, chunk.chunk_index))

        alphas = [position / (morph_count + 1) for position in range(1, morph_count + 1)]
        per_position_chunk_payloads: list[list[dict[str, Any]]] = [[] for _ in range(morph_count)]
        per_position_symbolic_notes: list[list[dict[str, Any]]] = [[] for _ in range(morph_count)]
        per_position_chunk_note_counts: list[list[int]] = [[] for _ in range(morph_count)]

        torch = __import__("torch")
        for chunk, (latents_a, latents_b, _) in zip(chunk_plan.chunks, encoded_chunk_pairs):
            interpolated_latents = [interpolate_latents(latents_a, latents_b, alpha=alpha) for alpha in alphas]
            z_chd_batch = torch.cat([z_chd for z_chd, _ in interpolated_latents], dim=0)
            z_txt_batch = torch.cat([z_txt for _, z_txt in interpolated_latents], dim=0)
            decoded_batch = decode_symbolic_notes_batch(
                self.model_handle,
                z_chd_batch,
                z_txt_batch,
                bpm=decode_bpm,
            )
            for position_index, (position, alpha, decoded_chunk) in enumerate(zip(range(1, morph_count + 1), alphas, decoded_batch)):
                chunk_symbolic_notes: list[dict[str, Any]] = []
                chunk_step_offset = chunk.chunk_index * 32
                for note in decoded_chunk["symbolic_notes"]:
                    shifted = dict(note)
                    shifted["start_step"] = int(shifted["start_step"]) + chunk_step_offset
                    chunk_symbolic_notes.append(shifted)
                per_position_symbolic_notes[position_index].extend(chunk_symbolic_notes)
                per_position_chunk_note_counts[position_index].append(len(chunk_symbolic_notes))
                per_position_chunk_payloads[position_index].append(
                    {
                        "chunk_index": chunk.chunk_index,
                        "chunk_label": chunk.label,
                        "chunk_bar_range": [chunk.start_bar, chunk.end_bar],
                        "interpolation_position": alpha,
                        "position": position,
                        "source_names": [pair.source_a.original_name, pair.source_b.original_name],
                        "latent_summary": {
                            "source_a": latents_a.summary,
                            "source_b": latents_b.summary,
                        },
                        "decoded_summary": {
                            "pnotree_shape": decoded_chunk["pnotree_shape"],
                            "note_count": len(chunk_symbolic_notes),
                        },
                        "symbolic_notes": chunk_symbolic_notes,
                    }
                )

        results: list[MorphResult] = []
        for position_index, position in enumerate(range(1, morph_count + 1)):
            decoded_output = DecodeResult(
                source_id="source_a",
                payload={
                    "source_pair": {
                        "source_a": pair.source_a.original_name,
                        "source_b": pair.source_b.original_name,
                    },
                    "decoded_chunks": per_position_chunk_payloads[position_index],
                    "symbolic_notes": per_position_symbolic_notes[position_index],
                    "symbolic_summary": {
                        "note_count": len(per_position_symbolic_notes[position_index]),
                        "chunk_count": len(per_position_chunk_payloads[position_index]),
                        "chunk_note_counts": per_position_chunk_note_counts[position_index],
                        "bars": chunk_plan.total_bars,
                        "morph_count": morph_count,
                        "position": position,
                        "bpm": decode_bpm,
                    },
                    "status": "decoded-morph-real",
                },
                warnings=run_warnings,
                approximations=run_approximations,
            )
            results.append(
                MorphResult(
                    result_id=f"{position:02d}-of-{morph_count:02d}",
                    position=position,
                    interpolation_position=alphas[position_index],
                    chunk_count=len(chunk_plan.chunks),
                    decoded_output=decoded_output,
                    encoded_chunks=per_position_chunk_payloads[position_index],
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
