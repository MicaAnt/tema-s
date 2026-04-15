from __future__ import annotations

from pathlib import Path

from temas.midi.intake import load_two_sources
from temas.model.adapter import TemaSModelAdapter
from temas.model.preview import build_audio_from_symbolic_notes, build_preview_artifacts
from temas.ui.app import (
    FLOW_LABELS,
    _render_slot_updates,
    _warning_html,
    build_compare_payload,
    build_lab_app,
    generate_morph_family,
    render_result_audio_by_index,
    render_selected_result_audio,
    render_source_audio,
)
from temas.ui.inspect import summarize_morph_result, summarize_morph_run
from temas.ui.session_store import load_session, save_session
from temas.ui.layout import AUDIO_PANEL_TITLE, PIANO_ROLL_PANEL_TITLE, PRIMARY_CTA_LABEL
from temas.ui.view_models import MorphWorkbenchSession


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "morphing"
SHORT_MIDI = FIXTURES_DIR / "short_two_bar.mid"
LONG_MIDI = FIXTURES_DIR / "long_four_bar.mid"


def _require_wave_zero_fixture(path: Path) -> None:
    assert path.exists()
    assert path.suffix == ".mid"
    assert path.stat().st_size > 0


def _build_pair(*, long_form: bool = False):
    source = LONG_MIDI if long_form else SHORT_MIDI
    _require_wave_zero_fixture(source)
    bars = 4 if long_form else 2
    return load_two_sources(
        source,
        source,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": bars},
    )


def _build_run(*, long_form: bool = False, morph_count: int = 3):
    return TemaSModelAdapter().load_model().morph(_build_pair(long_form=long_form), morph_count=morph_count)


def test_adapter_morphs_source_pair() -> None:
    pair = _build_pair()
    run = TemaSModelAdapter().load_model().morph(pair, morph_count=3)

    assert run.source_pair == pair
    assert run.morph_count == 3
    assert len(run.results) == 3
    assert all(result.decoded_output.payload["status"] == "decoded-morph-real" for result in run.results)
    assert all(result.decoded_output.payload["symbolic_notes"] for result in run.results)


def test_morph_count_means_number_of_intermediates() -> None:
    pair = _build_pair()
    run = TemaSModelAdapter().morph(pair, morph_count=5)

    assert run.morph_count == 5
    assert len(run.results) == 5
    assert [result.position for result in run.results] == [1, 2, 3, 4, 5]
    assert [result.result_id for result in run.results] == [
        "01-of-05",
        "02-of-05",
        "03-of-05",
        "04-of-05",
        "05-of-05",
    ]
    assert [round(result.interpolation_position, 6) for result in run.results] == [
        round(1 / 6, 6),
        round(2 / 6, 6),
        round(3 / 6, 6),
        round(4 / 6, 6),
        round(5 / 6, 6),
    ]
    assert all(result.decoded_output.payload["symbolic_summary"]["morph_count"] == 5 for result in run.results)


def test_chunked_morph_run_carries_approximation_notes() -> None:
    pair = _build_pair(long_form=True)
    run = TemaSModelAdapter().morph(pair, morph_count=2)

    assert run.chunk_plan is not None
    assert run.chunk_plan.uses_chunking is True
    assert len(run.chunk_plan.chunks) == 2
    assert any("2-bar" in note.message or "2-bar" in (note.detail or "") for note in run.approximations)
    assert any(note.code == "chunked-morph-concatenation" for note in run.approximations)
    assert all(result.chunk_count == 2 for result in run.results)
    assert all(result.decoded_output.payload["symbolic_summary"]["chunk_count"] == 2 for result in run.results)


def test_preview_audio_artifact_is_generated() -> None:
    run = _build_run()
    preview = build_preview_artifacts(run.results[0], include_audio=True)

    assert preview.result_id == run.results[0].result_id
    assert preview.audio.status == "ready"
    assert preview.audio.sample_rate == 22_050
    assert preview.audio.sample_count > 0
    assert preview.audio.samples is not None
    assert any(line.startswith("Audio preview: ready") for line in preview.summary_lines)


