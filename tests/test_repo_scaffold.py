from pathlib import Path

from temas.config import APP_TITLE, UI_LANGUAGE


def test_project_identity_constants_exist():
    assert APP_TITLE == "TEMA-S"
    assert UI_LANGUAGE == "en"


def test_warning_style_document_exists():
    text = Path("notes/warning-style.md").read_text()
    assert "short and objective" in text
    assert "upload" in text
    assert "analysis" in text


def test_phase_01_journal_template_exists():
    text = Path("journal/phase-01-entry-template.md").read_text()
    assert "two personal MIDIs" in text or "two MIDIs" in text
    assert "preserves, distorts, or opens creatively" in text
