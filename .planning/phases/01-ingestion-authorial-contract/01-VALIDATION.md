---
phase: 01
slug: ingestion-authorial-contract
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-01
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest |
| **Config file** | none - Wave 0 creates minimal pytest setup |
| **Quick run command** | `python -m pytest tests/test_intake.py tests/test_adapter.py -q` |
| **Full suite command** | `python -m pytest tests -q` |
| **Estimated runtime** | ~10 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/test_intake.py tests/test_adapter.py -q`
- **After every plan wave:** Run `python -m pytest tests -q`
- **Before `$gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01 | 1 | UX-01 | smoke | `python -m pytest tests/test_repo_scaffold.py -q` | ❌ W0 | ⬜ pending |
| 01-02-01 | 02 | 1 | INPT-02 | unit | `python -m pytest tests/test_intake.py -q` | ❌ W0 | ⬜ pending |
| 01-02-02 | 02 | 1 | PIPE-01 | unit | `python -m pytest tests/test_adapter.py -q` | ❌ W0 | ⬜ pending |
| 01-03-01 | 03 | 2 | UX-03 | smoke | `python -m pytest tests/test_app_shell.py -q` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_repo_scaffold.py` — scaffold and documentation smoke checks
- [ ] `tests/test_intake.py` — ingest and warning-shape tests
- [ ] `tests/test_adapter.py` — model adapter signature/smoke tests
- [ ] `tests/test_app_shell.py` — Gradio shell import/smoke tests
- [ ] `pytest` setup — if not already available in the new repo environment

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Warnings feel short, objective, and usable | INPT-03 | tone and usefulness are artistic/UX judgments | Load two personal MIDIs, review warnings after upload and after analysis, note whether language is clear and non-blocking |
| Encode/decode results support grounded artistic inspection | PIPE-03, VAL-01 | musical usefulness cannot be reduced to pass/fail automation | Run reconstruction on two personal MIDIs, inspect what survives or distorts, and record reflections in `journal/` |
| Phase 1 creative exercise is meaningful rather than bureaucratic | VAL-03, VAL-04 | requires subjective artistic reflection | Complete the first journal exercise and note both material observations and affordance reflections |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 15s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
