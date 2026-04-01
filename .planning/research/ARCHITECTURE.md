# Architecture Research

**Date:** 2026-04-01
**Project:** TEMA-S

## Recommended Overall Structure

**Recommended pattern:** modular Python application with a thin interactive UI layer

### Proposed layers

**1. Domain / Musical Core**
- latent operations: `sampling`, `morphing`, `projection`
- representation-level data structures for encoded segments and generated outputs
- model-facing transformation logic

**2. Model Adapter Layer**
- load pretrained weights from `.pt`
- expose a stable interface around the current model
- isolate model-specific assumptions, tensor shapes, and parameter conventions

**3. Preprocessing / Postprocessing Layer**
- MIDI ingest
- quantization and meter inspection
- segmentation / chunking / concatenation strategy
- warnings for unsupported or risky musical input
- output reconstruction back to symbolic form

**4. Evaluation Layer**
- audio preview rendering
- piano-roll generation
- result comparison objects
- export packaging for MIDI and MusicXML

**5. UI Layer**
- file loading
- operation selection
- parameter controls
- preview and comparison panes
- export actions
- process reflection prompts where appropriate

## Why this build order works

1. Stabilize model adapter and representation contracts first.
2. Build preprocessing/warning logic before the interface becomes elaborate.
3. Add one end-to-end operation flow as a vertical slice.
4. Add comparison and export once outputs are stable.
5. Expand the UI after the musical core is trustworthy enough for manual evaluation.

## Recommended v1 UI Shape

**Inference:** A tabbed or pane-based workflow is the most natural fit.

Suggested structure:
- `Inputs`
- `Sampling`
- `Morphing`
- `Projection`
- `Compare / Listen`
- `Export`
- `Process Notes`

This is an inference from the official UI component capabilities and the user's workflow, not a claim from any one source.

## Data Flow

1. User uploads two MIDIs.
2. System inspects meter, duration, and quantization assumptions.
3. System emits warnings where the material exceeds model assumptions.
4. MIDI is segmented/encoded through the preprocessing layer.
5. User chooses transformation and parameters.
6. Model adapter executes latent transformation.
7. Output is decoded/reconstructed.
8. Evaluation layer builds audio preview, piano roll, and downloadable artifacts.
9. User performs manual listening/comparison and optionally writes process notes.

## Critical Architecture Decisions

- Keep UI code unable to talk directly to raw model internals.
- Represent warnings as first-class outputs from preprocessing.
- Treat export generation as a distinct layer, not a side effect hidden inside the UI.
- Design around one model now, but with a stable adapter boundary for future models.
- Make process/diary writing part of the workflow surface, not an afterthought.

## Source Basis

- current official Gradio/Streamlit component capabilities
- current official/primary package docs for `pretty_midi` and PyPI metadata for `music21`
- user goals gathered during questioning
