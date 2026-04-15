"""Latent helpers for the real TEMA-S morph pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from temas.model.features import ModelInputFeatures
from temas.model.morphing import MorphChunk


@dataclass(slots=True)
class EncodedLatents:
    chord: Any
    texture: Any
    summary: dict[str, Any]


def chunk_features(features: ModelInputFeatures, chunk: MorphChunk, *, bars_per_chunk: int = 2) -> dict[str, np.ndarray]:
    beats_per_chunk = bars_per_chunk * 4
    start_beat_index = (chunk.start_bar - 1) * 4
    end_beat_index = start_beat_index + beats_per_chunk
    start_row = start_beat_index * 4
    end_row = end_beat_index * 4
    chord_features = features.chord_features[start_beat_index:end_beat_index]
    piano_roll = features.piano_roll[start_row:end_row]
    if chord_features.shape[0] < beats_per_chunk:
        padded = np.zeros((beats_per_chunk, features.chord_features.shape[1]), dtype=features.chord_features.dtype)
        if chord_features.shape[0]:
            padded[: chord_features.shape[0]] = chord_features
        chord_features = padded
    expected_rows = beats_per_chunk * 4
    if piano_roll.shape[0] < expected_rows:
        padded_roll = np.zeros((expected_rows, features.piano_roll.shape[1]), dtype=features.piano_roll.dtype)
        if piano_roll.shape[0]:
            padded_roll[: piano_roll.shape[0]] = piano_roll
        piano_roll = padded_roll
    return {
        "chord_features": chord_features,
        "piano_roll": piano_roll,
        "beat_start": start_beat_index + 1,
        "beat_end": end_beat_index,
    }


def encode_chunk(backend: Any, features: dict[str, np.ndarray]) -> EncodedLatents:
    torch = _torch()
    chord = torch.from_numpy(features["chord_features"]).float().unsqueeze(0)
    texture = torch.from_numpy(features["piano_roll"]).float().unsqueeze(0)
    z_chd = backend.encode_chord(chord)
    z_txt = backend.encode_texture(texture)
    return EncodedLatents(
        chord=z_chd,
        texture=z_txt,
        summary={
            "z_chd_shape": list(z_chd.shape),
            "z_txt_shape": list(z_txt.shape),
            "chunk_beats": [int(features["beat_start"]), int(features["beat_end"])],
        },
    )


def interpolate_latents(latents_a: EncodedLatents, latents_b: EncodedLatents, *, alpha: float) -> tuple[Any, Any]:
    z_chd = (1.0 - alpha) * latents_a.chord + alpha * latents_b.chord
    z_txt = (1.0 - alpha) * latents_a.texture + alpha * latents_b.texture
    return z_chd, z_txt


def _torch():
    import torch

    return torch
