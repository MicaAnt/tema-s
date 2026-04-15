# Phase 01 Journal Entry

## Context

This note records the path from initial Phase 1 setup to the first successful TEMA-S UI launch in the browser.

The goal of this session was not yet to compose with the real VAE, but to personally verify the scaffold, understand the current limitations, and witness the first laboratory shell becoming tangible.

## Project Root

- Active project directory: `/workspace/tema-s`
- Two MIDI files prepared for the first inspection pass:
  - `temas/midiFiles/Nazareth1.mid`
  - `temas/midiFiles/Paganini1.mid`
- Declared metadata for both files during manual testing:
  - `meter = 2/2`
  - `quantization = 1/16`
  - `segment_bars = 2`

## What Was Learned Before Launch

- The current Phase 1 app is a laboratory shell, not yet the full compositional tool.
- The adapter in `temas/model/adapter.py` still performs placeholder `encode` and `decode`.
- The analysis layer in `temas/midi/analysis.py` already exposes meaningful warnings.
- With the current defaults, `2/2` is expected to trigger a meter warning because the model assumptions are currently documented as `2/4` and `4/4`.

## Step-by-Step Terminal Path

### 1. First install attempt failed

An initial install command was malformed in the terminal prompt and did not actually install the project dependencies.

This led to:

- `build_lab_app()` returning `FallbackLabApp`
- `.launch()` failing because the fallback object does not implement a Gradio server

Observed error:

```text
AttributeError: 'FallbackLabApp' object has no attribute 'launch'
```

### 2. Second install attempt exposed environment-specific `pip` issues

Running `pip install -e .` failed because `pip` in this environment was resolving through a broken command path.

Key conclusion:

- use `python -m pip ...` instead of plain `pip ...`

### 3. Network-restricted dependency install also failed

Even after switching to `python -m pip`, installation initially failed because the environment could not reach package indexes online.

Important error pattern:

```text
Failed to establish a new connection: [Errno -2] Name or service not known
```

and then:

```text
ERROR: Could not find a version that satisfies the requirement setuptools>=68
```

This clarified that the blocker was not Python itself, but dependency resolution under restricted network conditions.

### 4. Environment was eventually prepared successfully

After resolving the packaging/install path, the app could finally start and report:

```text
Running on local URL:  http://127.0.0.1:7860
```

This was the first real confirmation that the Phase 1 shell was alive as a browser-based lab surface.

## Browser Launch Explanation

Once the server reported:

```text
Running on local URL:  http://127.0.0.1:7860
```

the correct interpretation was:

- the Gradio app had launched successfully
- the browser should open `http://127.0.0.1:7860`
- in containerized environments, `http://localhost:7860` or a forwarded port may be needed instead

Suggested launch command:

```python
from temas.ui.app import build_lab_app
app = build_lab_app()
app.launch()
```

Alternative container-friendly launch:

```python
from temas.ui.app import build_lab_app
app = build_lab_app()
app.launch(server_name="0.0.0.0", server_port=7860)
```

## Current Meaning of the UI

At this stage, the UI already allows:

- entering the two MIDI paths
- running the Phase 1 flow
- seeing warnings
- inspecting placeholder encode/decode output

At this stage, the UI still does not yet provide:

- real VAE reconstruction
- morphing
- projection
- audio preview
- piano roll

So the achievement here is infrastructural and experiential: the lab shell exists and can now be personally interrogated.

## Materials For First Manual Run

Recommended Phase 1 test inputs:

- `temas/midiFiles/Nazareth1.mid`
- `temas/midiFiles/Paganini1.mid`

Recommended metadata:

```python
metadata_a={"meter": "2/2", "quantization": "1/16", "segment_bars": 2}
metadata_b={"meter": "2/2", "quantization": "1/16", "segment_bars": 2}
```

Expected current warning behavior:

- meter warning for both files
- no quantization warning
- no segment-length warning

## Composer Reflection

This was an important threshold moment.

Even without the real generative engine connected yet, seeing the app become visible in a browser transforms the project from an abstract plan into a place that can be inhabited.

The experience also made the technical friction visible in a productive way:

- environment setup matters
- install pathways matter
- the fallback app made sense once its role was understood

This is already part of the artistic research:

- not only what the model generates
- but how the laboratory is entered
- how warnings shape expectation
- how technical limits become part of the compositional situation

## Next Questions

- How should the first real model-backed reconstruction be exposed in this shell?
- What is the simplest next step that turns this from inspection into actual musical experimentation?
- How should manual listening notes from the first reconstruction session be structured?
