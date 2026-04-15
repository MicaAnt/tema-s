# Phase 02 Optimization Pass

Date: 2026-04-03

## Goal

Make Phase 2 viable to test again by removing the heaviest eager work from the UI path.

## Research Decision

Short implementation research was done around MIDI playback.

Conclusion:

- Python-side MIDI players do not solve browser playback inside a Gradio app.
- A true in-browser MIDI player would require a dedicated HTML/JS solution.
- The practical optimization path right now is:
  - keep the workflow MIDI-first
  - expose MIDI download/play affordances
  - render audio only on demand

## What Changed

### MIDI-first compare workflow

- The compare family no longer embeds eager WAV audio for every intermediate.
- Each family item now exposes a lightweight `Play / Download MIDI` action next to the piano roll.
- Source A and Source B previews also expose `Play / Download MIDI`.
- The selected result still exposes a concrete `.mid` export path.

### Lazy audio

- Morph result previews are now built with `include_audio=False` by default.
- Source previews are now built with `include_audio=False` by default.
- The compare tab renders audio only when the user presses `Render Audio For Selected Result`.

### First performance cuts

- Cached model backend reuse remains in place.
- Chunk latents are still encoded once per run and reused across intermediates.
- Removing eager family-wide WAV synthesis and base64 audio embedding should reduce both processing time and payload size substantially.

## Validation

Fast suite:

```bash
python -m pytest tests/test_preview.py tests/test_adapter.py tests/test_midi_analysis.py -q
```

Observed result:

- `9 passed`

Focused workbench suite:

```bash
python -m pytest tests/test_morphing_workbench.py -k 'compare_surface_exposes_side_by_side_piano_roll_and_audio_concepts or selected_result_audio_can_be_rendered_on_demand or preview_audio_artifact_is_generated' -q
```

Observed result:

- `3 passed`
- runtime still high, about `257s`

## Current Reading

The UI path should now be much lighter for real use because it no longer synthesizes audio for every morph in the family by default.

However, performance is still not fully solved:

- the real-model path remains expensive
- focused workbench tests are still slow

So this pass is a meaningful optimization, but not the final one.
