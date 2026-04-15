# Backlog Note: Flexible Meter Preparation & Chunked Concatenation

## Why this was captured

This note records two important clarifications from hands-on discussion during early Phase 1 experimentation so they do not disappear into ad hoc comments.

These are not yet implemented truths in the codebase.
They are future design commitments that should shape planning for a later phase.

## 1. Arbitrary MIDI length through chunking and concatenation

The current constant in `temas/midi/analysis.py`:

```python
DEFAULT_SEGMENT_BARS = 2
```

should **not** be interpreted as "the interface only accepts 2-bar MIDIs."

Instead, the future direction is:

- accept MIDI files of any musical length in the interface
- segment long material into model-native windows
- encode each window separately
- decode each window separately
- concatenate the decoded symbolic segments back into one reconstructed result

### Intended logic

Example:

- a 4-bar MIDI enters the system
- the preprocessing module segments it into two 2-bar chunks
- each chunk is encoded with the current VAE assumptions
- each chunk is decoded after transformation/reconstruction
- the decoded chunks are concatenated into one output stream

### Important framing

This is not meant as a dishonest claim that the model truly understands arbitrary temporal span.

It is an explicit and transparent compositional strategy:

- the model remains locally constrained
- the interface remains globally permissive
- the system should document when reconstruction is approximate because of segmentation

### Planning implication

This likely belongs in a future phase that expands the model pipeline and longer-form material handling, most likely adjacent to or inside the morphing workbench phase.

## 2. Meter family should be broader than the current literal set

The current constant in `temas/midi/analysis.py`:

```python
DEFAULT_TRAINED_METERS = {"2/4", "4/4"}
```

is too literal for the intended musical reality.

The actual conceptual rule is closer to:

- the model can work with binary or quaternary organization
- for the model, `2/2`, `2/4`, and `2/8` belong to the same broader functional family
- similarly, quaternary meters should be treated as related where musically appropriate

### What remains difficult

The hard problem is not just accepting the meter label.
The hard problem is how incoming MIDI material should be prepared so the symbolic representation matches what the model can actually consume.

So the future work is **not** simply:

- add more strings to a Python set

It is:

- define a preprocessing strategy for metric normalization or reinterpretation
- document what gets preserved and what gets coerced
- warn clearly when the preparation is approximate

### Planning implication

Future planning should replace the current literal-meter warning logic with a more musical classification layer, likely something like:

- binary family
- quaternary family
- unsupported or ambiguous family

while still keeping the warnings short and objective in the UI.

## Design principle carried forward

The interface should remain permissive and exploratory:

- users can bring in musically varied MIDI files
- TEMA-S should not block experimentation by default
- the system should be honest about approximation, coercion, and segmentation

## Suggested future planning questions

- Where should segmentation and concatenation live: intake, preprocessing, or adapter layer?
- Should chunk boundaries be user-visible in the interface?
- How should a binary/quaternary meter family be inferred from raw MIDI plus metadata?
- What warnings should be shown when metric reinterpretation happens?
- How should manual listening validation judge success when reconstruction is intentionally approximate?
