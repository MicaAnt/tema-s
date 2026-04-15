# Phase 02 Debug Tracker

Date: 2026-04-03
Status: open

## Context

This tracker captures the first real integrated manual evaluation of the Phase 2 workbench.

The user is satisfied with the direction. `02-08` is now closed as sufficient to enter controlled creative exploration, but Phase 2 as a whole is not approved yet.

## Working Structure

The 02-08 hardening pass is now split into five internal subphases to avoid thrashing:

- `A` UI stabilization
- `B` performance profiling
- `C` notebook reconciliation
- `D` performance refactor
- `E` final audio UX

Rule:

- do not keep iterating on audio UX guesses before profiling and notebook reconciliation are complete
- treat performance as the main structural problem
- treat audio/render UX as secondary until the real bottleneck is measured

## Global Concern

### D-00 Performance

- Symptom: generating `5` morphs took more than `750s`
- Severity: high
- Category: performance / usability
- Notes: this may come from repeated real-model decode plus per-result preview generation
- Files to inspect:
  - `temas/model/adapter.py`
  - `temas/model/decode.py`
  - `temas/model/preview.py`
  - `temas/ui/app.py`

## Issues

### D-01 Missing source previews

- Symptom: Source A and Source B do not expose piano roll + audio preview
- Severity: critical
- Category: UI / evaluation workflow
- Expected:
  - source previews visible before or alongside the morph family
  - piano roll + audio for both input MIDIs
- Files to inspect:
  - `temas/ui/app.py`
  - `temas/model/preview.py`
  - `temas/ui/view_models.py`

### D-02 Audio preview should sound like piano

- Symptom: current audio preview sounds like sine-wave synthesis
- Severity: critical
- Category: preview fidelity
- Expected:
  - preview uses piano timbre by default
- Files to inspect:
  - `temas/model/preview.py`
  - possible artifact/export helpers in `temas/ui/session_store.py`

### D-03 Weights path semantics are unclear

- Symptom: it is not clear whether `Weights path` is optional, what files are valid, and what default model is being loaded
- Severity: high
- Category: UX / model provenance
- Expected:
  - explicit explanation in UI
  - clear default: vendored Wang et al. ISMIR 2020 PolyDis weights
  - explicit support or rejection for alternate binary weight files
- Files to inspect:
  - `temas/ui/app.py`
  - `temas/model/backend_polydis.py`

### D-04 Layout priority is wrong

- Symptom: highlighted downloadable artifact and warnings should appear above the family gallery
- Severity: high
- Category: UI hierarchy
- Expected:
  - current selected/downloadable artifact and warnings shown before the full morph family panel
  - warnings visually emphasized so they cannot be missed during evaluation
- Files to inspect:
  - `temas/ui/app.py`
  - `temas/ui/layout.py`

### D-05 Download must be MIDI

- Symptom: download needs to produce a MIDI file, not only preview media
- Severity: critical
- Category: composer workflow / export
- Expected:
  - selected result can be downloaded as `.mid`
- Files to inspect:
  - `temas/model/decode.py`
  - `temas/model/preview.py`
  - `temas/ui/app.py`
  - `temas/ui/session_store.py`

### D-06 Session reuses old sources incorrectly

- Symptom: in the same session, changing file paths still reuses the first loaded pair
- Severity: critical
- Category: session logic
- Expected:
  - if source paths change, the pair reloads
  - reuse only happens when the source inputs are unchanged
- Files to inspect:
  - `temas/ui/app.py`
  - `temas/ui/view_models.py`

### D-07 Incorrect warning wording for accepted model inputs

- Symptom: the current warning language is wrong; binary/quaternion inputs are valid in the user's workflow
- Severity: critical
- Category: warning semantics
- Expected:
  - warnings must match the real accepted model pipeline
  - no misleading language about invalid binary/quaternion representations
- Files to inspect:
  - `temas/midi/intake.py`
  - `temas/midi/types.py`
  - `temas/model/features.py`
  - `temas/ui/inspect.py`

### D-08 Missing warning for tuplet/triplet material

- Symptom: a MIDI containing a triplet produced no warning
- Severity: critical
- Category: symbolic preprocessing / warning detection
- Expected:
  - warnings should be generated from the MIDI content itself
  - warnings must explicitly identify which source file triggered them
  - tuplets/triplets that do not fit the current quantization assumptions should be flagged
- Files to inspect:
  - `temas/midi/intake.py`
  - `temas/model/features.py`
  - `temas/midi/types.py`

