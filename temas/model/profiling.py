"""Profiling helpers for Phase 02 performance investigation."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter
from temas.model.decode import decode_symbolic_notes
from temas.model.features import prepare_model_inputs
from temas.model.latents import chunk_features, encode_chunk, interpolate_latents
from temas.model.morphing import build_chunk_plan
from temas.ui.app import build_compare_payload, render_result_audio_by_index
from temas.ui.view_models import MorphWorkbenchSession


@dataclass(slots=True)
class StageTiming:
    name: str
    seconds: float
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ProfileReport:
    label: str
    timings: list[StageTiming] = field(default_factory=list)

    @property
    def total_seconds(self) -> float:
        return sum(item.seconds for item in self.timings)

    def as_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "total_seconds": round(self.total_seconds, 6),
            "stages": [
                {"name": item.name, "seconds": round(item.seconds, 6), "meta": dict(item.meta)}
                for item in self.timings
            ],
        }


def profile_notebook_like_path(
    source_a: str,
    source_b: str,
    *,
    morph_count: int,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
    weights_path: str | None = None,
) -> ProfileReport:
    report = ProfileReport(label="notebook-like")

    started = perf_counter()
    pair = load_two_sources(source_a, source_b, metadata_a=metadata_a, metadata_b=metadata_b)
    report.timings.append(StageTiming("intake", perf_counter() - started))

    started = perf_counter()
    adapter = TemaSModelAdapter().load_model(weights_path)
    report.timings.append(StageTiming("load_model", perf_counter() - started))

    started = perf_counter()
    features_a = prepare_model_inputs(pair.source_a)
    features_b = prepare_model_inputs(pair.source_b)
    report.timings.append(
        StageTiming(
            "prepare_features",
            perf_counter() - started,
            meta={
                "beats_a": int(features_a.metadata.get("prepared_beat_count", 0)),
                "beats_b": int(features_b.metadata.get("prepared_beat_count", 0)),
            },
        )
    )

    started = perf_counter()
    chunk_plan = build_chunk_plan(pair)
    report.timings.append(StageTiming("build_chunk_plan", perf_counter() - started, meta={"chunk_count": len(chunk_plan.chunks)}))

    started = perf_counter()
    encoded_pairs = []
    for chunk in chunk_plan.chunks:
        source_a_chunk = chunk_features(features_a, chunk)
        source_b_chunk = chunk_features(features_b, chunk)
        encoded_pairs.append((encode_chunk(adapter.model_handle, source_a_chunk), encode_chunk(adapter.model_handle, source_b_chunk)))
    report.timings.append(StageTiming("encode_chunks_once", perf_counter() - started, meta={"chunk_count": len(encoded_pairs)}))

    for position in range(1, morph_count + 1):
        alpha = position / (morph_count + 1)
        started = perf_counter()
        total_symbolic = 0
        for latents_a, latents_b in encoded_pairs:
            z_chd, z_txt = interpolate_latents(latents_a, latents_b, alpha=alpha)
            decoded = decode_symbolic_notes(adapter.model_handle, z_chd, z_txt)
            total_symbolic += len(decoded["symbolic_notes"])
        report.timings.append(StageTiming(f"decode_family_member_{position}", perf_counter() - started, meta={"alpha": round(alpha, 6), "symbolic_notes": total_symbolic}))

    return report


def profile_app_like_path(
    source_a: str,
    source_b: str,
    *,
    morph_count: int,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
    weights_path: str | None = None,
) -> ProfileReport:
    report = ProfileReport(label="app-like")

    started = perf_counter()
    pair = load_two_sources(source_a, source_b, metadata_a=metadata_a, metadata_b=metadata_b)
    report.timings.append(StageTiming("intake", perf_counter() - started))

    started = perf_counter()
    adapter = TemaSModelAdapter().load_model(weights_path)
    report.timings.append(StageTiming("load_model", perf_counter() - started))

    started = perf_counter()
    run = adapter.morph(pair, morph_count=morph_count)
    report.timings.append(StageTiming("adapter.morph", perf_counter() - started, meta={"results": len(run.results)}))

    started = perf_counter()
    session = MorphWorkbenchSession(pair=pair)
    session.append_run(run)
    report.timings.append(StageTiming("append_run_build_previews", perf_counter() - started, meta={"runs": len(session.runs)}))

    started = perf_counter()
    rebuilt = build_compare_payload(session, run_id=session.selected_run_id, result_id=session.selected_result_id)
    report.timings.append(StageTiming("build_compare_payload", perf_counter() - started, meta={"result_choices": len(rebuilt.result_choices)}))

    started = perf_counter()
    audio = render_result_audio_by_index(session, run_id=session.selected_run_id, result_index=0)
    report.timings.append(StageTiming("render_first_result_audio", perf_counter() - started, meta={"audio_ready": bool(audio)}))

    return report


def compare_app_and_notebook_paths(
    source_a: str,
    source_b: str,
    *,
    morph_count: int,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
    weights_path: str | None = None,
) -> dict[str, Any]:
    notebook_like = profile_notebook_like_path(source_a, source_b, morph_count=morph_count, metadata_a=metadata_a, metadata_b=metadata_b, weights_path=weights_path)
    app_like = profile_app_like_path(source_a, source_b, morph_count=morph_count, metadata_a=metadata_a, metadata_b=metadata_b, weights_path=weights_path)
    return {
        "notebook_like": notebook_like.as_dict(),
        "app_like": app_like.as_dict(),
        "delta_seconds": round(app_like.total_seconds - notebook_like.total_seconds, 6),
    }
