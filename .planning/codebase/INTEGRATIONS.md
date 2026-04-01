# External Integrations

**Analysis Date:** 2026-04-01

## Integration Overview

This workspace is light on classic SaaS/API integrations and heavy on local data, model artifacts, and packaging boundaries. The strongest external coupling is to Python ML/audio libraries, notebook tooling, and the npm/GitHub ecosystem used by `get-shit-done/`.

## Data and Asset Integrations

**MIDI files and generated outputs:**
- Source and output MIDI artifacts live in `demovaebar-choro/midiFiles/`, `genArts2025/midiFiles/`, `genArts2025/MidiOutputs/`, and `genArts2025/MidiOutputsBKP/`.
- Quantization/output helpers in `genArts2025/midiOutputQuantization.py` and `demovaebar-choro/midiOutputQuantization.py` write `.mid` files to disk.

**Datasets and experiment assets:**
- Dataset-oriented folders include `genArts2025/dataSet/`, `demovaebar-choro/dataSet/`, `vae-tuning-texutres/dataSet/`, `vae-tuning-texutres/COMMUDataset/`, and `vae-tuning-texutres/commuTestNPZ/`.
- Example NPZ/model data appears in `vae-tuning-texutres/NotebooksVAESymTex/poly_dis/example_data/`.

**Images and report artifacts:**
- Output images and plots are committed at the workspace root and within notebook areas, for example `curvasDistantes.png`, `pca_plot_correto.png`, and `vae-tuning-texutres/NotebooksVAESymTex/umapTotalLoss.png`.

## Library-Level Integrations

**Python ML/audio ecosystem:**
- `pretty_midi` is used for MIDI parsing/writing in `demovaebar-choro/funcoesUteis/utilProcessing.py` and `genArts2025/midiOutputQuantization.py`.
- `torch` is used in the shared `poly_dis` model implementations.
- `.devcontainer/requirements.txt` also pulls in `librosa`, `music21`, `mido`, `transformers`, `datasets`, `tensorboard`, and `umap-learn`.

**Notebook environment:**
- Jupyter packages from `.devcontainer/requirements.txt` are essential because many workflows run through `.ipynb` files.

## Service and Platform Integrations

**Git hosting:**
- `demovaebar-choro/README.md` still includes GitLab boilerplate and a GitLab remote example.
- `get-shit-done/package.json` references GitHub for repository, homepage, and issue tracking.

**npm distribution:**
- `get-shit-done/package.json` exposes the `get-shit-done-cc` binary and is structured for npm publication.

## Databases / Auth / Webhooks

- No application database configuration was found in the inspected files.
- No auth provider configuration surfaced in this pass.
- No webhook handlers or server-to-server callback integrations were visible.

## Integration Boundaries to Respect

- Nested repos act as separate ownership boundaries: `get-shit-done/`, `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`.
- `.planning/` at the workspace root is cross-cutting documentation, not a runtime dependency of the Python or Node projects.

---
*Integration analysis: 2026-04-01*
*Update when new services, datasets, or external platforms are introduced*
