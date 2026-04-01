# Code Conventions

**Analysis Date:** 2026-04-01

## Overall Convention Level

This workspace does not behave like a single uniformly governed codebase. Conventions are strongest in `get-shit-done/`, moderate inside repeated Python model modules, and loose in notebook-heavy research areas.

## Observed Conventions

**Python research repos:**
- Utility and model code use regular Python modules with direct function/class definitions, for example `demovaebar-choro/funcoesUteis/utilProcessing.py` and `genArts2025/poly_dis/model.py`.
- Comments and docstrings are mixed English/Portuguese.
- Notebook-first development is common, so conventions are often implicit in exploratory cells rather than enforced through package tooling.
- Validation is local and manual, for example shape checks in `demovaebar-choro/funcoesUteis/utilProcessing.py`.

**Repeated model pattern:**
- `PolyDisVAE` and associated encoder/decoder imports are mirrored across multiple `poly_dis/model.py` files.
- PyTorch modules use class-based organization and helper methods rather than extensive framework abstraction.

**GSD repo conventions:**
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

---
*Convention analysis: 2026-04-01*
*Update when formatting, linting, or project-wide standards are introduced*