### D-09 Different total beat counts should warn explicitly

- Symptom: source pairs with different total beat counts create morph/projection risk
- Severity: critical
- Category: morph compatibility / projection compatibility
- Expected:
  - intake or morph preparation warns explicitly when Source A and Source B have different total beat counts
  - warning must say this can affect both morphing and projection
  - warning must identify which file has which beat count
- Files to inspect:
  - `temas/midi/intake.py`
  - `temas/model/features.py`
  - `temas/model/morphing.py`
  - `temas/midi/types.py`

### D-10 Performance optimization strategy

- Symptom: generating `5` morphs took more than `750s`
- Severity: critical
- Category: performance / usability
- Expected:
  - identify the dominant cost centers first
  - define an explicit optimization strategy instead of leaving performance as a vague future concern
  - likely targets include model reloads, repeated decode, repeated preview generation, and repeated synth/export work
- Files to inspect:
  - `temas/model/adapter.py`
  - `temas/model/decode.py`
  - `temas/model/preview.py`
  - `temas/ui/app.py`
  - tests/profiling helpers as needed

### D-11 Notebook/app mismatch hypothesis

- Symptom: notebooks reportedly perform encode/decode much faster than the integrated workbench
- Severity: critical
- Category: architecture / performance
- Expected:
  - compare notebook path and app path explicitly
  - identify extra steps, repeated work, or runtime differences introduced by the app layer
  - use that comparison to drive refactors instead of guessing
- Files to inspect:
  - `temas/model/adapter.py`
  - `temas/model/latents.py`
  - `temas/model/decode.py`
  - relevant notebook/reference flow notes

## Proposed Fix Order

1. `D-06` session source reload bug
2. `D-07` incorrect warning wording
3. `D-08` missing tuplet/triplet warning
4. `D-09` different beat-count warning for morph/projection
5. `D-01` source previews
6. `D-02` piano timbre for previews
7. `D-03` weights path clarity
8. `D-04` layout hierarchy with stronger warning emphasis
9. `D-05` MIDI download
10. `D-00` + `D-10` performance profiling and optimization strategy
11. `D-11` notebook/app mismatch analysis

## Why This Order

- First fix correctness bugs that can invalidate testing.
- Then improve evaluation surfaces so the user can test musically.
- Then add export.
- Then profile and optimize performance with a concrete strategy once the workflow is stable enough to measure honestly.
- Then reconcile the app path with the notebook path before further UX iteration.

## Approval Rule

Do not approve Phase 2 until:

- the warnings are semantically correct
- the warnings identify the triggering source clearly enough for the user to act on them
- source changes work correctly inside the same session
- tuplet/triplet warnings are emitted from real MIDI input
- beat-count mismatch warnings exist for morph/projection risk
- source previews and morph previews are usable for musical evaluation
- MIDI download exists

## Progress Snapshot

- `D-06` fixed in code: pair reuse now depends on matching paths + metadata
- `D-07` fixed in code: extension wording is softer and content-aware
- `D-08` fixed in code: tuplet/triplet timing can now trigger a warning from MIDI content
- `D-09` fixed in code: beat-count mismatch now warns explicitly for morph/projection risk
- `D-01` implemented in code: source A/B previews now exist in the compare surface
- `D-02` implemented in code: previews now use a piano-like synth path instead of the old simple tone
- `D-03` implemented in code: weights-path field now explains the default vendored PolyDis checkpoint and optional `.pt` override
- `D-04` implemented in code: warnings and selected export are moved above the family gallery, and warnings are visually emphasized
- `D-05` implemented in code: selected result now exposes MIDI download
- `D-00` and `D-10` partially addressed: the workbench is now MIDI-first with lazy audio, but performance is still too slow overall
- `D-11` open: notebook/app mismatch has not been fully explained yet and is now a formal hardening target

## Profiling Snapshot

- `1 morph`, short-form, notebook-like path: about `33s`
- `1 morph`, short-form, app-like path: about `25s` with warm model cache
- `3 morphs`, short-form, notebook-like path: about `100s`

Current interpretation:

- the dominant cost is repeated real decode inside `adapter.morph`
- preview/audio work is now secondary after the MIDI-first refactor
- the app layer is not the main source of the slowdown; the decode path itself is

Follow-up improvement:

- batching decode across alphas inside `adapter.morph` brought the app-like `3 morphs` short-form profile down to about `42s`
- decode is still the main bottleneck, but the current runtime is materially better than the earlier state

## 2026-04-07 Manual Checkpoint

User feedback after testing the optimized MIDI-first workbench:

