"""Phase 2 morphing workbench shell for TEMA-S."""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from tempfile import gettempdir
from time import perf_counter
from typing import Any
import wave

import numpy as np

try:
    import gradio as gr
except ImportError:  # pragma: no cover - exercised indirectly in tests
    gr = None

from temas.midi.intake import load_two_sources
from temas.midi.types import ApproximationNote, SourcePair
from temas.model.adapter import TemaSModelAdapter
from temas.model.preview import build_audio_from_source, build_audio_from_symbolic_notes, write_symbolic_midi_file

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
MAX_RENDER_SLOTS = 12


@dataclass(slots=True)
class CompareSurfacePayload:
    """UI-ready compare surface data for a selected morph result."""

    run_choices: list[str] = field(default_factory=list)
    result_choices: list[str] = field(default_factory=list)
    selected_run: str | None = None
    selected_result: str | None = None
    run_header: str = build_compare_empty_state()
    approximation_text: str = "Approximation notes: none."
    source_a_header: str = "Source A"
    source_b_header: str = "Source B"
    source_a_plot: Any | None = None
    source_b_plot: Any | None = None
    source_a_midi_html: str = "<em>No MIDI available.</em>"
    source_b_midi_html: str = "<em>No MIDI available.</em>"
    selected_midi_path: str | None = None
    selected_midi_html: str = "<em>No MIDI available.</em>"
    selected_midi_label: str = "Selected MIDI export"
    piano_roll_label: str = PIANO_ROLL_PANEL_TITLE
    audio_label: str = AUDIO_PANEL_TITLE
    piano_roll_plot: Any | None = None
    audio_value: Any | None = None
    family_html: str = "<p>No morph family loaded yet.</p>"
    warning_text: str = "No warnings."
    warning_html: str = "<div><strong>No warnings.</strong></div>"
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


