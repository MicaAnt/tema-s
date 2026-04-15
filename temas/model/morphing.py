"""Contracts and helpers for adapter-owned morph runs."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import ceil
from typing import Any
from uuid import uuid4

from temas.midi.analysis import DEFAULT_SEGMENT_BARS
from temas.midi.types import ApproximationNote, DecodeResult, EncodeResult, SourcePair, WarningRecord


@dataclass(slots=True)
class MorphChunk:
    chunk_index: int
    start_bar: int
    end_bar: int
    label: str


@dataclass(slots=True)
class MorphChunkPlan:
    native_segment_bars: int
    total_bars: int
    chunks: list[MorphChunk] = field(default_factory=list)
    uses_chunking: bool = False


@dataclass(slots=True)
class MorphResult:
    result_id: str
    position: int
    interpolation_position: float
    chunk_count: int
    decoded_output: DecodeResult
    encoded_chunks: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)


@dataclass(slots=True)
class MorphRun:
    run_id: str
    source_pair: SourcePair
    morph_count: int
    results: list[MorphResult] = field(default_factory=list)
    warnings: list[WarningRecord] = field(default_factory=list)
    approximations: list[ApproximationNote] = field(default_factory=list)
    chunk_plan: MorphChunkPlan | None = None


def determine_total_bars(pair: SourcePair) -> int:
    return max(
        int(pair.source_a.metadata.get("segment_bars", DEFAULT_SEGMENT_BARS)),
        int(pair.source_b.metadata.get("segment_bars", DEFAULT_SEGMENT_BARS)),
    )


def build_chunk_plan(pair: SourcePair, native_segment_bars: int = DEFAULT_SEGMENT_BARS) -> MorphChunkPlan:
    total_bars = determine_total_bars(pair)
    chunk_total = max(1, ceil(total_bars / native_segment_bars))
    chunks = [
        MorphChunk(
            chunk_index=index,
            start_bar=index * native_segment_bars + 1,
            end_bar=min((index + 1) * native_segment_bars, total_bars),
            label=f"bars {index * native_segment_bars + 1}-{min((index + 1) * native_segment_bars, total_bars)}",
        )
        for index in range(chunk_total)
    ]
    return MorphChunkPlan(
        native_segment_bars=native_segment_bars,
        total_bars=total_bars,
        chunks=chunks,
        uses_chunking=chunk_total > 1,
    )


def build_run_approximations(plan: MorphChunkPlan) -> list[ApproximationNote]:
    if not plan.uses_chunking:
        return []
    return [
        ApproximationNote(
            code="chunked-morph-concatenation",
            message="Longer-than-native material used a 2-bar chunking/concatenation workflow.",
            detail=(
                f"Generated results were assembled from {len(plan.chunks)} local chunks because "
                f"the analyzed material spans {plan.total_bars} bars beyond the native "
                f"{plan.native_segment_bars}-bar scope."
            ),
        )
    ]


def merge_source_warnings(pair: SourcePair) -> list[WarningRecord]:
    return [*pair.source_a.warnings, *pair.source_b.warnings]


def merge_source_approximations(pair: SourcePair) -> list[ApproximationNote]:
    return [*pair.source_a.approximations, *pair.source_b.approximations]


def interpolate_chunk_payload(
    encoded_a: EncodeResult,
    encoded_b: EncodeResult,
    *,
    chunk: MorphChunk,
    position: int,
    morph_count: int,
) -> dict[str, Any]:
    interpolation_position = position / (morph_count + 1)
    symbolic_notes = [
        {
            "pitch": 60 + position + chunk.chunk_index,
            "start_step": chunk.chunk_index * 16,
            "duration_steps": 8,
            "velocity": 90,
        },
        {
            "pitch": 67 + position + chunk.chunk_index,
            "start_step": chunk.chunk_index * 16 + 8,
            "duration_steps": 8,
            "velocity": 84,
        },
    ]
    return {
        "chunk_index": chunk.chunk_index,
        "chunk_label": chunk.label,
        "chunk_bar_range": [chunk.start_bar, chunk.end_bar],
        "interpolation_position": interpolation_position,
        "position": position,
        "source_ids": [encoded_a.source_id, encoded_b.source_id],
        "source_names": [
            encoded_a.payload.get("original_name"),
            encoded_b.payload.get("original_name"),
        ],
        "symbolic_notes": symbolic_notes,
        "symbolic_summary": {
            "note_count": len(symbolic_notes),
            "bar_span": chunk.end_bar - chunk.start_bar + 1,
            "native_segment_bars": DEFAULT_SEGMENT_BARS,
        },
    }


def build_chunk_encoded_result(
    encoded_a: EncodeResult,
    encoded_b: EncodeResult,
    *,
    chunk: MorphChunk,
    position: int,
    morph_count: int,
) -> EncodeResult:
    payload = {
        "source_id": f"morph-{position}",
        "decoded_from": [encoded_a.payload, encoded_b.payload],
        "morph_family_position": position,
        "morph_count": morph_count,
        "chunk": interpolate_chunk_payload(
            encoded_a,
            encoded_b,
            chunk=chunk,
            position=position,
            morph_count=morph_count,
        ),
        "status": "encoded-morph-placeholder",
    }
    return EncodeResult(
        source_id=encoded_a.source_id,
        payload=payload,
        warnings=[*encoded_a.warnings, *encoded_b.warnings],
        approximations=[*encoded_a.approximations, *encoded_b.approximations],
    )


def concatenate_decoded_chunks(
    decoded_chunks: list[DecodeResult],
    *,
    pair: SourcePair,
    morph_count: int,
    position: int,
    plan: MorphChunkPlan,
) -> DecodeResult:
    symbolic_notes: list[dict[str, Any]] = []
    for decoded in decoded_chunks:
        chunk_payload = decoded.payload["decoded_from"]["chunk"]
        for note in chunk_payload["symbolic_notes"]:
            symbolic_notes.append(dict(note))

    payload = {
        "source_pair": {
            "source_a": pair.source_a.original_name,
            "source_b": pair.source_b.original_name,
        },
        "decoded_chunks": [chunk.payload for chunk in decoded_chunks],
        "symbolic_notes": symbolic_notes,
        "symbolic_summary": {
            "note_count": len(symbolic_notes),
            "chunk_count": len(decoded_chunks),
            "bars": plan.total_bars,
            "morph_count": morph_count,
            "position": position,
        },
        "status": "decoded-morph-placeholder",
    }
    return DecodeResult(
        source_id="source_a",
        payload=payload,
        warnings=[warning for decoded in decoded_chunks for warning in decoded.warnings],
        approximations=[note for decoded in decoded_chunks for note in decoded.approximations],
    )


def new_run_id() -> str:
    return f"morph-run-{uuid4().hex[:8]}"
