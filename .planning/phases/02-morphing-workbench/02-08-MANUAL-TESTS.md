# Phase 02-08 Manual Test Notes

Date: 2026-04-07
Status: closed as sufficient to enter `02-09`

## Current Verdict

The workbench is moving in the right direction, and the `02-08` debug pass is now closed as sufficient to enter the controlled creative lab.

The main comparison flow is closer to usable:

- morph cards are visible
- each morph has a MIDI download action
- each morph has an audio render action
- Source A and Source B have audio render controls
- warning text is readable

The following concerns are routed to separate follow-up stages and should not block `02-09`:

- `02-11-PLAN.md`: metadata, MIDI reading, and warning policy
- `02-12-PLAN.md`: file length / total beat-count behavior
- `02-13-PLAN.md`: piano timbre and SoundFont rendering policy

Do not approve the whole Phase 2 yet, but do proceed to `02-09`.

## Launch

```bash
cd /workspace/tema-s
source .venv/bin/activate
python -c 'from temas.ui.app import build_lab_app; app = build_lab_app(); app.launch(server_name="0.0.0.0", server_port=7860)'
```

## Baseline Inputs

- Source A: `./temas/midiFiles/Nazareth1.mid`
- Source B: `./temas/midiFiles/Paganini1.mid`
- Weights path: leave empty unless testing a different `.pt`

## Test 1: One Morph Baseline

Run:

- morph count: `1`

Result:

- Status: partially passed, but not clean enough for Phase 2 approval
- Runtime: about `264s` to `300s`
- Warning readability: passed
- Morph MIDI download: passed
- Morph local render action: passed
- Source A/B render controls: passed after fix
- Stray bottom piano roll: fixed after retest
- Audio timbre: failed as real piano, but not unusable as a synthetic preview

Notes:

- The UI should preserve runtime after generation. This is now implemented and should be checked in the next retest.
- MIDI action should say `Download MIDI`, not `Play / Download MIDI`. This is now implemented.
- The current audio renderer does not sound like a real grand piano.
- Generated morph MIDI previously ignored source tempo and played too fast. This is now fixed in code and must be retested.
- The generated/exported MIDI uses Acoustic Grand Piano program `0`, but MIDI program metadata alone does not make rendered audio sound like a piano. A SoundFont or sampler is required.
- Environment check found no `fluidsynth`, no `timidity`, and no `.sf2`/`.sf3` SoundFont under `/usr/share`.

## Test 2: Three Morph Family

Run:

- morph count: `3`

Result:

- Runtime: about `300s`
- Every morph has its own MIDI action: passed
- Every morph has its own render action: passed
- The family can be understood as a sequence: passed

Interpretation:

- The morph-family comparison UI is now broadly usable as a sequence.
- Runtime remains a concern for real project MIDI.
- This test does not resolve the warning policy or file-length policy issues.

## Test 2A: Piano Timbre

Result:

- Render audio works.
- The sound is not a real piano.
- The fallback sound is not horrible, but should not be presented as true piano rendering.

Routing decision:

- Piano timbre is moved to `02-13-PLAN.md`.
- Current `02-08` does not block creative exploration on piano timbre.
- For now, treat audio as a lightweight synthetic preview and make MIDI export the compositional artifact.

## Test 3: Source Reload And Different File Lengths

Inputs used:

- Source A or B changed to `./temas/midiFiles/so_danco_samba_sample.mid`
- Pair tested against `Nazareth1.mid`

Result:

- Source reload appears to work.
- Warning behavior failed.
- A beat-count / length mismatch warning was expected, but did not appear clearly enough.

Blocking question:

- If files have different total lengths, should the morph output have the length of the longer file?

Decision needed:

- File length / total beat-count behavior needs its own design stage before we use different-length material broadly.

## Test 4: Tuplet Warning Readability

Inputs used:

- `Take_the_A_train_sample_tercina.mid`
- `so_danco_samba_sample.mid`

Result:

- Tuplet warning: passed

Correct warning:

```text
[analysis] Take_the_A_train_sample_tercina.mid: Tuplet-like timing was detected against the current semiquaver grid. (At least one onset or release fits a triplet grid better than a 1/16 grid.)
```

Incorrect warning:

```text
[analysis] Take_the_A_train_sample_tercina.mid: Meter differs from the model's training setup. Results may be approximate. (Observed meter: unknown. Expected one of ['2/4', '4/4'].)
```

The meter warning is not acceptable in this form.

## Warning Problems To Fix

The following warning is wrong for `Nazareth1.mid`, `Paganini1.mid`, `so_danco_samba_sample.mid`, and `Take_the_A_train_sample_tercina.mid`:

```text
Meter differs from the model's training setup. Results may be approximate. (Observed meter: unknown. Expected one of ['2/4', '4/4'].)
```

Reason:

- These files are binary-meter material.
- The app is treating `unknown` as if it were evidence of incompatibility.
- Unknown meter should not automatically produce a “differs from training setup” warning.

Desired behavior:

- If meter is explicitly known and non-binary, warn.
- If meter is unknown, use a softer “meter could not be read” note only if it is useful.
- Do not warn that the meter differs from the model if the system simply failed to infer the meter.
- Preserve the tuplet warning because that one is useful and correct.

Implementation status:

