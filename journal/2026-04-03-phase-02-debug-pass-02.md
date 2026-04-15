# Phase 02 Debug Pass 02

Date: 2026-04-03

## Scope

Second hardening pass focused on:

- source-aware warnings
- beat-count mismatch handling
- source previews
- piano-like audio previews
- weights-path clarity
- compare layout hierarchy
- MIDI download
- first performance optimizations

## Implemented

### Source-aware warnings

- Warning records now carry `source_label`.
- UI warning rendering now includes the triggering source and detail text.

### Beat-count mismatch

- Pair intake now warns when Source A and Source B have different total beat counts.
- The warning explicitly says this can destabilize morphing and projection.
- Chunk feature extraction now pads shorter chunks safely instead of crashing the model path on empty slices.

### Source previews

- The compare surface now exposes source previews for both input MIDIs:
  - piano roll
  - audio

### Piano-like audio

- Preview synthesis no longer uses the default simple sine-like `pretty_midi.synthesize()` path.
- A lightweight piano-like additive/envelope synth is now used for source and morph previews.

### Weights-path clarity

- The Upload tab now labels the field as an optional `.pt` override.
- The UI text makes it clear that the default is the vendored Wang et al. ISMIR 2020 PolyDis checkpoint inside TEMA-S.

### Compare hierarchy

- Warnings are now rendered as emphasized HTML, not plain markdown.
- The selected MIDI export and warning area sit above the family gallery.
- Source previews also appear before the morph family gallery.

### MIDI download

- The active result now exposes a `.mid` export path in the compare surface.

### Performance work in this pass

- The adapter now caches loaded PolyDis backends across runs.
- Source/target chunk latents are now encoded once per chunk and reused across all interpolation positions.
- Preview sample rate was reduced to `22050` for lighter preview generation.

## Validation

Fast suite:

```bash
python -m pytest tests/test_preview.py tests/test_midi_analysis.py tests/test_adapter.py -q
```

Observed result:

- `8 passed`

Focused real-model checks completed in separate runs:

- `tests/test_real_morph_pipeline.py -k 'beat_count_mismatch or produces_decoded_results'`
  - `2 passed`
- `tests/test_morphing_workbench.py -k 'compare_surface_exposes_side_by_side_piano_roll_and_audio_concepts'`
  - `1 passed`

## Open Concern

Performance is still an active concern.

Even after the first optimizations, real-model tests remain slow enough that `D-10` stays open and should continue in the next pass.
