"""Inspection helpers for Phase 1 decode results and Phase 2 morph previews."""

from __future__ import annotations

from temas.model.morphing import MorphResult, MorphRun
from temas.model.preview import build_preview_artifacts
from temas.midi.types import DecodeResult, WarningRecord

from .view_models import InspectionSummary



def flatten_warnings(records: list[WarningRecord]) -> str:
    """Format warnings as short UI-friendly lines."""

    if not records:
        return "No warnings."
    lines = []
    for record in records:
        source_prefix = f"{record.source_label}: " if record.source_label else ""
        detail = f" ({record.detail})" if record.detail else ""
        lines.append(f"- [{record.stage}] {source_prefix}{record.message}{detail}")
    return "\n".join(lines)



def summarize_decode_result(decoded: DecodeResult) -> InspectionSummary:
    """Turn a decode result into a compact inspection summary."""

    payload = decoded.payload
    source_name = payload.get("decoded_from", {}).get("original_name", decoded.source_id)
    lines = [
        f"Source: {source_name}",
        f"Status: {payload.get('status', 'unknown')}",
        f"Warnings carried: {len(decoded.warnings)}",
        f"Approximation notes: {len(decoded.approximations)}",
    ]
    return InspectionSummary(
        source_id=decoded.source_id,
        title=f"Inspection for {decoded.source_id}",
        lines=lines,
    )



def render_inspection_text(results: list[DecodeResult]) -> str:
    """Render all inspection summaries into one text block for the shell."""

    if not results:
        return "No decoded material yet."
    blocks = []
    for result in results:
        summary = summarize_decode_result(result)
        blocks.append(summary.title)
        blocks.extend(summary.lines)
    return "\n".join(blocks)


def summarize_morph_result(result: MorphResult) -> InspectionSummary:
    """Render compact preview-aware result metadata for the workbench."""

    artifacts = build_preview_artifacts(result)
    return InspectionSummary(
        source_id=result.decoded_output.source_id,
        title=f"Morph result {result.result_id}",
        lines=[
            *artifacts.summary_lines,
            f"Warnings carried: {len(result.warnings)}",
            f"Approximation notes: {len(result.approximations)}",
        ],
    )


def summarize_morph_run(run: MorphRun) -> InspectionSummary:
    """Render run-level summary lines for accumulated morph families."""

    lines = [
        f"Run ID: {run.run_id}",
        f"Sources: {run.source_pair.source_a.original_name} -> {run.source_pair.source_b.original_name}",
        f"Intermediates: {run.morph_count}",
        f"Chunking: {'yes' if run.chunk_plan and run.chunk_plan.uses_chunking else 'no'}",
        f"Warnings carried: {len(run.warnings)}",
        f"Approximation notes: {len(run.approximations)}",
    ]
    return InspectionSummary(source_id=run.source_pair.source_a.source_id, title="Morph run", lines=lines)
