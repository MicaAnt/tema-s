# Stack Research

**Date:** 2026-04-01
**Project:** TEMA-S

## Recommendation

**Recommended stack for v1:**
- Python core application
- `gradio` for the first app-like interface
- `pretty_midi` for MIDI parsing, piano-roll extraction, and audio synthesis helpers
- `music21` for symbolic conversion and MusicXML export/interoperability
- `matplotlib` or `plotly` for piano-roll and comparison visualizations

## Why this stack fits TEMA-S

- It keeps the compositional core fully in Python.
- It supports a pragmatic first interface with low UI overhead.
- It is compatible with local notebook/docker workflows.
- It keeps the path open for a later Colab/tutorial version.
- It separates musical logic from presentation, which matters if later versions of the model are introduced.

## Interface Layer Comparison

### Gradio

**Strengths:**
- Official components exist for file upload, audio playback, plots, and tabs.
- `gr.File` supports uploaded files as file paths or bytes.
- `gr.Audio` can return file paths, bytes, or `(sample_rate, numpy array)` tuples.
- `gr.Plot` accepts matplotlib/plotly figures.
- `gr.Tab` and `TabbedInterface` make multi-step and multi-operation layouts straightforward.
- Strong fit for a local tool that may later be adapted to Colab-style teaching flows.

**Tradeoff:**
- Slightly less "product-app" feeling than a more custom frontend, but much faster to make usable.

### Streamlit

**Strengths:**
- Strong data-app ergonomics and familiar Python workflow.
- Official support for file upload, audio playback, and tabs.
- `st.audio` now supports `start_time`, `end_time`, and `loop`, which is attractive for excerpt comparison.

**Tradeoff:**
- Better for dashboard-style apps than interaction-heavy transformation workflows.
- Weaker fit than Gradio for a future tutorial path centered on reusable inference widgets. This is an inference from the docs and ecosystem fit, not a direct doc claim.

## Musical Core Libraries

### pretty_midi

**Use for:**
- MIDI parsing and manipulation
- piano-roll extraction via `get_piano_roll`
- quick synthesis via `synthesize()` / `fluidsynth()` support
- timing/onset/downbeat analysis for warnings and preprocessing

**Why it matters:**
- It already matches parts of the current workspace.
- It gives a good bridge between symbolic processing and preview generation.

### music21

**Use for:**
- MusicXML export and score-oriented symbolic interchange
- structural symbolic handling when MIDI alone is not enough
- downstream compatibility with notation software workflows

**Why it matters:**
- It is current and production-stable on PyPI.
- It is designed for computer-aided musical analysis and symbolic manipulation.

## Recommended v1 stack decision

**Recommendation:**
- Use `Gradio + pretty_midi + music21` as the baseline stack.
- Keep the core transformation/encoding logic UI-agnostic.
- Treat audio preview as a simple piano/soundfont render at first, not a full DAW-like playback engine.

## What NOT to optimize for yet

- Multiple UI frontends in v1
- Multiple model backends in v1
- Deep score-editing UI inside the app
- Direct Max/MuseScore integration instead of file compatibility

## Sources

- Gradio File docs: https://www.gradio.app/docs/gradio/file
- Gradio Audio docs: https://www.gradio.app/main/docs/gradio/audio
- Gradio Plot docs: https://www.gradio.app/docs/gradio/plot
- Gradio Tab docs: https://www.gradio.app/4.44.1/docs/gradio/tab
- Gradio TabbedInterface docs: https://www.gradio.app/main/docs/gradio/tabbedinterface
- Streamlit release notes 2026: https://docs.streamlit.io/develop/quick-reference/release-notes/2026
- Streamlit file uploader docs: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- Streamlit audio docs: https://docs.streamlit.io/develop/api-reference/media/st.audio
- pretty_midi docs: https://craffel.github.io/pretty-midi/
- pretty_midi instrument docs: https://craffel.github.io/pretty-midi/instrument.html
- pretty_midi PyPI: https://pypi.org/project/pretty-midi/
- music21 PyPI: https://pypi.org/project/music21/
