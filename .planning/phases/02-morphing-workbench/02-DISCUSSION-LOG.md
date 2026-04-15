# Phase 2: Morphing Workbench - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-02T12:10:51+02:00
**Phase:** 02-Morphing Workbench
**Areas discussed:** Morph output shape, Longer-material handling, Audition and visual comparison, Session and run management

---

## Morph output shape

| Option | Description | Selected |
|--------|-------------|----------|
| Single result | One representative morph per run | |
| Fixed path | A family of intermediaries between A and B | ✓ |
| Small compare-set | A limited subset of generated morphs | |

**User's choice:** A run should return the whole family of morphs generated for that run.
**Notes:** The requested number means the number of intermediaries between A and B. If the user asks for 5, they want to see and hear 5 intermediaries; if they ask for 7, they want 7.

---

## Longer-material handling

| Option | Description | Selected |
|--------|-------------|----------|
| Strict native scope | Reject or heavily limit anything above native model length | |
| Transparent chunking | Accept longer material and process it through structured chunking/concatenation | ✓ |
| Hidden approximation | Accept longer material without telling the user how it is handled | |

**User's choice:** Longer material should be accepted and handled through a well-structured concatenation program.
**Notes:** A 4-bar example should not matter to the person using the interface as a usability burden. Documentation can explain that the model encodes local 2-bar units and that the system concatenates them.

---

## Audition and visual comparison

| Option | Description | Selected |
|--------|-------------|----------|
| Audio first | Player only, visual inspection secondary | |
| Side-by-side audio + piano roll | Static piano roll and player shown together | ✓ |
| Piano-roll first | Visual focus, listening secondary | |

**User's choice:** Side-by-side piano roll and player.
**Notes:** The piano roll can be static, figure-like, with no moving cursor required. The important thing is to see the symbolic shape while hearing the result.

---

## Session and run management

| Option | Description | Selected |
|--------|-------------|----------|
| Replace previous run | Each new run overwrites the last | |
| Accumulate in current session only | Keep runs in memory while the app stays open | |
| Accumulate and allow explicit save/reopen | Keep runs in session, and let saved sessions be reopened later | ✓ |

**User's choice:** Accumulate runs in the current interface session, and allow explicit session saving/reopening.
**Notes:** If the user does not save, the session can die with the interface. Save/reopen is desirable, but unsaved state does not need to persist automatically.

---

## the agent's Discretion

- Exact UI layout for accumulated runs
- Exact chunk warning phrasing
- Exact persistence file format for saved sessions

## Deferred Ideas

None.
