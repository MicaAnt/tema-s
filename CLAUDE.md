<!-- GSD:project-start source:PROJECT.md -->
## Project

**TEMA-S**

TEMA-S is a new Python-based computer-assisted symbolic composition project built around a VAE model and informed by the existing demos in `demovaebar-choro/` and `genArts2025/`. Its first goal is to become a practical compositional tool for the author: a functional interface for loading MIDI material, navigating latent transformations such as sampling, morphing, and projection, auditioning results, and exporting them back into external music workflows. Its second goal is to evolve into a tutorial-friendly version that can later be integrated with Colab for teaching.

This project is not just software packaging. It is both a compositional laboratory for qualitatively exploring what the model can and cannot represent, and a reusable creative tool for generating families of textures and harmonic materials during real composition work.

**Core Value:** TEMA-S must make latent-model exploration musically usable, creatively stimulating, and transparent about the model's limitations.

### Constraints

- **Project Structure**: TEMA-S must start in a new clean repository — the current demo repositories are references, not the shipping codebase.
- **Model Scope**: Initial support is limited to one existing VAE model and its pretrained weight-loading path — breadth comes later.
- **Representation**: The model was trained with strong temporal and metric assumptions — the UI and workflow must communicate this clearly.
- **Validation**: Phase validation must involve the user manually through listening, comparison, export checks, and creative use.
- **Usability**: The first interface does not need to be visually sophisticated, but it does need to feel like an app and be pleasant enough to invite repeated use.
- **Reusability**: Core logic must be modular enough to support future interface variations, including a later tutorial/Colab version.
- **Interoperability**: MIDI and MusicXML export must be good enough to continue work in external music tools.
- **Research Practice**: Development should generate process documents and artistic reflections in markdown alongside technical progress.
<!-- GSD:project-end -->

<!-- GSD:stack-start source:codebase/STACK.md -->
## Technology Stack

## Languages
- Python drives most experimental work in `demovaebar-choro/`, `genArts2025/`, and `vae-tuning-texutres/`.
- JavaScript/CJS powers the packaged GSD tool in `get-shit-done/`.
- Markdown is heavily used in `get-shit-done/get-shit-done/` and the research repos.
- TeX appears in top-level report artifacts like `appendix_table2.tex`.
## Runtime
- Python dependencies are centralized in `.devcontainer/requirements.txt`.
- Node.js 20+ is required by `get-shit-done/package.json`.
- Jupyter is a first-class runtime for notebooks like `genArts2025/latentComposition.ipynb`.
- Python packages are pinned in `.devcontainer/requirements.txt`.
- npm is used in `get-shit-done/` via `package.json`.
## Frameworks
- PyTorch model code lives in `genArts2025/poly_dis/model.py`, `demovaebar-choro/poly_dis/model.py`, and `vae-tuning-texutres/NotebooksVAESymTex/poly_dis/model.py`.
- Jupyter notebooks act as execution surfaces across the Python repos.
- `get-shit-done/` is a Node CLI/package built around markdown workflows and scripts.
- `vitest` is declared in `get-shit-done/package.json` and backed by `get-shit-done/tests/*.test.cjs`.
- Python testing is minimal; `demovaebar-choro/funcoesUteis/testeSoma.py` is the clearest example.
- `get-shit-done/package.json` uses `scripts/build-hooks.js`, `scripts/run-tests.cjs`, `c8`, and `esbuild`.
- Python work is notebook-first rather than build-system-first.
## Key Dependencies
- `torch==2.5.1+cpu` in `.devcontainer/requirements.txt`
- `pretty-midi==0.2.10` used by `genArts2025/midiOutputQuantization.py` and `demovaebar-choro/funcoesUteis/utilProcessing.py`
- `numpy==1.26.4`, `pandas==2.2.3`, `matplotlib==3.10.0`
- `transformers==4.47.1`, `datasets==3.2.0`, `lightning==2.5.0.post0`
- `vitest`, `c8`, and `esbuild` in `get-shit-done/package.json`
## Configuration
- `.devcontainer/requirements.txt` is the clearest shared environment definition.
- No root `.env` contract surfaced in this pass.
- `get-shit-done/package.json` is the clearest build/test manifest in the workspace.
- Python subprojects rely more on folder conventions and notebooks than explicit manifests.
## Platform Requirements
- A Python environment with scientific/audio/ML packages is required for the notebook/script repos.
- Node.js 20+ is required for `get-shit-done/`.
- Jupyter-capable local/devcontainer setup is effectively required for many workflows.
- `get-shit-done/` is packaged as an npm CLI (`get-shit-done-cc`).
- The Python/MIDI repos look more like research or local tooling projects than deployed services.
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

