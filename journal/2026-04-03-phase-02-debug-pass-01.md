# Phase 02 Debug Pass 01

Date: 2026-04-03

## Scope

First hardening pass for the integrated workbench, focused on:

- session source reload behavior
- warning wording
- MIDI-derived tuplet/triplet warnings

## Changes

### Session reload logic

- The workbench no longer reuses the previous `pair` blindly.
- It now reuses the loaded pair only when:
  - source A path matches
  - source B path matches
  - source A metadata matches
  - source B metadata matches

This is meant to fix the bug where changing files in the same session still processed the old pair.

### Warning wording

- The old extension warning was softened.
- Non-`.mid` / `.midi` suffixes are no longer treated as conceptually invalid by wording alone.
- The new message makes it explicit that TEMA-S will still inspect the file content if possible.

### Tuplet/triplet warning

- MIDI content is now inspected directly during source analysis.
- A new warning is emitted when note timing fits a triplet grid better than the current semiquaver grid.
- New warning code: `tuplet-grid-mismatch`

## Validation

Command:

```bash
python -m pytest tests/test_midi_analysis.py -q
```

Observed result:

- `2 passed`

## Note

The focused workbench reload test path is still expensive because it crosses the real model stack. The code path has been corrected, but broader integrated validation will continue in the next hardening steps.
