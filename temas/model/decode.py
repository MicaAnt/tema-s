"""Decode helpers for turning model outputs into TEMA-S symbolic payloads."""

from __future__ import annotations

from typing import Any

import numpy as np


DEFAULT_BPM = 80.0
DEFAULT_STEP_SECONDS = 60.0 / DEFAULT_BPM / 4.0


def decode_symbolic_notes(backend: Any, z_chd: Any, z_txt: Any, *, bpm: float = DEFAULT_BPM) -> dict[str, Any]:
    ptree = backend.decode_pnotree(z_chd, z_txt)
    if hasattr(ptree, "detach"):
        ptree = ptree.detach().cpu().numpy()
    ptree = np.asarray(ptree)
    if ptree.ndim == 4:
        ptree = ptree.squeeze(0)

    notes = backend.pnotree_to_notes(ptree, bpm=bpm, start=0.0)
    symbolic_notes = [pretty_midi_note_to_symbolic(note, bpm=bpm) for note in notes]
    return {
        "pnotree_shape": list(ptree.shape),
        "notes": notes,
        "symbolic_notes": symbolic_notes,
        "symbolic_summary": {
            "note_count": len(symbolic_notes),
            "bpm": bpm,
        },
    }


def decode_symbolic_notes_batch(backend: Any, z_chd: Any, z_txt: Any, *, bpm: float = DEFAULT_BPM) -> list[dict[str, Any]]:
    ptree = backend.decode_pnotree(z_chd, z_txt)
    if hasattr(ptree, "detach"):
        ptree = ptree.detach().cpu().numpy()
    ptree = np.asarray(ptree)
    if ptree.ndim == 3:
        ptree = ptree[np.newaxis, ...]

    decoded_results: list[dict[str, Any]] = []
    for sample_index in range(ptree.shape[0]):
        sample_tree = ptree[sample_index]
        notes = backend.pnotree_to_notes(sample_tree, bpm=bpm, start=0.0)
        symbolic_notes = [pretty_midi_note_to_symbolic(note, bpm=bpm) for note in notes]
        decoded_results.append(
            {
                "pnotree_shape": list(sample_tree.shape),
                "notes": notes,
                "symbolic_notes": symbolic_notes,
                "symbolic_summary": {
                    "note_count": len(symbolic_notes),
                    "bpm": bpm,
                    "sample_index": sample_index,
                },
            }
        )
    return decoded_results


def pretty_midi_note_to_symbolic(note: Any, *, bpm: float) -> dict[str, Any]:
    step_seconds = 60.0 / bpm / 4.0
    start_step = max(0, int(round(float(note.start) / step_seconds)))
    duration_steps = max(1, int(round((float(note.end) - float(note.start)) / step_seconds)))
    return {
        "pitch": int(note.pitch),
        "start_step": start_step,
        "duration_steps": duration_steps,
        "velocity": int(note.velocity),
        "bpm": float(bpm),
    }
