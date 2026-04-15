# Phase 02 Compositional Debug Plan

Date: 2026-04-07

## Current User Feedback

The latest manual pass confirms that performance has improved considerably, but the workbench is not yet compositional enough.

Main issues:

- another optimization round is desired
- `Render Audio For Selected Result` is not the right interaction model
- each morph needs its own render action
- the rendered audio still does not sound like piano
- warning styling is still unreadable in at least one state

## Working Goal

Move the workbench from "technically generating morphs" to "usable for compositional comparison."

That means:

- the whole morph family is visible
- each morph can be acted on locally
- MIDI remains the primary artifact
- audio is available per morph without forcing expensive eager rendering
- warnings are legible and actionable

## Implementation Order

1. Fix warning contrast/readability.
2. Replace the selected/global render interaction with per-morph render controls.
3. Validate or improve the piano-like synthesis path.
4. Run a second focused optimization pass if the local-render UI still feels too slow.
5. Update the manual test script before handing the UI back for testing.

## Implementation Notes

- Warning HTML now uses explicit dark foreground colors on explicit tinted backgrounds.
- The UI now exposes per-morph render slots keyed by result id, rather than relying only on `Render Audio For Selected Result`.
- Audio rendering now attempts a configured/common SoundFont path first and falls back to an explicitly labeled lightweight piano-like synth.
- A small adapter optimization removed duplicate latent interpolation work while preserving the batched decode path.

## Focused Test Results

- `python -m pytest tests/test_preview.py -q` -> `3 passed`
- `python -m pytest tests/test_morphing_workbench.py -k 'warning_html_uses_explicit_readable_colors or render_slot_updates_are_local_to_each_morph or result_audio_can_be_rendered_by_family_index' -q` -> `3 passed`
- `python -m pytest tests/test_real_morph_pipeline.py -k 'produces_decoded_results' -q` -> `1 passed`

## Latest Short-Fixture Profile

App-like `3` morph profile on `tests/fixtures/morphing/short_two_bar.mid`:

- total: `8.03s`
- load model: `3.13s`
- `adapter.morph`: `3.63s`
- append previews: `1.24s`
- compare payload: `0.01s`
- render first result audio: `0.003s`

This is a short fixture, not a guarantee for larger user MIDIs, but it confirms the optimized path is not dominated by audio rendering.

## Test 1 Fix Pass

Manual Test 1 failed because the user still did not see local audio rendering inside the morph card, runtime was not preserved in the UI, and the audio did not sound like piano.

Fixes applied:

- Morph results now use Gradio result cards with piano roll, MIDI action, local render button, and local audio output slot.
- Generation status now includes elapsed runtime.
- No `.sf2`/`.sf3` SoundFont was found under `/usr/share`; the code still supports `TEMA_S_SOUNDFONT` if a SoundFont is mounted later.
- The current fallback remains a lightweight synthetic preview and should not be treated as sampled piano.

Next action:

- rerun only Manual Test 1 from `.planning/phases/02-morphing-workbench/02-08-MANUAL-TESTS.md`

## Test 1 Second Fix Pass

Manual Test 1 still failed after the first card pass.

The second pass addressed:

- changing `Play / Download MIDI` labels to `Download MIDI`
- adding Source A and Source B on-demand audio render buttons
- hiding the stray legacy selected-result piano roll after the morph card area
- documenting that MIDI program `0` is Acoustic Grand Piano, but rendered audio still needs a SoundFont/sampler

Environment check:

- `fluidsynth`: not found
- `timidity`: not found
- `/usr/share/**/*.sf2` or `.sf3`: not found

This means the current audio fallback is synthetic unless a SoundFont is mounted and `TEMA_S_SOUNDFONT` is set.

## Warning Policy Cleanup

Manual testing showed that `unknown` meter was incorrectly reported as a model-training meter mismatch for binary-meter material.

Change:

- `unknown` meter now emits `meter-unknown`
- `meter-unknown` is not treated as incompatibility
- explicit non-binary meters such as `3/4` still emit `meter-mismatch`
- tuplet/triplet warnings remain active

Targeted retest:

- `Nazareth1.mid` and `Paganini1.mid` should no longer show the bogus meter-mismatch warning when meter is only unknown.
- `Take_the_A_train_sample_tercina.mid` should keep the tuplet warning.

Smoke test result:

- `Nazareth1.mid` and `Paganini1.mid` now report `meter-unknown`, not `meter-mismatch`.
- `Take_the_A_train_sample_tercina.mid` keeps `tuplet-grid-mismatch`.
- `so_danco_samba_sample.mid` reports `meter-unknown`, not `meter-mismatch`.

## Follow-Up Stage Reorganization

The user requested a cleaner sequence after closing `02-08`:

- `02-09`: creative same-length morphing lab
- `02-10`: external MIDI export validation
- `02-11`: metadata, MIDI reading, and warning policy
- `02-12`: file length and total beat-count policy
- `02-13`: piano timbre and SoundFont rendering policy

Rationale:

- first test musical usefulness on comparable source files
- then validate whether generated MIDIs are usable outside the browser
- then clarify metadata, MIDI reading, and warning semantics
- only after that decide the more complex different-length policy
- keep real piano timbre work isolated so it does not block the first creative MIDI lab

## BPM Preservation Fix

Manual testing found that generated morph MIDIs played too fast because exported morph notes were not preserving the source BPM.

Change:

- MIDI feature preparation records `source_bpm`
- the real morph/decode path carries that BPM into decoded symbolic notes
- generated MIDI exports now write a tempo map from that BPM

Verification:

- `python -m pytest tests/test_preview.py tests/test_model_features.py -q` -> `13 passed`
- `python -m pytest tests/test_real_morph_pipeline.py -k produces_decoded_results -q` -> `1 passed`

Manual retest:

- download a `1`-morph result from `Nazareth1.mid` + `Paganini1.mid`
- confirm it no longer plays much faster than the sources

Manual retest result:

- Approved by the user on 2026-04-07.
- BPM no longer blocks the same-length creative lab.

## 02-08 Closure

`02-08` is closed as sufficient to enter `02-09`.

Remaining work is deliberately split:

- `02-11`: metadata, MIDI reading, and warning policy
- `02-12`: file length and total beat-count policy
- `02-13`: piano timbre and SoundFont rendering policy

## Manual Test Artifact

The next manual pass should use:

- `.planning/phases/02-morphing-workbench/02-08-MANUAL-TESTS.md`

The goal is to avoid losing feedback in chat and make the next test run reproducible.
