# Pitfalls Research

**Date:** 2026-04-01
**Project:** TEMA-S

## Pitfall 1: Building the UI before stabilizing representation contracts

**Why it happens:**
- The app feeling is attractive, so teams rush the interface before the encode/decode path is reliable.

**Warning signs:**
- UI callbacks contain model logic directly.
- Every preprocessing change forces UI rewrites.
- Warnings and edge cases are handled ad hoc in interface code.

**Prevention:**
- Define clean interfaces for preprocessing, model execution, comparison, and export first.

**Phase impact:**
- Must be addressed in the foundation phase.

## Pitfall 2: Pretending arbitrary MIDI support is fully solved

**Why it happens:**
- The desire for broad usability can hide the real training limits of the model.

**Warning signs:**
- No distinction between valid, risky, and approximate reconstructions.
- User cannot tell when quantization or chunking has altered the source heavily.

**Prevention:**
- Build a clear warning system and expose approximation explicitly in the UX.

**Phase impact:**
- Must be addressed in preprocessing and evaluation phases.

## Pitfall 3: Letting preview quality become a time sink

**Why it happens:**
- Audio preview is artistically important, so it is tempting to over-invest in playback sophistication too early.

**Warning signs:**
- Work stalls on synthesis polish before core transform reliability exists.
- Preview engine work starts to resemble DAW development.

**Prevention:**
- Keep v1 preview intentionally simple: piano-like rendering, enough for listening and comparison.

**Phase impact:**
- Important in the first end-to-end vertical slice.

## Pitfall 4: Mixing research notes, app artifacts, and source logic without structure

**Why it happens:**
- Artistic research projects often produce notebooks, exports, markdown notes, and code simultaneously.

**Warning signs:**
- No clear location for process notes.
- Output artifacts and source files become intermingled.
- The repository starts to resemble the current multi-artifact workspace.

**Prevention:**
- Define repo structure and artifact boundaries early.
- Give process writing a formal home in markdown from the start.

**Phase impact:**
- Must be addressed in project setup.

## Pitfall 5: Treating manual validation as informal instead of designed

**Why it happens:**
- Because evaluation is artistic, it can remain vague and hard to repeat.

**Warning signs:**
- No explicit listening tasks.
- No record of what sounded good, failed, or opened creative possibilities.
- Export compatibility checks happen inconsistently.

**Prevention:**
- Turn manual validation into structured checkpoints and creative exercises.
- Capture results in markdown after each phase.

**Phase impact:**
- Must be designed into the roadmap from the beginning.

## Source Basis

These pitfalls are synthesized from the user's goals, the current demo/workspace shape, and current primary documentation for the candidate libraries.
