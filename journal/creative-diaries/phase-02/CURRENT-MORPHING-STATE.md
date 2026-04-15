# Current Morphing State

Date: 2026-04-07
Stage: `02-09` entry context

## What Works Now

TEMA-S can run real model-backed morphing through the vendored PolyDis backend.

The current flow is:

1. load Source A and Source B as MIDI files
2. prepare model inputs from each MIDI
3. encode harmony and texture latents
4. interpolate latents for the requested number of intermediates
5. decode each intermediate into symbolic notes
6. export each morph as MIDI
7. show the morph family as cards in the UI

MIDI export is the primary artifact for this stage.

Audio rendering exists as a preview aid, but it is not yet a trusted piano rendering path. Piano timbre is tracked separately in `02-13`.

## Native Model Window

The current Phase 2 model-prep path uses:

- `segment_bars = 2`
- `beats_per_bar = 4`
- total encoded/decoded window = `8 beats`
- subdivision = `4` steps per beat
- total texture grid = `32` sixteenth-note steps

Musically, this means the safest material for `02-09` is:

- 2 bars of 4/4
- or 4 bars of 2/4
- same total duration: 8 beats

Longer material and different-length policies are deliberately postponed to `02-12`.

## Texture Representation

Texture is represented as an onset piano roll.

Current shape:

- `32 x 128`

Meaning:

- 32 time steps = 8 beats x 4 subdivisions
- 128 columns = MIDI pitches
- value `1` means a note onset occurs at that quantized time and pitch

Important implication:

- this representation marks note attacks/onsets
- it is not a dense sustain piano roll that fills every frame of a note's duration

This matches the current PolyDis-style texture input path closely enough for the creative lab, but it can exaggerate the importance of attacks and underrepresent sustained-note continuity.

## Harmony Representation

Harmony is represented as a 36-dimensional vector per beat.

Current shape:

- `8 x 36`

Per beat:

- dimensions `0-11`: root one-hot
- dimensions `12-23`: chroma multi-hot
- dimensions `24-35`: bass relative to root

## How Harmony Is Chosen

There are two paths.

### Metadata Path

If metadata includes `harmony` or `chord_progression`, the root is guided by those labels.

Examples:

```text
C, F, G, C, Am, Dm, G7, C
```

In this mode:

- root comes from user metadata
- chroma still comes from MIDI note content
- bass still comes from the lowest active MIDI note, relative to the root

This is the preferred path when you know the intended harmony.

### Heuristic Path

If no harmony metadata is provided, TEMA-S derives harmony from the MIDI itself.

In this mode:

- root = most frequent pitch class active in the beat
- chroma = pitch classes active in the beat
- bass = lowest active pitch class, relative to root

Implication:

- this can work for simple tonal material
- it is weak for ambiguous voicings, contrapuntal textures, non-chord tones, pickups, or sparse material
- this should be treated as a temporary approximation, not reliable harmonic analysis

## Tempo/BPM

BPM preservation is now approved.

The current path:

- reads or estimates source BPM during feature preparation
- carries BPM into decoded symbolic notes
- writes BPM into generated MIDI tempo maps

This matters because previous morph exports played too fast.

## Warnings And Assumptions

Current warning policy is good enough to enter `02-09`, but not fully settled.

Known status:

- `meter-unknown` no longer means "meter mismatch"
- explicit non-binary meter can still warn
- tuplets/triplets can warn when timing fits triplet grids better than the semiquaver grid

Deeper warning/metadata policy is now `02-11`.

## What Can Affect Musical Results

When listening to morphs, keep notes on:

- whether the 8-beat window is musically complete
- whether harmonic roots feel right or wrong
- whether heuristic harmony seems to distort the result
- whether attacks are preserved more strongly than sustained behavior
- whether register shifts feel musically useful or artifact-like
- whether texture density collapses or explodes
- whether the midpoint morph feels like a meaningful hybrid

## What Not To Over-Interpret Yet

Do not treat these as final model verdicts yet:

- different-length behavior
- piano timbre quality
- broad arbitrary-MIDI compatibility
- complex meter behavior
- final warning taxonomy

Those have dedicated follow-up stages.