def _pair_matches_request(
    pair: SourcePair | None,
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> bool:
    if pair is None:
        return False
    requested_a = Path(source_a_path)
    requested_b = Path(source_b_path)
    return (
        pair.source_a.path == requested_a
        and pair.source_b.path == requested_b
        and pair.source_a.metadata == dict(metadata_a or {})
        and pair.source_b.metadata == dict(metadata_b or {})
    )


def _resolve_pair_for_morph(
    session: MorphWorkbenchSession,
    source_a_path: str | Path,
    source_b_path: str | Path,
    *,
    metadata_a: dict[str, Any] | None = None,
    metadata_b: dict[str, Any] | None = None,
) -> SourcePair:
    if _pair_matches_request(
        session.pair,
        source_a_path,
        source_b_path,
        metadata_a=metadata_a,
        metadata_b=metadata_b,
    ):
        return session.pair
    return _load_pair(source_a_path, source_b_path, metadata_a=metadata_a, metadata_b=metadata_b)


def _run_header(run: MorphRunViewModel, result: MorphResultViewModel) -> str:
    chunking_note = "2-bar chunking/concatenation approximation active." if run.chunking_used else "Native local scope."
    return (
        f"### {run.source_a_name} -> {run.source_b_name}\n\n"
        f"- Run ID: `{run.run_id}`\n"
        f"- Intermediates: {run.morph_count}\n"
        f"- Selected result: {result.result_id}\n"
        f"- Family overview: all intermediates are shown below.\n"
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


def _warning_html(text: str) -> str:
    if text == "No warnings.":
        return (
            '<div style="padding:12px;border:2px solid #2f6f3c;background:#effaf1;'
            'color:#142015;border-radius:8px;">'
            '<strong style="color:#142015;">No warnings.</strong></div>'
        )
    return (
        '<div style="padding:12px;border:3px solid #9f2f21;background:#fff0eb;'
        'color:#22110d;border-radius:8px;">'
        '<strong style="display:block;margin-bottom:8px;color:#22110d;">Warnings</strong>'
        f'<pre style="white-space:pre-wrap;margin:0;font-family:inherit;color:#22110d;">{text}</pre>'
        "</div>"
    )


def _family_html(run: MorphRunViewModel) -> str:
    return (
        f"<h3>{run.source_a_name} -&gt; {run.source_b_name}</h3>"
        f"<p>Run <code>{run.run_id}</code> with {run.morph_count} intermediates. "
        "Use the result cards below: each card has its own piano roll, MIDI action, render button, and audio output.</p>"
    )


def _piano_roll_img_tag(result: MorphResultViewModel) -> str:
    image_bytes = result.preview.piano_roll.image_bytes
    if not image_bytes:
        return "<em>Piano roll unavailable.</em>"
    encoded = base64.b64encode(image_bytes).decode("ascii")
    return f'<img alt="{result.result_id} piano roll" style="max-width:100%;height:auto;border:1px solid #ddd;" src="data:image/png;base64,{encoded}" />'


def _midi_action_tag(midi_path: str | None, filename: str) -> str:
    if not midi_path:
        return '<button disabled style="padding:8px 12px;">Download MIDI</button>'
    midi_bytes = Path(midi_path).read_bytes()
    encoded = base64.b64encode(midi_bytes).decode("ascii")
    return (
        f'<a download="{filename}" href="data:audio/midi;base64,{encoded}" '
        'style="display:inline-block;padding:8px 12px;border:1px solid #444;border-radius:6px;text-decoration:none;color:inherit;">'
        "Download MIDI"
        "</a>"
    )


def _render_slot_updates(run: MorphRunViewModel | None) -> list[Any]:
    updates: list[Any] = []
    results = run.results if run is not None else []
    for index in range(MAX_RENDER_SLOTS):
        if index < len(results):
            result = results[index]
            midi_path = _selected_midi_path(run.run_id, result) if run is not None else None
            title = (
                f"### {result.result_id}\n\n"
                f"- Interpolation: `{result.interpolation_position:.3f}`\n"
                f"- Warnings: `{result.warnings_count}`\n"
                f"- Approximations: `{result.approximation_count}`"
            )
            label = f"Render Audio: {result.result_id}"
            updates.extend(
                [
                    gr.update(value=title, visible=True),
                    gr.update(value=result.preview.piano_roll.figure, visible=True),
                    gr.update(value=_midi_action_tag(midi_path, f"{run.run_id}-{result.result_id}.mid"), visible=True),
                    gr.update(value=label, visible=True),
                    gr.update(value=None, visible=True),
                ]
            )
        else:
            updates.extend(
                [
                    gr.update(value=f"### Morph {index + 1:02d}", visible=False),
                    gr.update(value=None, visible=False),
                    gr.update(value="<em>No MIDI available.</em>", visible=False),
                    gr.update(value=f"Render Audio: {index + 1:02d}", visible=False),
                    gr.update(value=None, visible=False),
                ]
            )
    return updates


def _samples_to_wav_bytes(samples: np.ndarray, sample_rate: int) -> bytes:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767).astype(np.int16)
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm.tobytes())
    return buffer.getvalue()


def _selected_midi_path(run_id: str, result: MorphResultViewModel) -> str | None:
    symbolic_notes = list(result.decoded_output.payload.get("symbolic_notes", []))
    if not symbolic_notes:
        return None
    target = Path(gettempdir()) / "tema-s-downloads" / f"{run_id}-{result.result_id}.mid"
    midi_path = write_symbolic_midi_file(symbolic_notes, target)
    return str(midi_path) if midi_path is not None else None


