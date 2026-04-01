from pathlib import Path

from temas.ui.app import FLOW_LABELS, FallbackLabApp, analyze_and_reconstruct, build_lab_app, present_session


def test_build_lab_app_smoke_imports():
    app = build_lab_app()
    assert app is not None



def test_flow_labels_match_phase_one_order():
    assert FLOW_LABELS == ("Upload", "Encode/Decode", "Warnings", "Inspect")



def test_fallback_shell_keeps_warning_panel_and_english_identity():
    app = build_lab_app()
    if isinstance(app, FallbackLabApp):
        assert app.warning_panel_title == "Warnings"
        assert app.inspect_panel_title == "Inspect"
        assert app.language == "en"
        assert "Composer:" in app.footer_text
        assert "Model authors:" in app.footer_text



def test_ui_orchestrates_intake_and_adapter_without_embedding_core_logic(tmp_path: Path):
    midi_a = tmp_path / "source-a.mid"
    midi_b = tmp_path / "source-b.mid"
    midi_a.write_bytes(b"MThd")
    midi_b.write_bytes(b"MThd")

    session = analyze_and_reconstruct(
        midi_a,
        midi_b,
        metadata_a={"meter": "3/4", "quantization": "1/8", "segment_bars": 4},
        metadata_b={"meter": "4/4", "quantization": "1/16", "segment_bars": 2},
    )
    warning_text, inspection_text = present_session(session)

    assert len(session.decoded_results) == 2
    assert "[analysis]" in warning_text or "[upload]" in warning_text
    assert "Inspection for source_a" in inspection_text
    source = Path("temas/ui/app.py").read_text()
    assert "load_two_sources" in source
    assert "TemaSModelAdapter" in source
