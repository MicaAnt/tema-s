# Feature Research

**Date:** 2026-04-01
**Project:** TEMA-S

## Table Stakes

### Inputs and Session Setup
- Load at least two MIDI files for direct compositional comparison and morphing.
- Show extracted metadata and warnings about meter, duration, and quantization mismatch.
- Make the active operation explicit: `sampling`, `morphing`, or `projection`.

### Transformation Controls
- Run `sampling`, `morphing`, and `projection` from one coherent interface.
- Expose the essential substeps/parameters:
  - number of morph intermediates
  - local sampling around a latent point
  - harmonic/texture source pairing for projection
- Allow repeated generation without forcing a full reload of inputs.

### Evaluation and Comparison
- Preview generated output as synthesized audio.
- Compare source and result visually via piano roll.
- Compare multiple generated variants side by side or in a selectable list.
- Surface warnings instead of blocking unsupported or unusual input material.

### Export
- Export MIDI reliably.
- Export MusicXML for notation/software interchange.
- Preserve enough file compatibility to continue work in MuseScore/Max even without direct integration.

## Differentiators

### Creative-Lab Features
- Manual validation checkpoints centered on listening and artistic judgment.
- Built-in creative prompts/exercises attached to development phases.
- Process diary markdown files that register both technical and artistic reflection.

### Research-Lab Features
- Transparent representation warnings that turn model limitation into part of the interface language.
- Comparative reconstruction workflows that help evaluate what the VAE captures or fails to capture from the dataset.
- A structure that supports future model replacement without rewriting the whole interface.

## Anti-Features

- Full DAW-style editing inside the app
- full notation editing inside the app
- multiple models in v1
- strict blocking of out-of-distribution musical material
- direct external software integration before basic export compatibility is stable

## Dependencies Between Features

- Preview depends on a stable MIDI-to-audio render path.
- Piano-roll comparison depends on a consistent post-encoding/post-decoding symbolic representation.
- MusicXML export depends on a clean symbolic bridge, likely via `music21`.
- Good warnings depend on a preprocessing layer that analyzes meter, quantization, and segment assumptions before inference.

## Complexity Notes

- The hardest feature area is not the UI shell itself; it is the preprocessing and representation bridge for arbitrary MIDI under a model trained on constrained slices.
- Side-by-side comparison is high value and should arrive early.
- Directly supporting arbitrary-length files will likely remain approximate in v1 through concatenation/chunking logic.

## Source Basis

This feature synthesis is based on:
- the user's project goals from questioning
- the current demo behavior described in the workspace
- current official Gradio/Streamlit component capabilities
- current `pretty_midi` and `music21` package capabilities
