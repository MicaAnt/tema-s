# Technology Stack

**Analysis Date:** 2026-04-01

## Languages

**Primary:**
- Python drives most experimental work in `demovaebar-choro/`, `genArts2025/`, and `vae-tuning-texutres/`.
- JavaScript/CJS powers the packaged GSD tool in `get-shit-done/`.

**Secondary:**
- Markdown is heavily used in `get-shit-done/get-shit-done/` and the research repos.
- TeX appears in top-level report artifacts like `appendix_table2.tex`.

## Runtime

**Environment:**
- Python dependencies are centralized in `.devcontainer/requirements.txt`.
- Node.js 20+ is required by `get-shit-done/package.json`.
- Jupyter is a first-class runtime for notebooks like `genArts2025/latentComposition.ipynb`.

**Package Manager:**
- Python packages are pinned in `.devcontainer/requirements.txt`.
- npm is used in `get-shit-done/` via `package.json`.

## Frameworks

**Core:**
- PyTorch model code lives in `genArts2025/poly_dis/model.py`, `demovaebar-choro/poly_dis/model.py`, and `vae-tuning-texutres/NotebooksVAESymTex/poly_dis/model.py`.
- Jupyter notebooks act as execution surfaces across the Python repos.
- `get-shit-done/` is a Node CLI/package built around markdown workflows and scripts.

**Testing:**
- `vitest` is declared in `get-shit-done/package.json` and backed by `get-shit-done/tests/*.test.cjs`.
- Python testing is minimal; `demovaebar-choro/funcoesUteis/testeSoma.py` is the clearest example.

**Build/Dev:**
- `get-shit-done/package.json` uses `scripts/build-hooks.js`, `scripts/run-tests.cjs`, `c8`, and `esbuild`.
- Python work is notebook-first rather than build-system-first.

## Key Dependencies

**Critical:**
- `torch==2.5.1+cpu` in `.devcontainer/requirements.txt`
- `pretty-midi==0.2.10` used by `genArts2025/midiOutputQuantization.py` and `demovaebar-choro/funcoesUteis/utilProcessing.py`
- `numpy==1.26.4`, `pandas==2.2.3`, `matplotlib==3.10.0`
- `transformers==4.47.1`, `datasets==3.2.0`, `lightning==2.5.0.post0`
- `vitest`, `c8`, and `esbuild` in `get-shit-done/package.json`

## Configuration

**Environment:**
- `.devcontainer/requirements.txt` is the clearest shared environment definition.
- No root `.env` contract surfaced in this pass.

**Build:**
- `get-shit-done/package.json` is the clearest build/test manifest in the workspace.
- Python subprojects rely more on folder conventions and notebooks than explicit manifests.

## Platform Requirements

**Development:**
- A Python environment with scientific/audio/ML packages is required for the notebook/script repos.
- Node.js 20+ is required for `get-shit-done/`.
- Jupyter-capable local/devcontainer setup is effectively required for many workflows.

**Production:**
- `get-shit-done/` is packaged as an npm CLI (`get-shit-done-cc`).
- The Python/MIDI repos look more like research or local tooling projects than deployed services.

---
*Stack analysis: 2026-04-01*
*Update after major dependency or runtime changes*
