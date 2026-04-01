# Codebase Structure

**Analysis Date:** 2026-04-01

## Directory Layout

```text
workspace/
├── .devcontainer/           # Shared dev environment and Python dependency base
├── .planning/               # GSD planning artifacts for this workspace
├── demovaebar-choro/        # Nested git repo for MIDI/VAE experiments around choro material
├── genArts2025/             # Nested git repo for generative arts / latent composition experiments
├── get-shit-done/           # Nested git repo for the packaged GSD tool
├── tmp/                     # Temporary extracted/runtime data
├── vae-tuning-texutres/     # Nested git repo for VAE tuning and texture-focused experiments
├── *.ipynb                  # Top-level exploratory notebooks
├── *.tex                    # Paper/report artifacts
└── *.png                    # Generated visual outputs
```

## Directory Purposes

**`.devcontainer/`:**
- Purpose: shared local/devcontainer environment setup
- Key files: `.devcontainer/requirements.txt`

**`demovaebar-choro/`:**
- Purpose: choro-focused demo/analysis repo for MIDI and VAE workflows
- Key files: `demovaebar-choro/LatentComposition.ipynb`, `demovaebar-choro/funcoesUteis/utilProcessing.py`, `demovaebar-choro/poly_dis/model.py`

**`genArts2025/`:**
- Purpose: generative arts experiments and MIDI generation outputs
- Key files: `genArts2025/latentComposition.ipynb`, `genArts2025/midiOutputQuantization.py`, `genArts2025/poly_dis/model.py`

**`vae-tuning-texutres/`:**
- Purpose: larger experiment repo for tuning/training and feature extraction around textures
- Key files: `vae-tuning-texutres/estudandoPerdasPrompts.md`, `vae-tuning-texutres/NotebooksVAESymTex/poly_dis/model.py`

**`get-shit-done/`:**
- Purpose: productized CLI/workflow system
- Key files: `get-shit-done/package.json`, `get-shit-done/bin/install.js`, `get-shit-done/tests/`, `get-shit-done/get-shit-done/workflows/`

## Key File Locations

**Entry Points:**
- `main.py`: top-level scratch entry
- `genArts2025/latentComposition.ipynb`: interactive experiment entry point
- `demovaebar-choro/LatentComposition.ipynb`: interactive experiment entry point
- `get-shit-done/bin/install.js`: packaged CLI entry

**Configuration:**
- `.devcontainer/requirements.txt`: shared Python package baseline
- `get-shit-done/package.json`: Node package/test/build manifest
- nested `.git/` directories inside the main subprojects define separate repo boundaries

**Testing:**
- `get-shit-done/tests/`: comprehensive Node/CJS test suite
- `demovaebar-choro/funcoesUteis/testeSoma.py`: minimal standalone Python test example

## Naming Conventions

- Python modules mix snake_case ideas with legacy mixed-case names like `midiOutputQuantization.py`.
- Notebook files use descriptive mixed-case names like `LatentComposition.ipynb`.
- The GSD repo prefers kebab-case markdown assets like `new-project.md` and `audit-milestone.md`.
- `.ipynb_checkpoints/` are committed in multiple research directories.

## Where to Add New Code

- New experiment notebook: place it in the specific owning research repo, not at the workspace root.
- New reusable Python module: colocate it with the owning subproject package such as `poly_dis/` or `funcoesUteis/`.
- New GSD feature: use `get-shit-done/commands/`, `get-shit-done/get-shit-done/workflows/`, and `get-shit-done/tests/`.

---
*Structure analysis: 2026-04-01*
*Update when directory layout or ownership boundaries change*
