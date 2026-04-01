# Architecture

**Analysis Date:** 2026-04-01

## Pattern Overview

**Overall:** Multi-repo research workspace with one packaged tooling product

**Key Characteristics:**
- Several nested git repositories coexist under one top-level workspace.
- Python work is largely notebook-driven and artifact-heavy rather than service-oriented.
- Core model code is duplicated or mirrored across multiple subprojects through similarly named `poly_dis/` packages.
- `get-shit-done/` is the only clearly productized, tested, and packaged subsystem.

## Layers

**Experiment Layer:**
- Purpose: run exploratory notebooks, latent-space experiments, and dataset analysis.
- Contains: `*.ipynb`, plot outputs, markdown notes.
- Depends on: Python scientific stack, local datasets, model modules.
- Used by: researchers/developers running local analysis.

**Model Layer:**
- Purpose: define reusable neural network/model components for symbolic music workflows.
- Contains: `poly_dis/model.py` and `poly_dis/dl_modules/*` across `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`.
- Depends on: `torch` and associated utility modules.
- Used by: notebooks and helper scripts.

**Processing Utility Layer:**
- Purpose: transform MIDI timing/notes and emit quantized representations.
- Contains: `demovaebar-choro/funcoesUteis/utilProcessing.py`, `genArts2025/midiOutputQuantization.py`, `demovaebar-choro/midiOutputQuantization.py`.
- Depends on: `pretty_midi`, `numpy`, plotting/data libraries.
- Used by: notebook workflows and generated output pipelines.

**Tooling Product Layer:**
- Purpose: package the GSD system as a reusable CLI with workflows, templates, and tests.
- Contains: `get-shit-done/bin/`, `get-shit-done/commands/`, `get-shit-done/get-shit-done/workflows/`, `get-shit-done/tests/`.
- Depends on: Node.js, npm tooling, markdown assets, scripts.
- Used by: end users of the GSD package and contributors to that repo.

## Data Flow

**Research Execution Flow:**
1. User opens a notebook such as `genArts2025/latentComposition.ipynb` or `demovaebar-choro/LatentComposition.ipynb`.
2. Notebook imports local model/util modules like `poly_dis.model` or MIDI processing helpers.
3. Data is loaded from local dataset folders and/or MIDI files.
4. Model inference or transformation runs in-process with PyTorch and helper libraries.
5. Results are written back as `.mid`, `.png`, `.html`, or notebook outputs.

**CLI Product Flow (`get-shit-done`):**
1. User invokes the `get-shit-done-cc` binary from `get-shit-done/bin/install.js`.
2. Markdown command/workflow assets from `get-shit-done/commands/` and `get-shit-done/get-shit-done/workflows/` drive behavior.
3. Supporting scripts and templates generate files and enforce workflow logic.
4. Tests in `get-shit-done/tests/` validate expected behavior.

## Entry Points

- `main.py`: top-level scratch entry used as a minimal Python check.
- Notebook entry points across the Python repos.
- `get-shit-done/bin/install.js`: packaged CLI entry.

## Cross-Cutting Concerns

- Reproducibility depends on local notebooks, datasets, and outputs.
- Repeated `poly_dis` implementations suggest shared concepts without a single extracted package.
- Nested `.git` directories create important ownership and release boundaries.

---
*Architecture analysis: 2026-04-01*
*Update when repository boundaries or core execution patterns change*
