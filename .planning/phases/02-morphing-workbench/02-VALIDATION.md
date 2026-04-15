---
phase: 2
slug: morphing-workbench
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-02
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | `pytest` |
| **Config file** | none — Wave 0 installs |
| **Quick run command** | `python3 -m pytest tests/test_morphing_workbench.py -q` |
| **Full suite command** | `python3 -m pytest -q` |
| **Estimated runtime** | ~30 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python3 -m pytest tests/test_morphing_workbench.py -q`
- **After every plan wave:** Run `python3 -m pytest -q`
- **Before `$gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 30 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 0 | PIPE-04 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_chunked_morph_run_carries_approximation_notes -q` | ❌ W0 | ⬜ pending |
| 02-01-02 | 01 | 0 | TRAN-02 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_adapter_morphs_source_pair -q` | ❌ W0 | ⬜ pending |
| 02-01-03 | 01 | 0 | TRAN-04 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_morph_count_means_number_of_intermediates -q` | ❌ W0 | ⬜ pending |
| 02-01-04 | 01 | 1 | PREV-01 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_preview_audio_artifact_is_generated -q` | ❌ W0 | ⬜ pending |
| 02-01-05 | 01 | 1 | PREV-02 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_piano_roll_figure_is_generated -q` | ❌ W0 | ⬜ pending |
| 02-01-06 | 01 | 1 | PREV-03 | integration | `python3 -m pytest tests/test_morphing_workbench.py::test_compare_payload_contains_sources_and_results -q` | ❌ W0 | ⬜ pending |
| 02-01-07 | 01 | 1 | PREV-04 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_session_exposes_multiple_variants -q` | ❌ W0 | ⬜ pending |
| 02-01-08 | 01 | 1 | TRAN-06 | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_session_accumulates_runs -q` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_morphing_workbench.py` — stubs for PIPE-04, TRAN-02, TRAN-04, TRAN-06, PREV-01, PREV-02, PREV-03, PREV-04
- [ ] `python3 -m pip install -e .[dev]` — install pytest in the active environment
- [ ] Preview test fixtures for short and long MIDI examples
- [ ] Manual validation note template for listening across multiple morph families

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Morph family is musically useful and comparison-ready | TRAN-02, TRAN-04, PREV-03, PREV-04 | Composer judgment and listening quality cannot be reduced to unit assertions | Run the UI with two real MIDI sources, generate at least two morph families with different intermediary counts, compare results side by side, and record which variants feel compositionally usable. |
| Chunked long-form handling remains transparent without blocking flow | PIPE-04 | User experience and warning adequacy need direct observation | Load material beyond native local scope, confirm the run succeeds, verify approximation notes are visible, and note whether the workflow still feels smooth. |
| Audio preview and piano-roll comparison support actual evaluation | PREV-01, PREV-02, PREV-03 | Visual/audio pairing quality is experiential | Listen to generated intermediates while inspecting the static piano roll and record whether the pairing helps qualitative musical evaluation. |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 30s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