## Overall Convention Level
## Observed Conventions
- Utility and model code use regular Python modules with direct function/class definitions, for example `demovaebar-choro/funcoesUteis/utilProcessing.py` and `genArts2025/poly_dis/model.py`.
- Comments and docstrings are mixed English/Portuguese.
- Notebook-first development is common, so conventions are often implicit in exploratory cells rather than enforced through package tooling.
- Validation is local and manual, for example shape checks in `demovaebar-choro/funcoesUteis/utilProcessing.py`.
- `PolyDisVAE` and associated encoder/decoder imports are mirrored across multiple `poly_dis/model.py` files.
- PyTorch modules use class-based organization and helper methods rather than extensive framework abstraction.
- Markdown workflows/templates are consistently kebab-cased in `get-shit-done/get-shit-done/workflows/` and `get-shit-done/get-shit-done/templates/`.
- Tests are consistently named `*.test.cjs` under `get-shit-done/tests/`.
- Configuration and packaging follow standard Node package conventions via `get-shit-done/package.json`.
## Naming Conventions
- Python files mix snake_case and legacy mixed-case names like `midiOutputQuantization.py`.
- Notebook files are descriptive and often mixed-case, like `LatentComposition.ipynb`.
- Markdown/workflow files in `get-shit-done/` are strongly standardized with kebab-case names.
## Error Handling Patterns
- Python utilities use direct exceptions and local guards.
- Notebook workflows likely rely on iterative reruns rather than centralized error boundaries.
- `get-shit-done/` appears more deliberate because of its test coverage and packaged structure.
## Hygiene Signals
- Jupyter checkpoint folders are committed in several places.
- Generated binary/media artifacts are committed in multiple folders.
- No consistent root-level linting or formatting configuration surfaced for the workspace as a whole.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

## Pattern Overview
- Several nested git repositories coexist under one top-level workspace.
- Python work is largely notebook-driven and artifact-heavy rather than service-oriented.
- Core model code is duplicated or mirrored across multiple subprojects through similarly named `poly_dis/` packages.
- `get-shit-done/` is the only clearly productized, tested, and packaged subsystem.
## Layers
- Purpose: run exploratory notebooks, latent-space experiments, and dataset analysis.
- Contains: `*.ipynb`, plot outputs, markdown notes.
- Depends on: Python scientific stack, local datasets, model modules.
- Used by: researchers/developers running local analysis.
- Purpose: define reusable neural network/model components for symbolic music workflows.
- Contains: `poly_dis/model.py` and `poly_dis/dl_modules/*` across `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`.
- Depends on: `torch` and associated utility modules.
- Used by: notebooks and helper scripts.
- Purpose: transform MIDI timing/notes and emit quantized representations.
- Contains: `demovaebar-choro/funcoesUteis/utilProcessing.py`, `genArts2025/midiOutputQuantization.py`, `demovaebar-choro/midiOutputQuantization.py`.
- Depends on: `pretty_midi`, `numpy`, plotting/data libraries.
- Used by: notebook workflows and generated output pipelines.
- Purpose: package the GSD system as a reusable CLI with workflows, templates, and tests.
- Contains: `get-shit-done/bin/`, `get-shit-done/commands/`, `get-shit-done/get-shit-done/workflows/`, `get-shit-done/tests/`.
- Depends on: Node.js, npm tooling, markdown assets, scripts.
- Used by: end users of the GSD package and contributors to that repo.
## Data Flow
## Entry Points
- `main.py`: top-level scratch entry used as a minimal Python check.
- Notebook entry points across the Python repos.
- `get-shit-done/bin/install.js`: packaged CLI entry.
## Cross-Cutting Concerns
- Reproducibility depends on local notebooks, datasets, and outputs.
- Repeated `poly_dis` implementations suggest shared concepts without a single extracted package.
- Nested `.git` directories create important ownership and release boundaries.
<!-- GSD:architecture-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd:quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd:debug` for investigation and bug fixing
- `/gsd:execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd:profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
