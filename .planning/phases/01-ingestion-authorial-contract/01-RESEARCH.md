# Phase 01 Research: Ingestion & Authorial Contract

**Date:** 2026-04-01
**Phase:** 01 - Ingestion & Authorial Contract

## Objective

Research what is needed to plan Phase 1 well: a clean repository foundation, warning-aware two-MIDI intake, a stable model adapter boundary, an app-like laboratory shell, and a process/journal ritual that supports manual artistic validation.

## Key Findings

### 1. The safest vertical slice is repo scaffold + ingest/analyze core + thin Gradio shell
- Phase 1 should not try to build the full transformation workbench.
- The fastest credible authorial slice is:
  1. new repo/package scaffold
  2. ingest + warning analysis + encode/decode adapter contract
  3. a thin Gradio shell that exposes upload, inspection, and reconstruction
- This directly matches the approved phase context and reduces the risk of building UI before contracts stabilize.

### 2. Gradio is a strong fit for the first lab-panel UI
- It already supports file inputs, audio outputs, plots, tabs/sections, and low-friction Python integration.
- It is suitable for a "lab tool" interface even if it is not a polished product frontend.
- The UI should remain thin: orchestration only, not core musical logic.

### 3. Warning logic needs its own preprocessing layer
- Warnings should not be ad hoc UI strings.
- Phase 1 should define a preprocessing result structure that includes:
  - input metadata
  - warning list
  - approximation notes
  - segment/quantization decisions
- This is the cleanest way to support both upload-time warnings and deeper post-analysis warnings.

### 4. The model adapter should be intentionally narrow in Phase 1
- The adapter only needs to stabilize around:
  - loading model assets / weights
  - encode
  - decode
- Sampling, morphing, and projection methods can arrive later as long as the adapter boundary already exists.
- Adapter code should isolate model-specific tensor shapes, file paths, and conventions from the UI layer.

### 5. Reference code should be mined, not migrated wholesale
- Existing logic in `demovaebar-choro/` and `genArts2025/` is useful for understanding:
  - current encode/decode flow
  - `pretty_midi` utilities
  - model-loading conventions
- The new repo should reframe this into cleaner modules rather than inherit notebook/demo sprawl.

### 6. Phase 1 still benefits from small automated checks
- Manual artistic validation is mandatory, but a few automated checks will stabilize the phase:
  - ingest accepts two MIDI paths/files
  - warning analysis returns structured warning objects
  - adapter encode/decode functions have stable signatures
  - app shell can instantiate without import errors
- Artistic success still requires human review and journaling.

## Recommended Phase 1 Module Shape

A practical first repo structure:
- `temas/`
- `temas/model/` for adapter logic
- `temas/midi/` for intake, analysis, and warning generation
- `temas/ui/` for Gradio shell and UI helpers
- `notes/` for warning language / design notes
- `journal/` for process writing
- `tests/` for minimal automated coverage of intake, warnings, and adapter contracts

## Planning Implications

- Split the phase into foundation, core pipeline, and UI integration work.
- Keep manual validation explicit inside the plans.
- Include a dedicated warning-style document in the new repo.
- Include at least one journal artifact and one creative/listening checkpoint in Phase 1 execution.

## Validation Architecture

Phase 1 should use lightweight automated verification plus explicit manual artistic checks.

Suggested validation split:
- automated: import tests, ingest/warning shape checks, adapter signature and smoke tests
- manual: load two personal MIDIs, inspect warnings, run encode/decode, compare what is preserved or distorted, record reflections in `journal/`

Nyquist implication:
- Phase 1 can be validation-compliant if the plans create minimal test infrastructure early and pair it with explicit manual-only verifications.

## Risks to Watch

- Building a UI that hides approximation details
- Letting the new repo mirror the current workspace sprawl
- Coupling the UI directly to demo-specific model code
- Delaying authorial feedback until after too much infrastructure work

## Sources

- `.planning/phases/01-ingestion-authorial-contract/01-CONTEXT.md`
- `.planning/research/SUMMARY.md`
- `.planning/research/ARCHITECTURE.md`
- `.planning/research/PITFALLS.md`
- `CLAUDE.md`
- Reference code in `demovaebar-choro/` and `genArts2025/`
