# TEMA-S

TEMA-S is a Python-based symbolic composition laboratory centered on VAE-driven MIDI transformation.

The current repository focuses on a morphing workbench:

- load two MIDI files
- inspect warnings about meter/grid assumptions
- generate a family of latent morph intermediates
- compare results as piano-roll views
- export generated MIDI
- render lightweight audio previews for quick listening

This is not a polished end-user release yet. It is an active authorial tool for compositional experimentation and model evaluation.

## Current Scope

TEMA-S currently works best with short, comparable MIDI excerpts that fit the model's local window:

- 2 bars of `4/4`, or
- 4 bars of `2/4`

In practice, that means an `8-beat` encoded window with semiquaver quantization.

The interface is permissive, but the model is not universal. The repository intentionally keeps warning and approximation surfaces visible so musical limitations stay legible.

## Repository Structure

- `temas/`: core package
- `temas/ui/`: Gradio interface
- `temas/model/`: model adapter, feature prep, decoding, preview generation
- `temas/midi/`: MIDI intake and warning analysis
- `temas/midiFiles/`: small local example corpus used during development
- `journal/`: artistic and technical process notes
- `tests/`: automated tests and fixtures

## Requirements

- Python `3.11+`
- A virtual environment
- `torch` available either:
  - through the container/global Python, or
  - installed explicitly with the optional model dependencies
- A compatible PolyDis checkpoint available locally

Important:
The public repository does not bundle the large `.pt` checkpoint file. To run real morphing, provide a compatible weights file locally through the UI field or place it at:

```text
temas/model/vendor/poly_dis/model_param/polydis-v1.pt
```

## Installation

Standard setup:

```bash
cd /workspace/tema-s
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install -e .[model]
```

If your container already provides `torch`, use the lightweight setup instead:

```bash
cd /workspace/tema-s
python -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

More detail: [HOWTO-LIGHTWEIGHT-ENV.md](HOWTO-LIGHTWEIGHT-ENV.md)

## Run The Interface

```bash
cd /workspace/tema-s
source .venv/bin/activate
python -c 'from temas.ui.app import build_lab_app; app = build_lab_app(); app.launch(server_name="0.0.0.0", server_port=7860)'
```

Then open port `7860` in your browser or forwarded-port tooling.

More detail: [HOWTO-LAUNCH-UI.md](HOWTO-LAUNCH-UI.md)

## Quick Test Material

Example MIDI paths already included in the repo:

- `/workspace/tema-s/temas/midiFiles/Nazareth1.mid`
- `/workspace/tema-s/temas/midiFiles/Paganini1.mid`

## Current Status

Implemented now:

- real PolyDis-backed morphing pipeline
- MIDI warning analysis
- family-wide comparison workflow
- per-result MIDI export
- lightweight preview rendering
- saved-session support for the workbench

Still evolving:

- clearer metadata and warning policy
- better handling of different source lengths
- more trustworthy piano timbre / SoundFont strategy
- broader documentation cleanup

## Journal

The `journal/` directory is part of the project on purpose. It documents both technical development and artistic use, rather than treating composition notes as external to the software.
