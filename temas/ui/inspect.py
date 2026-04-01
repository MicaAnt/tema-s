"""Inspection helpers for Phase 1 encode/decode output."""

from __future__ import annotations

from temas.midi.types import DecodeResult, WarningRecord

from .view_models import InspectionSummary



def flatten_warnings(records: list[WarningRecord]) -> str:
    """Format warnings as short UI-friendly lines."""

    if not records:
        return "No warnings."
    lines = [f"- [{record.stage}] {record.message}" for record in records]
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
