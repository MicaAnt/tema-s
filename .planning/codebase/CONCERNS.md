# Codebase Concerns

**Analysis Date:** 2026-04-01

## Highest-Impact Concerns

### 1. This is a workspace of multiple repos, not one coherent application
- Evidence: nested git directories in `get-shit-done/`, `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`
- Risk: planning or commits at the workspace root can accidentally mix unrelated work
- Mitigation: treat each nested repo as a separate delivery unit

### 2. Python environment and reproducibility are centralized but project manifests are fragmented
- Evidence: broad dependency list in `.devcontainer/requirements.txt`, but little visible per-project packaging metadata
- Risk: notebooks may work only in the devcontainer or with undocumented local state
- Mitigation: add per-subproject manifests or environment notes before major changes

### 3. Notebook-heavy workflows hide true execution paths
- Evidence: many `.ipynb` files across `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`
- Risk: critical logic may live in cells rather than reusable modules
- Mitigation: when stabilizing features, move reusable logic into modules and leave notebooks as orchestration layers

### 4. Model code appears duplicated across repos
- Evidence: similar `poly_dis/model.py` implementations in `genArts2025/` and `demovaebar-choro/`, plus related code in `vae-tuning-texutres/NotebooksVAESymTex/poly_dis/`
- Risk: fixes can diverge and bugs can repeat
- Mitigation: decide whether duplication is intentional or whether a shared package should exist

### 5. Artifact noise is high
- Evidence: committed `.ipynb_checkpoints/`, many `.png`, `.mid`, `.html`, and backup output folders like `genArts2025/MidiOutputsBKP/`
- Risk: important source changes are harder to notice
- Mitigation: establish clearer generated-artifact boundaries and ignore rules per repo

---
*Concern analysis: 2026-04-01*
*Update when repo boundaries, manifests, or artifact policies change*