def test_piano_roll_figure_is_generated() -> None:
    run = _build_run()
    preview = build_preview_artifacts(run.results[0])

    assert preview.piano_roll.status == "ready"
    assert preview.piano_roll.figure is not None
    assert preview.piano_roll.image_bytes is not None
    assert len(preview.piano_roll.image_bytes) > 0
    assert preview.piano_roll.note_count == len(run.results[0].decoded_output.payload["symbolic_notes"])
    assert preview.piano_roll.dimensions is not None


def test_compare_payload_contains_sources_and_results() -> None:
    run = _build_run(long_form=True, morph_count=2)
    session = MorphWorkbenchSession(pair=run.source_pair)
    session.append_run(run)
    run_summary = summarize_morph_run(run)
    result_summary = summarize_morph_result(run.results[0])
    compare_payload = build_compare_payload(session)

    assert "Sources:" in "\n".join(run_summary.lines)
    assert "Chunking: yes" in "\n".join(run_summary.lines)
    assert any(line.startswith("Audio preview:") for line in result_summary.lines)
    assert any(line.startswith("Piano roll:") for line in result_summary.lines)
    assert run.source_pair.source_a.original_name in compare_payload.run_header
    assert run.source_pair.source_b.original_name in compare_payload.run_header
    assert run.results[0].result_id in compare_payload.family_html
    assert run.results[1].result_id in compare_payload.family_html
    assert compare_payload.selected_result == run.results[0].result_id
    assert compare_payload.piano_roll_label == PIANO_ROLL_PANEL_TITLE
    assert compare_payload.audio_label == AUDIO_PANEL_TITLE
    assert compare_payload.warning_text
    assert "Approximation notes:" in compare_payload.approximation_text


def test_workbench_flow_labels_and_cta_match_phase_two_copy() -> None:
    app = build_lab_app()

    assert FLOW_LABELS == ("Upload", "Morph", "Compare", "Session")
    assert PRIMARY_CTA_LABEL == "Generate Morph Family"
    if hasattr(app, "flow_labels"):
        assert app.flow_labels == FLOW_LABELS
        assert getattr(app, "primary_cta_label", PRIMARY_CTA_LABEL) == PRIMARY_CTA_LABEL
        assert getattr(app, "save_session_label", "") == "Save Session"
        assert getattr(app, "load_session_label", "") == "Load Session"


def test_generate_morph_family_reuses_loaded_pair_without_source_reload() -> None:
    session, first_payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    original_pair = session.pair
    assert first_payload.selected_run is not None

    updated_session, second_payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=3,
        session=session,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    assert updated_session.pair == original_pair
    assert len(updated_session.runs) == 2
    assert updated_session.runs[0].morph_count == 2
    assert updated_session.runs[1].morph_count == 3
    assert second_payload.selected_run == updated_session.runs[-1].run_id
    assert second_payload.selected_result == updated_session.runs[-1].results[0].result_id
    assert "Unsaved session" in second_payload.session_text


def test_generate_morph_family_reloads_pair_when_sources_change() -> None:
    session, _ = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    original_pair = session.pair
    updated_session, payload = generate_morph_family(
        LONG_MIDI,
        LONG_MIDI,
        morph_count=2,
        session=session,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 4},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 4},
    )

    assert original_pair is not None
    assert updated_session.pair is not None
    assert updated_session.pair != original_pair
    assert updated_session.pair.source_a.path == LONG_MIDI
    assert updated_session.pair.source_b.path == LONG_MIDI
    assert "Unsaved session" in payload.session_text


def test_compare_surface_exposes_side_by_side_piano_roll_and_audio_concepts() -> None:
    session, payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    assert session.selected_result() is not None
    assert payload.piano_roll_label == "Piano Roll"
    assert payload.audio_label == "Audio"
    assert payload.source_a_plot is not None
    assert payload.source_b_plot is not None
    assert "Download MIDI" in payload.source_a_midi_html
    assert "Download MIDI" in payload.source_b_midi_html
    assert payload.piano_roll_plot is not None
    assert payload.audio_value is None
    assert payload.selected_midi_path is not None
    assert payload.selected_midi_path.endswith(".mid")
    assert "each card has its own piano roll, MIDI action, render button, and audio output" in payload.family_html
    assert "Piano Roll on the left" in payload.run_header
    assert "Audio on the right" in payload.run_header