- Performance improved considerably, but another optimization round is still desired.
- `Render Audio For Selected Result` is not working well enough for the intended comparison workflow.
- Audio rendering must be individual per morph, not global/selected-only.
- Audio still does not sound like piano to the user.
- Warning/readability styling still has white text on a white or too-light background.
- The next target is a compositional comparison flow: every morph should be understandable as a musical object with its own plot, MIDI action, and render action.

### D-12 Per-morph render controls

- Symptom: audio rendering is selected-result/global rather than local to each morph card
- Severity: critical
- Category: UI / compositional comparison workflow
- Expected:
  - each morph card exposes its own render affordance
  - the user does not need to guess which result is selected before rendering
  - source A and Source B can keep their own MIDI/play affordance, but morph outputs need local render controls
- Files to inspect:
  - `temas/ui/app.py`
  - `temas/ui/view_models.py`
  - `temas/model/preview.py`
  - `tests/test_morphing_workbench.py`

### D-13 Piano timbre validation

- Symptom: rendered audio still does not sound like piano to the user
- Severity: critical
- Category: audio UX / musical evaluation
- Expected:
  - either use a more piano-like synthesis path
  - or clearly label the sound as a lightweight synthetic preview if real piano timbre is not feasible yet
  - do not block MIDI export on audio quality
- Files to inspect:
  - `temas/model/preview.py`
  - `temas/ui/app.py`
  - `tests/test_preview.py`

Routing update:

- Piano timbre is now split into dedicated follow-up stage `02-13`.
- `02-08` should not keep blocking same-length creative exploration on timbre if MIDI export, BPM, and warnings are acceptable.
- The current fallback must remain labeled as synthetic/non-sampled until `02-13` resolves SoundFont or sampler support.

### D-14 Warning contrast/readability

- Symptom: warning text can still appear white on white or otherwise unreadable
- Severity: critical
- Category: UI / readability
- Expected:
  - warning text has explicit dark foreground color
  - warning panel has an explicit contrasting background
  - success/no-warning panel also has explicit readable colors
- Files to inspect:
  - `temas/ui/app.py`
  - `tests/test_morphing_workbench.py`

### D-15 Second optimization round

- Symptom: runtime is materially better but still not ideal for repeated compositional testing
- Severity: high
- Category: performance / usability
- Expected:
  - preserve the current measured improvement
  - investigate another decode-path optimization before making large UI changes
  - keep manual tests focused on `1` morph and `3` morphs first
- Files to inspect:
  - `temas/model/adapter.py`
  - `temas/model/decode.py`
  - `temas/model/profiling.py`
  - `journal/2026-04-03-phase-02-profiling-and-reconciliation.md`

### D-17 Generated morph MIDI does not preserve source BPM

- Symptom: generated morph MIDIs play too fast compared with the source files
- Severity: critical
- Category: MIDI export / compositional evaluation
- Expected:
  - source BPM is captured during MIDI feature preparation
  - real decoded symbolic notes carry BPM
  - generated MIDI export writes a tempo map using that BPM
  - retest confirms generated morph MIDI no longer plays at the wrong speed
- Files inspected:
  - `temas/model/features.py`
  - `temas/model/adapter.py`
  - `temas/model/decode.py`
  - `temas/model/preview.py`
  - `tests/test_model_features.py`
  - `tests/test_preview.py`
  - `tests/test_real_morph_pipeline.py`

## 2026-04-07 Revised Fix Order

1. `D-14` warning contrast/readability, because it is a simple blocker for any manual test
2. `D-12` per-morph render controls, because the comparison workflow is compromised without local render actions
3. `D-13` piano timbre validation, because rendered previews are still musically misleading
4. `D-15` second optimization round, because runtime is better but still worth improving before longer debug sessions
5. update the manual test file before handing the UI back to the user

## 2026-04-07 Implementation Snapshot

- `D-14` addressed in code: warning HTML now sets explicit foreground/background colors for both warning and no-warning states.
- `D-12` addressed in code: the UI now creates up to 12 result-specific render controls, matching the slider maximum, so each morph can be rendered by result id.
- `D-13` partially addressed in code: audio rendering tries a configured/common SoundFont path first; fallback is now explicitly described as a lightweight piano-like synth, not a sampled piano.
- `D-15` addressed with a small safe optimization: `adapter.morph` no longer computes the same latent interpolation twice per alpha.

Focused validation:

