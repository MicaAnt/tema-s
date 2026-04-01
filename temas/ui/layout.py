"""Layout helpers for the Phase 1 lab panel."""

from __future__ import annotations

from temas.config import APP_TAGLINE, APP_TITLE, COMPOSER_CREDIT, MODEL_AUTHOR_CREDIT

FLOW_SECTIONS = ("Upload", "Encode/Decode", "Warnings", "Inspect")
WARNING_PANEL_TITLE = "Warnings"
INSPECT_PANEL_TITLE = "Inspect"
UPLOAD_PANEL_TITLE = "Upload"
ENCODE_PANEL_TITLE = "Encode/Decode"


def build_header_text() -> str:
    """Return the concise lab identity shown in the app header."""

    return f"# {APP_TITLE}\n\n{APP_TAGLINE}"



def build_footer_text() -> str:
    """Return discreet credits for composer and model provenance."""

    return f"{COMPOSER_CREDIT} | {MODEL_AUTHOR_CREDIT}"



def build_section_titles() -> tuple[str, str, str, str]:
    """Expose the approved Phase 1 flow order for reuse in tests and UI code."""

    return FLOW_SECTIONS
