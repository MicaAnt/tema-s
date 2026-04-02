"""Phase 2 morphing workbench shell for TEMA-S."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import gradio as gr
except ImportError:  # pragma: no cover - exercised indirectly in tests
    gr = None

from temas.midi.intake import load_two_sources
from temas.midi.types import ApproximationNote, SourcePair
from temas.model.adapter import TemaSModelAdapter

from .inspect import flatten_warnings
from .layout import (
    AUDIO_PANEL_TITLE,
    COMPARE_PANEL_TITLE,
    EMPTY_COMPARE_HEADING,
    FLOW_SECTIONS,
    INSPECT_PANEL_TITLE,
    LOAD_SESSION_LABEL,
    MORPH_PANEL_TITLE,
    PIANO_ROLL_PANEL_TITLE,
    PRIMARY_CTA_LABEL,
    RESULT_SELECTOR_LABEL,
    RUN_SELECTOR_LABEL,
    SAVE_SESSION_LABEL,
    SESSION_PANEL_TITLE,
    WARNING_PANEL_TITLE,
    build_compare_empty_state,
    build_footer_text,
    build_header_text,
    build_section_titles,
    build_unsaved_session_text,
)
from .session_store import load_session, save_session
from .view_models import MorphResultViewModel, MorphRunViewModel, MorphWorkbenchSession, PhaseOneSession

FLOW_LABELS = build_section_titles()


@dataclass(slots=True)
class CompareSurfacePayload:
    """UI-ready compare surface data for a selected morph result."""

    run_choices: list[str] = field(default_factory=list)
    result_choices: list[str] = field(default_factory=list)
    selected_run: str | None = None
    selected_result: str | None = None
    run_header: str = build_compare_empty_state()
    approximation_text: str = "Approximation notes: none."
    piano_roll_label: str = PIANO_ROLL_PANEL_TITLE
    audio_label: str = AUDIO_PANEL_TITLE
    piano_roll_plot: Any | None = None
    audio_value: Any | None = None
    warning_text: str = "No warnings."
    session_text: str = build_unsaved_session_text(False)


@dataclass(slots=True)
class FallbackLabApp:
    """Import-safe stand-in when Gradio is unavailable in the environment."""

    title: str
    flow_labels: tuple[str, str, str, str]
    header_text: str
    footer_text: str
    warning_panel_title: str = WARNING_PANEL_TITLE
    inspect_panel_title: str = INSPECT_PANEL_TITLE
    primary_cta_label: str = PRIMARY_CTA_LABEL
    compare_panel_title: str = COMPARE_PANEL_TITLE
    session_panel_title: str = SESSION_PANEL_TITLE
    save_session_label: str = SAVE_SESSION_LABEL
    load_session_label: str = LOAD_SESSION_LABEL
    compare_surface_labels: tuple[str, str] = (PIANO_ROLL_PANEL_TITLE, AUDIO_PANEL_TITLE)
    language: str = "en"


def analyze_and_reconstruct(
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    weights_path: str | Path | None = None,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> PhaseOneSession:
    """Keep the original Phase 1 shell orchestration import-safe for older tests."""

    pair = load_two_sources(source_a_path, source_b_path, metadata_a=metadata_a, metadata_b=metadata_b)
    adapter = TemaSModelAdapter().load_model(weights_path)

    warnings = [*pair.source_a.warnings, *pair.source_b.warnings]
    decoded_results = [adapter.decode(adapter.encode(pair.source_a)), adapter.decode(adapter.encode(pair.source_b))]
    return PhaseOneSession(
        pair=pair,
        decoded_results=decoded_results,
        warnings=warnings,
        credits_text=build_footer_text(),
    )


def _load_pair(
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> SourcePair:
    return load_two_sources(source_a_path, source_b_path, metadata_a=metadata_a, metadata_b=metadata_b)


def _ensure_session(session: MorphWorkbenchSession | None) -> MorphWorkbenchSession:
    return session if isinstance(session, MorphWorkbenchSession) else MorphWorkbenchSession()


def _resolve_pair_for_morph(
    session: MorphWorkbenchSession,
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> SourcePair:
    if session.pair is not None:
        return session.pair
    return _load_pair(source_a_path, source_b_path, metadata_a=metadata_a, metadata_b=metadata_b)


def _run_header(run: MorphRunViewModel, result: MorphResultViewModel) -> str:
    chunking_note = "2-bar chunking/concatenation approximation active." if run.chunking_used else "Native local scope."
    return (
        f"### {run.source_a_name} -> {run.source_b_name}\n\n"
        f"- Run ID: `{run.run_id}`\n"
        f"- Intermediates: {run.morph_count}\n"
        f"- Selected result: {result.result_id}\n"
        f"- Compare: {PIANO_ROLL_PANEL_TITLE} on the left, {AUDIO_PANEL_TITLE} on the right.\n"
        f"- Approximation note: {chunking_note}"
    )


def _approximation_text(result: MorphResultViewModel) -> str:
    approximations = result.decoded_output.approximations
    if not approximations:
        return "Approximation notes: none."
    lines = ["Approximation notes:"]
    for note in approximations:
        detail = f" ({note.detail})" if note.detail else ""
        lines.append(f"- {note.message}{detail}")
    return "\n".join(lines)


def _audio_output(result: MorphResultViewModel) -> Any | None:
    preview = result.preview.audio
    if preview.status != "ready" or preview.samples is None or preview.sample_rate is None:
        return None
    return (preview.sample_rate, preview.samples)


def _run_choices(session: MorphWorkbenchSession) -> list[str]:
    return [run.run_id for run in session.runs]


def _result_choices(run: MorphRunViewModel | None) -> list[str]:
    if run is None:
        return []
    return [result.result_id for result in run.results]


def _find_run(session: MorphWorkbenchSession, run_id: str | None) -> MorphRunViewModel | None:
    if run_id is None:
        return None
    for run in session.runs:
        if run.run_id == run_id:
            return run
    return None


def _find_result(run: MorphRunViewModel | None, result_id: str | None) -> MorphResultViewModel | None:
    if run is None or result_id is None:
        return None
    for result in run.results:
        if result.result_id == result_id:
            return result
    return None


def build_compare_payload(
    session: MorphWorkbenchSession | None,
    *,
    run_id: str | None = None,
    result_id: str | None = None,
) -> CompareSurfacePayload:
    """Render the selected compare payload from an accumulated workbench session."""

    workbench = _ensure_session(session)
    if not workbench.runs:
        return CompareSurfacePayload(session_text=build_unsaved_session_text(workbench.is_dirty))

    active_run = _find_run(workbench, run_id or workbench.selected_run_id) or workbench.runs[-1]
    active_result = _find_result(active_run, result_id or workbench.selected_result_id) or active_run.results[0]
    workbench.select_result(active_run.run_id, active_result.result_id)

    warnings = [*active_result.decoded_output.warnings]
    return CompareSurfacePayload(
        run_choices=_run_choices(workbench),
        result_choices=_result_choices(active_run),
        selected_run=active_run.run_id,
        selected_result=active_result.result_id,
        run_header=_run_header(active_run, active_result),
        approximation_text=_approximation_text(active_result),
        piano_roll_plot=active_result.preview.piano_roll.figure,
        audio_value=_audio_output(active_result),
        warning_text=flatten_warnings(warnings),
        session_text=build_unsaved_session_text(workbench.is_dirty),
    )


def generate_morph_family(
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    morph_count: int,
    session: MorphWorkbenchSession | None = None,
    weights_path: str | Path | None = None,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> tuple[MorphWorkbenchSession, CompareSurfacePayload]:
    """Generate and append one morph family, reusing the loaded pair when available."""

    workbench = _ensure_session(session)
    pair = _resolve_pair_for_morph(
        workbench,
        source_a_path,
        source_b_path,
        metadata_a=metadata_a,
        metadata_b=metadata_b,
    )
    adapter = TemaSModelAdapter().load_model(weights_path)
    run = adapter.morph(pair, morph_count=morph_count)
    workbench.append_run(run)
    return workbench, build_compare_payload(workbench)


def save_workbench_session(
    session: MorphWorkbenchSession | None,
    destination: str | Path,
) -> tuple[MorphWorkbenchSession, str]:
    """Persist the current workbench session and return updated save-state text."""

    workbench = _ensure_session(session)
    if not workbench.runs:
        return workbench, "No morph runs to save."
    result = save_session(workbench, destination)
    return workbench, f"Saved session to {result.manifest_path}."


def load_workbench_session(destination: str | Path) -> tuple[MorphWorkbenchSession, CompareSurfacePayload]:
    """Restore a saved workbench session and its selected compare payload."""

    result = load_session(destination).session
    payload = build_compare_payload(result)
    return result, payload


def present_session(session: MorphWorkbenchSession | PhaseOneSession) -> tuple[str, str]:
    """Return warning and inspection text for compatibility with older shell tests."""

    if isinstance(session, PhaseOneSession):
        warning_text = flatten_warnings(session.warnings)
        inspection_lines = [
            "Inspection for source_a",
            f"Source A: {session.pair.source_a.original_name}",
            "Inspection for source_b",
            f"Source B: {session.pair.source_b.original_name}",
            f"Decoded placeholders: {len(session.decoded_results)}",
        ]
        return warning_text, "\n".join(inspection_lines)
    payload = build_compare_payload(session)
    inspection = f"{payload.run_header}\n\n{payload.approximation_text}"
    return payload.warning_text, inspection


def _render_gradio() -> Any:
    header_text = build_header_text()
    footer_text = build_footer_text()

    with gr.Blocks(title="TEMA-S") as app:
        session_state = gr.State(MorphWorkbenchSession())
        gr.Markdown(header_text)

        with gr.Tab(FLOW_LABELS[0]):
            source_a = gr.Textbox(label="Source A MIDI path")
            source_b = gr.Textbox(label="Source B MIDI path")
            weights = gr.Textbox(label="Weights path", value="")
        with gr.Tab(FLOW_LABELS[1]):
            morph_count = gr.Slider(label="Intermediate count", minimum=1, maximum=12, step=1, value=3)
            generate_button = gr.Button(PRIMARY_CTA_LABEL, variant="primary")
            morph_status = gr.Markdown("Load Source A and Source B, then generate a morph family.")
        with gr.Tab(FLOW_LABELS[2]):
            run_selector = gr.Dropdown(label=RUN_SELECTOR_LABEL, choices=[])
            result_selector = gr.Dropdown(label=RESULT_SELECTOR_LABEL, choices=[])
            run_header = gr.Markdown(build_compare_empty_state())
            approximation_box = gr.Markdown("Approximation notes: none.")
            warning_box = gr.Markdown("No warnings.")
            with gr.Row():
                with gr.Column():
                    piano_roll = gr.Plot(label=PIANO_ROLL_PANEL_TITLE)
                with gr.Column():
                    audio = gr.Audio(label=AUDIO_PANEL_TITLE)
        with gr.Tab(FLOW_LABELS[3]):
            session_status = gr.Markdown(build_unsaved_session_text(False))
            save_path = gr.Textbox(label="Session directory", value="saved-session")
            with gr.Row():
                save_button = gr.Button(SAVE_SESSION_LABEL)
                load_button = gr.Button(LOAD_SESSION_LABEL)

        def _generate(
            current_session: MorphWorkbenchSession,
            source_a_value: str,
            source_b_value: str,
            weights_value: str,
            morph_count_value: int,
        ):
            updated_session, payload = generate_morph_family(
                source_a_value,
                source_b_value,
                morph_count=int(morph_count_value),
                session=current_session,
                weights_path=weights_value or None,
            )
            return (
                updated_session,
                gr.update(choices=payload.run_choices, value=payload.selected_run),
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_text,
                payload.piano_roll_plot,
                payload.audio_value,
                payload.session_text,
                f"{PRIMARY_CTA_LABEL}: {len(updated_session.runs)} morph famil{'y' if len(updated_session.runs) == 1 else 'ies'} ready.",
            )

        def _select_run(current_session: MorphWorkbenchSession, run_id: str):
            payload = build_compare_payload(current_session, run_id=run_id)
            return (
                current_session,
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_text,
                payload.piano_roll_plot,
                payload.audio_value,
                payload.session_text,
            )

        def _select_result(current_session: MorphWorkbenchSession, run_id: str, result_id: str):
            payload = build_compare_payload(current_session, run_id=run_id, result_id=result_id)
            return (
                current_session,
                payload.run_header,
                payload.approximation_text,
                payload.warning_text,
                payload.piano_roll_plot,
                payload.audio_value,
                payload.session_text,
            )

        def _save(current_session: MorphWorkbenchSession, destination: str):
            updated_session, status = save_workbench_session(current_session, destination)
            return updated_session, status

        def _load(destination: str):
            loaded_session, payload = load_workbench_session(destination)
            return (
                loaded_session,
                gr.update(choices=payload.run_choices, value=payload.selected_run),
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_text,
                payload.piano_roll_plot,
                payload.audio_value,
                payload.session_text,
                f"{LOAD_SESSION_LABEL}: restored {len(loaded_session.runs)} morph famil{'y' if len(loaded_session.runs) == 1 else 'ies'}.",
            )

        generate_button.click(
            _generate,
            inputs=[session_state, source_a, source_b, weights, morph_count],
            outputs=[
                session_state,
                run_selector,
                result_selector,
                run_header,
                approximation_box,
                warning_box,
                piano_roll,
                audio,
                session_status,
                morph_status,
            ],
        )
        run_selector.change(
            _select_run,
            inputs=[session_state, run_selector],
            outputs=[
                session_state,
                result_selector,
                run_header,
                approximation_box,
                warning_box,
                piano_roll,
                audio,
                session_status,
            ],
        )
        result_selector.change(
            _select_result,
            inputs=[session_state, run_selector, result_selector],
            outputs=[session_state, run_header, approximation_box, warning_box, piano_roll, audio, session_status],
        )
        save_button.click(_save, inputs=[session_state, save_path], outputs=[session_state, session_status])
        load_button.click(
            _load,
            inputs=[save_path],
            outputs=[
                session_state,
                run_selector,
                result_selector,
                run_header,
                approximation_box,
                warning_box,
                piano_roll,
                audio,
                session_status,
                morph_status,
            ],
        )
        gr.Markdown(footer_text)
    return app


def build_lab_app() -> Any:
    """Build the Gradio workbench, or a fallback shell if Gradio is unavailable."""

    header_text = build_header_text()
    footer_text = build_footer_text()

    if gr is None:
        return FallbackLabApp(
            title="TEMA-S",
            flow_labels=FLOW_LABELS,
            header_text=header_text,
            footer_text=footer_text,
        )
    return _render_gradio()