def test_warning_html_uses_explicit_readable_colors() -> None:
    warning_html = _warning_html("[source_a] Tuplet-like timing detected")
    ok_html = _warning_html("No warnings.")

    assert "color:#22110d" in warning_html
    assert "background:#fff0eb" in warning_html
    assert "color:#142015" in ok_html
    assert "background:#effaf1" in ok_html


def test_compare_surface_exposes_full_family_overview() -> None:
    session, payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=3,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    assert session.runs[-1].results[0].result_id in payload.family_html
    assert session.runs[-1].results[1].result_id in payload.family_html
    assert session.runs[-1].results[2].result_id in payload.family_html
    assert "Family overview" in payload.run_header


def test_render_slot_updates_are_local_to_each_morph() -> None:
    session, _ = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    updates = _render_slot_updates(session.runs[-1])

    assert "01-of-02" in updates[0]["value"]
    assert updates[0]["visible"] is True
    assert updates[1]["visible"] is True
    assert "Download MIDI" in updates[2]["value"]
    assert updates[2]["visible"] is True
    assert updates[3]["value"] == "Render Audio: 01-of-02"
    assert updates[3]["visible"] is True
    assert updates[4]["visible"] is True
    assert "02-of-02" in updates[5]["value"]
    assert updates[8]["value"] == "Render Audio: 02-of-02"
    assert updates[10]["visible"] is False


def test_selected_result_audio_can_be_rendered_on_demand() -> None:
    session, payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    audio = render_selected_result_audio(session, run_id=payload.selected_run, result_id=payload.selected_result)
    assert audio is not None
    sample_rate, samples = audio
    assert sample_rate == 22_050
    assert len(samples) > 0


def test_result_audio_can_be_rendered_by_family_index() -> None:
    session, payload = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=2,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    audio = render_result_audio_by_index(session, run_id=payload.selected_run, result_index=1)
    assert audio is not None
    sample_rate, samples = audio
    assert sample_rate == 22_050
    assert len(samples) > 0
    assert session.selected_result() is not None
    assert session.selected_result().result_id == "02-of-02"


def test_source_audio_can_be_rendered_on_demand() -> None:
    session, _ = generate_morph_family(
        SHORT_MIDI,
        SHORT_MIDI,
        morph_count=1,
        metadata_a={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )

    audio = render_source_audio(session, "source_a")
    assert audio is not None
    sample_rate, samples = audio
    assert sample_rate == 22_050
    assert len(samples) > 0


def test_session_exposes_multiple_variants() -> None:
    session = MorphWorkbenchSession(pair=_build_pair())
    run = _build_run(morph_count=4)
    run_view = session.append_run(run)

    assert len(run_view.results) == 4
    assert [result.result_id for result in run_view.results] == ["01-of-04", "02-of-04", "03-of-04", "04-of-04"]
    assert session.selected_run_id == run_view.run_id
    assert session.selected_result() is not None
    assert session.selected_result().preview.result_id == "01-of-04"


def test_session_accumulates_runs(tmp_path: Path) -> None:
    session = MorphWorkbenchSession(pair=_build_pair())
    first = session.append_run(_build_run(morph_count=2))
    second = session.append_run(_build_run(long_form=True, morph_count=3))

    assert len(session.runs) == 2
    assert session.runs[0].run_id == first.run_id
    assert session.runs[1].run_id == second.run_id
    assert session.selected_run_id == second.run_id
    assert session.is_dirty is True

    save_result = save_session(session, tmp_path / "saved-session")
    loaded = load_session(save_result.session_dir).session

    assert save_result.manifest_path.exists()
    assert len(loaded.runs) == 2
    assert loaded.saved_session_path == save_result.session_dir
    assert loaded.is_dirty is False
    assert loaded.runs[0].results[0].audio_path is not None
    assert loaded.runs[0].results[0].audio_path.exists()
    assert loaded.runs[0].results[0].piano_roll_path is not None
    assert loaded.runs[0].results[0].piano_roll_path.exists()