- `unknown` meter is now reported as `meter-unknown`, not `meter-mismatch`.
- `meter-unknown` text should say that this is not treated as a meter incompatibility.
- Explicit non-binary meter, such as `3/4`, should still produce `meter-mismatch`.
- Tuplet/triplet warnings should remain unchanged.

Targeted retest:

- Run `Nazareth1.mid` + `Paganini1.mid`: there should be no “Meter differs from the model's training setup” warning if the only observed meter is `unknown`.
- Run `so_danco_samba_sample.mid`: same rule, no training mismatch warning from `unknown`.
- Run `Take_the_A_train_sample_tercina.mid`: the tuplet warning should remain, but the bogus meter mismatch warning should be gone if the meter is only `unknown`.

Implementation smoke test:

- `Nazareth1.mid` + `Paganini1.mid`: old `meter-mismatch` warning is gone; both report `meter-unknown` instead.
- `Take_the_A_train_sample_tercina.mid` + `so_danco_samba_sample.mid`: tuplet warning remains for `Take_the_A_train_sample_tercina.mid`; old `meter-mismatch` warning is gone when meter is only unknown.
- `meter-unknown` means “the meter could not be inferred,” not “the material is non-binary.”

## Separate Stage: File Length Policy

This is now a separate planning item before Phase 2 approval:

- `02-12-PLAN.md`

Questions to decide:

- What should happen when Source A and Source B have different total beat counts?
- Should the output morph length follow the longer file?
- Should shorter files be padded, looped, stretched, chunk-aligned, or left as-is?
- Should the UI require users to choose a policy?
- How should this affect future projection workflows?

Initial user preference to evaluate:

- final morph outputs may need to match the longer source
- this must be decided deliberately, not hidden inside the current chunking behavior

## 02-08 BPM Preservation Fix

Problem:

- Generated morph MIDI did not preserve the source tempo.
- As a result, morphs played too fast and could not be trusted for compositional evaluation.

Implementation status:

- MIDI feature preparation now records `source_bpm`.
- `adapter.morph` passes the source BPM into the real decode path.
- decoded symbolic notes now carry `bpm`.
- generated MIDI previews/exports now write the symbolic BPM into the MIDI tempo map.
- manual retest approved the BPM behavior.

Verification:

- `python -m pytest tests/test_preview.py tests/test_model_features.py -q` -> `13 passed`
- `python -m pytest tests/test_real_morph_pipeline.py -k produces_decoded_results -q` -> `1 passed`

Manual retest:

- Approved by the user on 2026-04-07.
- Generated morph MIDI no longer plays too fast relative to the sources.
- BPM no longer blocks `02-09`.

## Separate Stage: Piano Timbre

Piano timbre is now a dedicated planning item:

- `02-13-PLAN.md`

Reason:

- real piano rendering requires a SoundFont/sampler strategy
- the current Docker environment has no discovered `.sf2`/`.sf3`, `fluidsynth`, or `timidity`
- this should not block same-length creative MIDI exploration if tempo and warnings are acceptable

## Open Fronts

### Front 1: Warning Policy

Goal:

- warnings should be musically meaningful and not accuse valid binary-meter files of being incompatible.

Next work:

- rewrite meter warning semantics
- add tests for unknown meter vs explicit non-binary meter
- keep tuplets as a real content warning
- ensure warnings identify source file clearly

### Front 2: File Length Policy

Goal:

- decide how morphing behaves when the two source files have different total lengths.

Next work:

- use the dedicated `02-12` plan for file length / beat-count alignment policy
- define expected behavior before adding more code
- update tests and UI warnings after the policy is chosen

### Front 3: Audio Rendering

Goal:

- avoid misleading the user about piano timbre.

Next work:

- use `02-13` to decide whether to add a real SoundFont to the Docker/project workflow
- until then, explicitly label audio as synthetic preview
- keep MIDI as the primary artifact for compositional work

## Next Recommended Work

Do not continue broad edge-case testing yet.

Work in this order:

1. Warning semantics. Status: implemented enough to close `02-08`; deeper policy moved to `02-11`.
2. BPM preservation for generated morph MIDI. Status: implemented and manually approved.
3. Run `02-09`: creative same-length morphing lab.
4. Run `02-10`: open generated MIDIs outside TEMA-S and validate usability.
5. Run `02-11`: decide and implement metadata, MIDI reading, and warning policy.
6. Run `02-12`: decide and implement file length / total beat-count policy.
7. Run `02-13`: decide and implement piano timbre / SoundFont rendering policy.

## Manual Verdict Template

```md
## 02-08 Manual Verdict

Date:
Tester:

### Performance

- 1 morph time:
- 3 morph time:
- usable for iterative testing? yes/no

### Comparison Flow

- every morph visible? yes/no
- every morph has MIDI action? yes/no
- every morph has render action? yes/no

### Warnings

- meter warnings correct? yes/no
- tuple warnings correct? yes/no
- beat-count/length warnings correct? yes/no
- source-specific? yes/no

### File Length Policy

- same-length sources tested? yes/no
- different-length sources tested? yes/no
- chosen behavior clear? yes/no

### Audio

- render works? yes/no
- real piano? yes/no
- synthetic preview clearly labeled? yes/no

### Decision

- approve this debug pass? yes/no
- blockers:
```
