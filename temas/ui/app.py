"""Phase 1 laboratory shell for TEMA-S."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import gradio as gr
except ImportError:  # pragma: no cover - exercised indirectly in tests
    gr = None

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter

from .inspect import flatten_warnings, render_inspection_text
from .layout import build_footer_text, build_header_text, build_section_titles
from .view_models import PhaseOneSession

FLOW_LABELS = build_section_titles()


@dataclass(slots=True)
class FallbackLabApp:
    """Import-safe stand-in when Gradio is unavailable in the environment."""

    title: str
    flow_labels: tuple[str, str, str, str]
    header_text: str
    footer_text: str
    warning_panel_title: str = "Warnings"
    inspect_panel_title: str = "Inspect"
    language: str = "en"



def analyze_and_reconstruct(
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    weights_path: str | Path | None = None,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> PhaseOneSession:
    """Run the Phase 1 flow through intake, warnings, and adapter reconstruction."""

    pair = load_two_sources(source_a_path, source_b_path, metadata_a=metadata_a, metadata_b=metadata_b)
    adapter = TemaSModelAdapter().load_model(weights_path)

    decoded_results = []
    warnings = []
    for source in (pair.source_a, pair.source_b):
        warnings.extend(source.warnings)
        encoded = adapter.encode(source)
        decoded_results.append(adapter.decode(encoded))

    return PhaseOneSession(
        pair=pair,
        decoded_results=decoded_results,
        warnings=warnings,
        credits_text=build_footer_text(),
    )



def present_session(session: PhaseOneSession) -> tuple[str, str]:
    """Convert a session into warning and inspection panel text."""

    warning_text = flatten_warnings(session.warnings)
    inspection_text = render_inspection_text(session.decoded_results)
    return warning_text, inspection_text



def build_lab_app() -> Any:
    """Build the Gradio lab shell, or a fallback import-safe shell if missing."""

    header_text = build_header_text()
    footer_text = build_footer_text()

    if gr is None:
        return FallbackLabApp(
            title="TEMA-S",
            flow_labels=FLOW_LABELS,
            header_text=header_text,
            footer_text=footer_text,
        )

    with gr.Blocks(title="TEMA-S") as app:
        gr.Markdown(header_text)

        with gr.Tab(FLOW_LABELS[0]):
            source_a = gr.Textbox(label="Source A MIDI path")
            source_b = gr.Textbox(label="Source B MIDI path")
            weights = gr.Textbox(label="Weights path", value="")
        with gr.Tab(FLOW_LABELS[1]):
            run_button = gr.Button("Run encode/decode")
        with gr.Tab(FLOW_LABELS[2]):
            warnings_box = gr.Markdown(label="Warnings")
        with gr.Tab(FLOW_LABELS[3]):
            inspect_box = gr.Markdown(label="Inspect")

        def _run(source_a_value: str, source_b_value: str, weights_value: str):
            session = analyze_and_reconstruct(
                source_a_value,
                source_b_value,
                weights_path=weights_value or None,
            )
            return present_session(session)

        run_button.click(_run, inputs=[source_a, source_b, weights], outputs=[warnings_box, inspect_box])
        gr.Markdown(footer_text)
    return app
