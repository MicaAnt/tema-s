# Testing Landscape

**Analysis Date:** 2026-04-01

## Overall Picture

Testing is uneven across the workspace:
- `get-shit-done/` has a visible, structured automated test suite.
- The Python/MIDI research repos appear to rely mainly on notebooks, manual inspection, and generated artifacts.

## Automated Testing Present

**`get-shit-done/`:**
- Manifest: `get-shit-done/package.json`
- Test command: `npm test` via `node scripts/run-tests.cjs`
- Coverage command: `npm run test:coverage`
- Framework/tooling: `vitest`, `c8`, and custom scripts
- Test files: many focused tests in `get-shit-done/tests/`, including `security.test.cjs`, `roadmap.test.cjs`, `config.test.cjs`, and `execute-phase-wave.test.cjs`

## Minimal / Ad Hoc Testing

**Python side:**
- `demovaebar-choro/funcoesUteis/testeSoma.py` is the clearest explicit test-like file found.
- Notebook execution likely serves as de facto validation for behavior in `genArts2025/`, `demovaebar-choro/`, and `vae-tuning-texutres/`.
- Generated MIDI, plots, and HTML outputs seem to be used for result checking.

## Missing or Weak Testing Signals

- No root-level Python test runner config surfaced.
- No consistent CI/test harness was identified for the research repos.
- No obvious shared fixtures or regression datasets were found for the Python code.
- Notebook checkpoint commits suggest workflows are optimized for exploration rather than repeatable automated verification.

---
*Testing analysis: 2026-04-01*
*Update when automated tests or CI coverage expand*
