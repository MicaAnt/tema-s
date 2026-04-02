"""Layout helpers for the Phase 2 morphing workbench."""

from __future__ import annotations

from temas.config import APP_TAGLINE, APP_TITLE, COMPOSER_CREDIT, MODEL_AUTHOR_CREDIT

FLOW_SECTIONS = ("Upload", "Morph", "Compare", "Session")
WARNING_PANEL_TITLE = "Warnings"
INSPECT_PANEL_TITLE = "Inspect"
UPLOAD_PANEL_TITLE = "Upload"
MORPH_PANEL_TITLE = "Morph"
COMPARE_PANEL_TITLE = "Compare"
SESSION_PANEL_TITLE = "Session"
PRIMARY_CTA_LABEL = "Generate Morph Family"
EMPTY_COMPARE_HEADING = "No morphs generated yet"
EMPTY_COMPARE_BODY = (
    "Load Source A and Source B, choose the number of intermediates, then run a morph "
    "to build your first comparison set."
)
ERROR_STATE_COPY = "Morph generation failed. Check source compatibility notes or model readiness, then try again."
UNSAVED_SESSION_WARNING = "Unsaved session: this workbench state will be lost if you close the app before saving."
SAVE_SESSION_LABEL = "Save Session"
LOAD_SESSION_LABEL = "Load Session"
RUN_SELECTOR_LABEL = "Morph family"
RESULT_SELECTOR_LABEL = "Comparison result"
PIANO_ROLL_PANEL_TITLE = "Piano Roll"
AUDIO_PANEL_TITLE = "Audio"


def build_header_text() -> str:
    """Return the concise lab identity shown in the app header."""

    return f"# {APP_TITLE}\n\n{APP_TAGLINE}"



def build_footer_text() -> str:
    """Return discreet credits for composer and model provenance."""

    return f"{COMPOSER_CREDIT} | {MODEL_AUTHOR_CREDIT}"



def build_section_titles() -> tuple[str, str, str, str]:
    """Expose the approved Phase 2 flow order for reuse in tests and UI code."""

    return FLOW_SECTIONS


def build_compare_empty_state() -> str:
    """Return the approved empty-state copy for the compare surface."""

    return f"## {EMPTY_COMPARE_HEADING}\n\n{EMPTY_COMPARE_BODY}"


def build_unsaved_session_text(is_dirty: bool) -> str:
    """Return the save-state copy shown in the session area."""

    if is_dirty:
        return UNSAVED_SESSION_WARNING
    return "Session saved or unchanged."