- `python -m pytest tests/test_preview.py -q` -> `3 passed`
- `python -m pytest tests/test_morphing_workbench.py -k 'warning_html_uses_explicit_readable_colors or render_slot_updates_are_local_to_each_morph or result_audio_can_be_rendered_by_family_index' -q` -> `3 passed`
- `python -m pytest tests/test_real_morph_pipeline.py -k 'produces_decoded_results' -q` -> `1 passed`

Latest short-fixture profile:

- app-like `3` morphs total: about `8.03s`
- `adapter.morph`: about `3.63s`
- preview append: about `1.24s`
- render first result audio: about `0.003s`

Manual validation is still required on real project MIDIs because the profile above uses the short fixture.

## 2026-04-07 Test 1 Failure

Manual Test 1 was run with:

- Source A: `./temas/midiFiles/Nazareth1.mid`
- Source B: `./temas/midiFiles/Paganini1.mid`
- morph count: `1`

Verdict:

- Test 1 failed.
- Do not continue to Test 2 until these issues are fixed.

Findings:

- Runtime was approximately `300s`, but the UI does not preserve/display elapsed time after completion.
- Warning readability is acceptable now.
- The morph card action model is still unsatisfactory.
- The user wants audio render controls inside each morph card, next to the piano roll and MIDI action.
- The current rendered audio still does not sound like piano and feels like a regression.

### D-16 Runtime display after generation

- Symptom: elapsed runtime disappears or is not visible after generation
- Severity: high
- Category: UX / performance observability
- Expected:
  - completion status includes elapsed runtime
  - user can record runtime without manually watching the process
- Files to inspect:
  - `temas/ui/app.py`

### Revised Immediate Fix Order

1. `D-12` rework per-morph render controls so they are inside/next to each morph card, not visually separated below the gallery
2. `D-16` display elapsed runtime after generation
3. `D-13` investigate real SoundFont availability and stop presenting fallback audio as acceptable piano
4. rerun only Manual Test 1

### 2026-04-07 Test 1 Fix Pass

- `D-12` updated in code: morph results now render as Gradio result cards, not only HTML summary plus a separate render area. Each visible card contains its piano roll, MIDI HTML action, local render button, and local audio output slot.
- `D-16` updated in code: generation status now includes elapsed runtime, e.g. `generated 1 morph in Ns`.
- `D-13` checked against the container: no `.sf2`/`.sf3` SoundFont was found under `/usr/share`. The code still supports `TEMA_S_SOUNDFONT`; without it, fallback audio is labeled as a lightweight piano-like synthetic preview, not a sampled piano.

Focused validation:

- `python -m py_compile temas/ui/app.py tests/test_morphing_workbench.py` -> passed
- `python -m pytest tests/test_morphing_workbench.py -k 'render_slot_updates_are_local_to_each_morph or compare_surface_exposes_side_by_side_piano_roll_and_audio_concepts' -q` -> `2 passed`

Next manual action:

- rerun only Manual Test 1

### 2026-04-07 Test 1 Second Failure Notes

The user reran Test 1 and it still failed.

Additional findings:

- MIDI action should not say `Play / Download`; it should say only `Download MIDI`.
- The morph-local render action works, but the audio still does not sound like piano.
- Source A and Source B still need audio preview/render controls.
- A stray legacy piano roll appears at the bottom of the page after the card.
- The user asked whether MIDI Grand Piano program code should solve this; answer: the exported MIDI uses program `0`, but rendered audio needs a SoundFont/sampler to sound like real piano.

Second fix pass:

- changed MIDI action labels to `Download MIDI`
- added on-demand source audio render buttons for Source A and Source B
- hid the stray legacy selected-result piano roll
- checked environment: no `fluidsynth`, no `timidity`, and no `.sf2`/`.sf3` SoundFont under `/usr/share`

Next manual action:

- rerun only Manual Test 1 again

## 2026-04-07 Reorganized Open Fronts

Manual testing continued and the workbench is now open in three fronts:

1. Warning policy
2. File length / total beat-count policy
3. Audio rendering policy

### Warning Policy Findings

The current meter warning is wrong when meter is unknown:

```text
Meter differs from the model's training setup. Results may be approximate. (Observed meter: unknown. Expected one of ['2/4', '4/4'].)
```

This appeared for `Nazareth1.mid`, `Paganini1.mid`, `so_danco_samba_sample.mid`, and `Take_the_A_train_sample_tercina.mid`.

Interpretation:

- `unknown` meter is not evidence that the material is non-binary.
- These examples are binary-meter material according to the user.
- The tuplet warning for `Take_the_A_train_sample_tercina.mid` is useful and should stay.

