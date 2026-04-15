# Corpus Guide For 02-09

Date: 2026-04-07
Stage: `02-09` same-length creative morphing lab

## Goal

Collect simple MIDI sources that let us evaluate whether the current morphing pipeline is compositionally interesting.

This is not the stage for edge cases. The goal is to hear real morph behavior clearly.

## Native Window

The current model path encodes and decodes:

- 8 total beats
- 4 subdivisions per beat
- 32 sixteenth-note steps

Good source lengths:

- 2 bars of 4/4
- 4 bars of 2/4

This is what we mean by "same size as Nazareth/Paganini" for the first creative lab.

## Best Starting Material

Start with MIDI files that are:

- tonal
- binary or quaternary
- 8 beats total
- rhythmically clear
- not dominated by tuplets
- not too sparse
- not too dense
- monophonic or lightly polyphonic enough to inspect in piano roll

Good first target:

- 2 bars of 4/4
- or 4 bars of 2/4
- one clear harmonic region per beat or per half-bar

## Avoid For Now

Avoid, unless explicitly marking the run as exploratory:

- different-length pairs
- rubato material
- triplet-heavy material
- complex tempo maps
- heavily quantization-hostile performances
- atonal or highly chromatic material
- very dense piano textures
- files where the musically important phrase starts before beat 1

These may become useful later, but they will muddy the first creative evaluation.

## Harmony Metadata

If you know the harmony, write it down with the run.

Preferred format:

```text
C, F, G, C, Am, Dm, G7, C
```

The current model-prep path expects one label per beat for an 8-beat window.

If no harmony metadata is provided, TEMA-S uses heuristic root detection from MIDI note content. That is acceptable for quick tests but should be noted.

## Naming

Use simple names that help us remember the corpus role.

Examples:

```text
corpus_4-4_2bars_tonal_clear-cadence_01.mid
corpus_2-4_4bars_tonal_stepwise_01.mid
corpus_4-4_2bars_dense-chords_01.mid
```

## Minimal Entry For Each Candidate

For each candidate source, record:

```md
## Candidate

- path:
- length:
- meter:
- total beats:
- tonal center:
- harmony labels, if known:
- why this is useful:
- concerns:
```

## Pairing Strategy

Start with pairs that contrast one clear musical dimension:

- same harmony, different texture
- similar rhythm, different contour
- similar contour, different harmonic color
- sparse vs denser, but not extreme

Avoid pairs that differ in every dimension at once. That makes the morph harder to interpret.

## First Session Target

For the first `02-09` pass:

- choose 3 source pairs
- generate 1 morph for each pair
- then generate 3 morphs for the best pair
- download the most interesting MIDIs
- send those to `02-10` for external validation