def _source_midi_html(session: MorphWorkbenchSession, source_id: str) -> str:
    preview = session.source_previews.get(source_id)
    source = getattr(session.pair, source_id) if session.pair is not None else None
    if preview is None or source is None:
        return "<em>No MIDI available.</em>"
    filename = source.path.name
    if preview.midi_bytes is None:
        return '<button disabled style="padding:8px 12px;">Download MIDI</button>'
    encoded = base64.b64encode(preview.midi_bytes).decode("ascii")
    return (
        f'<a download="{filename}" href="data:audio/midi;base64,{encoded}" '
        'style="display:inline-block;padding:8px 12px;border:1px solid #444;border-radius:6px;text-decoration:none;color:inherit;">'
        "Download MIDI"
        "</a>"
    )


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
    source_a_preview = workbench.source_previews.get("source_a")
    source_b_preview = workbench.source_previews.get("source_b")
    warning_text = flatten_warnings(warnings)
    selected_midi_path = _selected_midi_path(active_run.run_id, active_result)
    return CompareSurfacePayload(
        run_choices=_run_choices(workbench),
        result_choices=_result_choices(active_run),
        selected_run=active_run.run_id,
        selected_result=active_result.result_id,
        run_header=_run_header(active_run, active_result),
        approximation_text=_approximation_text(active_result),
        source_a_header=f"Source A: {active_run.source_a_name}",
        source_b_header=f"Source B: {active_run.source_b_name}",
        source_a_plot=source_a_preview.piano_roll.figure if source_a_preview else None,
        source_b_plot=source_b_preview.piano_roll.figure if source_b_preview else None,
        source_a_midi_html=_source_midi_html(workbench, "source_a"),
        source_b_midi_html=_source_midi_html(workbench, "source_b"),
        selected_midi_path=selected_midi_path,
        selected_midi_html=_midi_action_tag(selected_midi_path, f"{active_run.run_id}-{active_result.result_id}.mid"),
        piano_roll_plot=active_result.preview.piano_roll.figure,
        audio_value=None,
        family_html=_family_html(active_run),
        warning_text=warning_text,
        warning_html=_warning_html(warning_text),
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


def render_selected_result_audio(
    session: MorphWorkbenchSession | None,
    *,
    run_id: str | None = None,
    result_id: str | None = None,
) -> Any | None:
    workbench = _ensure_session(session)
    active_run = _find_run(workbench, run_id or workbench.selected_run_id) or (workbench.runs[-1] if workbench.runs else None)
    active_result = _find_result(active_run, result_id or workbench.selected_result_id) if active_run is not None else None
    if active_result is None:
        return None
    preview = build_audio_from_symbolic_notes(list(active_result.decoded_output.payload.get("symbolic_notes", [])))
    if preview.status != "ready" or preview.samples is None or preview.sample_rate is None:
        return None
    return (preview.sample_rate, preview.samples)


def render_result_audio_by_index(
    session: MorphWorkbenchSession | None,
    *,
    run_id: str | None = None,
    result_index: int,
) -> Any | None:
    workbench = _ensure_session(session)
    active_run = _find_run(workbench, run_id or workbench.selected_run_id) or (workbench.runs[-1] if workbench.runs else None)
    if active_run is None or result_index < 0 or result_index >= len(active_run.results):
        return None
    active_result = active_run.results[result_index]
    workbench.select_result(active_run.run_id, active_result.result_id)
    preview = build_audio_from_symbolic_notes(list(active_result.decoded_output.payload.get("symbolic_notes", [])))
    if preview.status != "ready" or preview.samples is None or preview.sample_rate is None:
        return None
    return (preview.sample_rate, preview.samples)


def render_source_audio(session: MorphWorkbenchSession | None, source_id: str) -> Any | None:
    workbench = _ensure_session(session)
    if workbench.pair is None:
        return None
    source = getattr(workbench.pair, source_id, None)
    if source is None:
        return None
    preview = build_audio_from_source(source)
    if preview.status != "ready" or preview.samples is None or preview.sample_rate is None:
        return None
    return (preview.sample_rate, preview.samples)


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
            weights = gr.Textbox(
                label="Weights path (.pt optional override)",
                value="",
                info="Leave blank to use the vendored Wang et al. ISMIR 2020 PolyDis weights inside TEMA-S. You may also pass another compatible .pt checkpoint.",
            )
        with gr.Tab(FLOW_LABELS[1]):
            morph_count = gr.Slider(label="Intermediate count", minimum=1, maximum=12, step=1, value=3)
            generate_button = gr.Button(PRIMARY_CTA_LABEL, variant="primary")
            morph_status = gr.Markdown("Load Source A and Source B, then generate a morph family.")
        with gr.Tab(FLOW_LABELS[2]):
            run_selector = gr.Dropdown(label=RUN_SELECTOR_LABEL, choices=[])
            result_selector = gr.Dropdown(label=RESULT_SELECTOR_LABEL, choices=[])
            run_header = gr.Markdown(build_compare_empty_state())
            approximation_box = gr.Markdown("Approximation notes: none.")
            warning_box = gr.HTML("<div><strong>No warnings.</strong></div>")
            selected_midi = gr.File(label="Selected MIDI export")
            selected_midi_html = gr.HTML("<em>No MIDI available.</em>")
            with gr.Row():
                with gr.Column():
                    source_a_header = gr.Markdown("Source A")
                    source_a_plot = gr.Plot(label=PIANO_ROLL_PANEL_TITLE)
                    source_a_midi = gr.HTML("<em>No MIDI available.</em>")
                    source_a_audio_button = gr.Button("Render Source A Audio")
                    source_a_audio = gr.Audio(label="Source A Audio")
                with gr.Column():
                    source_b_header = gr.Markdown("Source B")
                    source_b_plot = gr.Plot(label=PIANO_ROLL_PANEL_TITLE)
                    source_b_midi = gr.HTML("<em>No MIDI available.</em>")
                    source_b_audio_button = gr.Button("Render Source B Audio")
                    source_b_audio = gr.Audio(label="Source B Audio")
            family_gallery = gr.HTML("<p>No morph family loaded yet.</p>")
            with gr.Accordion("Morph result cards", open=True):
                render_slots: list[tuple[Any, Any, Any, Any, Any]] = []
                for slot_index in range(MAX_RENDER_SLOTS):
                    morph_title = gr.Markdown(f"### Morph {slot_index + 1:02d}", visible=False)
                    with gr.Row():
                        with gr.Column():
                            morph_plot = gr.Plot(label=PIANO_ROLL_PANEL_TITLE, visible=False)
                        with gr.Column():
                            morph_midi = gr.HTML("<em>No MIDI available.</em>", visible=False)
                            render_button = gr.Button(f"Render Audio: {slot_index + 1:02d}", visible=False)
                            render_audio = gr.Audio(label=f"Audio {slot_index + 1:02d}", visible=False)
                    render_slots.append((morph_title, morph_plot, morph_midi, render_button, render_audio))
            with gr.Row():
                with gr.Column():
                    piano_roll = gr.Plot(label=PIANO_ROLL_PANEL_TITLE, visible=False)
                with gr.Column():
                    audio = gr.Audio(label=f"{AUDIO_PANEL_TITLE} (legacy selected result preview)", visible=False)
            render_slot_outputs = [component for slot in render_slots for component in slot]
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
            started = perf_counter()
            updated_session, payload = generate_morph_family(
                source_a_value,
                source_b_value,
                morph_count=int(morph_count_value),
                session=current_session,
                weights_path=weights_value or None,
            )
            elapsed = perf_counter() - started
            return (
                updated_session,
                gr.update(choices=payload.run_choices, value=payload.selected_run),
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_html,
                payload.selected_midi_path,
                payload.selected_midi_html,
                payload.source_a_header,
                payload.source_a_plot,
                payload.source_a_midi_html,
                payload.source_b_header,
                payload.source_b_plot,
                payload.source_b_midi_html,
                payload.family_html,
                payload.piano_roll_plot,
                payload.audio_value,
                *_render_slot_updates(updated_session.runs[-1] if updated_session.runs else None),
                payload.session_text,
                (
                    f"{PRIMARY_CTA_LABEL}: generated {int(morph_count_value)} morph"
                    f"{'' if int(morph_count_value) == 1 else 's'} in {elapsed:.1f}s. "
                    f"{len(updated_session.runs)} morph famil{'y' if len(updated_session.runs) == 1 else 'ies'} ready."
                ),
            )

        def _select_run(current_session: MorphWorkbenchSession, run_id: str):
            payload = build_compare_payload(current_session, run_id=run_id)
            active_run = _find_run(current_session, payload.selected_run)
            return (
                current_session,
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_html,
                payload.selected_midi_path,
                payload.selected_midi_html,
                payload.source_a_header,
                payload.source_a_plot,
                payload.source_a_midi_html,
                payload.source_b_header,
                payload.source_b_plot,
                payload.source_b_midi_html,
                payload.family_html,
                payload.piano_roll_plot,
                payload.audio_value,
                *_render_slot_updates(active_run),
                payload.session_text,
            )

        def _select_result(current_session: MorphWorkbenchSession, run_id: str, result_id: str):
            payload = build_compare_payload(current_session, run_id=run_id, result_id=result_id)
            active_run = _find_run(current_session, payload.selected_run)
            return (
                current_session,
                payload.run_header,
                payload.approximation_text,
                payload.warning_html,
                payload.selected_midi_path,
                payload.selected_midi_html,
                payload.source_a_header,
                payload.source_a_plot,
                payload.source_a_midi_html,
                payload.source_b_header,
                payload.source_b_plot,
                payload.source_b_midi_html,
                payload.family_html,
                payload.piano_roll_plot,
                payload.audio_value,
                *_render_slot_updates(active_run),
                payload.session_text,
            )

        def _save(current_session: MorphWorkbenchSession, destination: str):
            updated_session, status = save_workbench_session(current_session, destination)
            return updated_session, status

        def _load(destination: str):
            loaded_session, payload = load_workbench_session(destination)
            active_run = _find_run(loaded_session, payload.selected_run)
            return (
                loaded_session,
                gr.update(choices=payload.run_choices, value=payload.selected_run),
                gr.update(choices=payload.result_choices, value=payload.selected_result),
                payload.run_header,
                payload.approximation_text,
                payload.warning_html,
                payload.selected_midi_path,
                payload.selected_midi_html,
                payload.source_a_header,
                payload.source_a_plot,
                payload.source_a_midi_html,
                payload.source_b_header,
                payload.source_b_plot,
                payload.source_b_midi_html,
                payload.family_html,
                payload.piano_roll_plot,
                payload.audio_value,
                *_render_slot_updates(active_run),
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
                selected_midi,
                selected_midi_html,
                source_a_header,
                source_a_plot,
                source_a_midi,
                source_b_header,
                source_b_plot,
                source_b_midi,
                family_gallery,
                piano_roll,
                audio,
                *render_slot_outputs,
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
                selected_midi,
                selected_midi_html,
                source_a_header,
                source_a_plot,
                source_a_midi,
                source_b_header,
                source_b_plot,
                source_b_midi,
                family_gallery,
                piano_roll,
                audio,
                *render_slot_outputs,
                session_status,
            ],
        )
        result_selector.change(
            _select_result,
            inputs=[session_state, run_selector, result_selector],
            outputs=[
                session_state,
                run_header,
                approximation_box,
                warning_box,
                selected_midi,
                selected_midi_html,
                source_a_header,
                source_a_plot,
                source_a_midi,
                source_b_header,
                source_b_plot,
                source_b_midi,
                family_gallery,
                piano_roll,
                audio,
                *render_slot_outputs,
                session_status,
            ],
        )
        for slot_index, (_, _, _, render_button, render_audio) in enumerate(render_slots):
            render_button.click(
                lambda current_session, current_run_id, index=slot_index: render_result_audio_by_index(
                    current_session,
                    run_id=current_run_id,
                    result_index=index,
                ),
                inputs=[session_state, run_selector],
                outputs=[render_audio],
            )
        source_a_audio_button.click(
            lambda current_session: render_source_audio(current_session, "source_a"),
            inputs=[session_state],
            outputs=[source_a_audio],
        )
        source_b_audio_button.click(
            lambda current_session: render_source_audio(current_session, "source_b"),
            inputs=[session_state],
            outputs=[source_b_audio],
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
                selected_midi,
                selected_midi_html,
                source_a_header,
                source_a_plot,
                source_a_midi,
                source_b_header,
                source_b_plot,
                source_b_midi,
                family_gallery,
                piano_roll,
                audio,
                *render_slot_outputs,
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