New target:

- If meter is explicitly known and non-binary, warn.
- If meter is unknown, do not claim it differs from the training setup.
- If useful, emit a softer “meter could not be read” note rather than an incompatibility warning.

### File Length / Beat-Count Policy Findings

Testing `so_danco_samba_sample.mid` with `Nazareth1.mid` raised a design question:

- when source files have different lengths, should morph outputs use the longer file length?

This is now too important to keep as a debug sub-item.

Action:

- route file length and beat-count policy to dedicated `02-12` planning stage.

### Audio Rendering Policy Findings

The current render works, but it is not real piano.

Confirmed:

- exported/generated MIDI uses Acoustic Grand Piano program `0`
- no `fluidsynth`, no `timidity`, and no `.sf2`/`.sf3` SoundFont were found in the container

Action:

- either add/mount a SoundFont workflow
- or label audio as synthetic preview and keep MIDI as the primary compositional artifact

### Revised Next Work

1. Fix warning semantics first.
2. Move into `02-09` creative same-length morphing lab.
3. Then run `02-10` external MIDI export validation.
4. Treat metadata / MIDI reading / warning semantics as `02-11`.
5. Treat file length / beat-count behavior as `02-12`.
6. Treat audio rendering / piano timbre policy as `02-13`.
7. Do not approve Phase 2 until those policies are clear enough for the milestone.

### Warning Policy Implementation

- `unknown` meter now emits `meter-unknown` instead of `meter-mismatch`.
- `meter-unknown` explicitly says it is not treated as meter incompatibility.
- explicit non-binary meter values, such as `3/4`, still emit `meter-mismatch`.
- tuplet/triplet detection remains unchanged.

Focused tests added:

- `test_unknown_meter_is_not_reported_as_training_mismatch`
- `test_explicit_non_binary_meter_is_reported_as_training_mismatch`

Next manual retest:

- verify that `Nazareth1.mid`, `Paganini1.mid`, `so_danco_samba_sample.mid`, and `Take_the_A_train_sample_tercina.mid` no longer show the bogus “Meter differs from the model's training setup” warning when meter is merely unknown.

Smoke test on real project MIDI:

- `Nazareth1.mid` + `Paganini1.mid`: `meter-mismatch` gone; `meter-unknown` present.
- `Take_the_A_train_sample_tercina.mid` + `so_danco_samba_sample.mid`: `tuplet-grid-mismatch` remains for `Take_the_A_train_sample_tercina.mid`; `meter-mismatch` gone when meter is only unknown.

Verification:

- `python -m pytest tests/test_midi_analysis.py -q` -> `5 passed`
- `python -m pytest tests/test_intake.py tests/test_app_shell.py -q` -> `6 passed`
- `python -m py_compile temas/midi/analysis.py tests/test_midi_analysis.py` -> passed

## 2026-04-07 BPM Preservation Fix

The user found that generated morph MIDIs did not preserve the original BPM and therefore played too fast.

Implementation:

- `prepare_model_inputs` records `source_bpm`.
- `adapter.morph` uses the source BPM unless an explicit adapter BPM override is provided.
- decoded symbolic notes carry `bpm`.
- generated/exported MIDI writes that BPM into the PrettyMIDI tempo map.

Verification:

- `python -m py_compile temas/model/features.py temas/model/decode.py temas/model/adapter.py temas/model/preview.py tests/test_model_features.py tests/test_preview.py tests/test_real_morph_pipeline.py` -> passed
- `python -m pytest tests/test_preview.py tests/test_model_features.py -q` -> `13 passed`
- `python -m pytest tests/test_real_morph_pipeline.py -k produces_decoded_results -q` -> `1 passed`

Manual retest needed:

- Generate and download `1` morph from `Nazareth1.mid` + `Paganini1.mid`.
- Confirm the morph MIDI no longer plays much faster than the sources.

Manual retest result:

- Approved by the user on 2026-04-07.
- BPM preservation no longer blocks the transition to `02-09`.

## 2026-04-07 Closure

`02-08` is closed as sufficient to enter `02-09`.

Remaining concerns are routed to explicit follow-up stages:

- `02-11`: metadata, MIDI reading, and warning policy
- `02-12`: file length and total beat-count policy
- `02-13`: piano timbre and SoundFont rendering policy
- `python -m pytest tests/test_intake.py tests/test_app_shell.py -q` -> `6 passed`
- `python -m py_compile temas/midi/analysis.py tests/test_midi_analysis.py` -> passed
