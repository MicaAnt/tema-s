# Research Summary

**Date:** 2026-04-01
**Project:** TEMA-S

## Key Findings

**Stack:**
A strong v1 stack is `Python + Gradio + pretty_midi + music21`, with plots via `matplotlib` or `plotly`.

**Why:**
- Gradio gives a fast path to an app-like interface with official support for files, audio, plots, and tabs.
- `pretty_midi` covers MIDI parsing, piano-roll extraction, and lightweight synthesis support.
- `music21` is the strongest symbolic/export companion for MusicXML and notation-facing interoperability.
- This combination supports the hybrid architecture the project needs.

**Table Stakes:**
- two-MIDI input flow
- sampling/morphing/projection
- warnings for model-limit mismatch
- audio preview
- piano-roll comparison
- MIDI + MusicXML export

**Differentiators:**
- process diary built into development
- manual artistic validation by design
- creative exercises as part of development
- explicit treatment of model limitations as part of the musical experience

**Watch Out For:**
- do not build the UI before stabilizing the encode/decode and warning contracts
- do not oversell arbitrary-MIDI support as exact
- do not let preview polish delay the core compositional path
- do not allow the new repo to inherit the structural sprawl of the current workspace

## Recommendation

Start with a clean repository and build a vertical slice around:
1. two MIDI inputs
2. warning-aware preprocessing
3. one stable transformation flow
4. preview + piano-roll comparison
5. MIDI/MusicXML export

Then expand to the full three-operation interface once the core slice is artistically usable.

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
- pretty_midi piano-roll docs: https://craffel.github.io/pretty-midi/instrument.html
- pretty_midi PyPI: https://pypi.org/project/pretty-midi/
- music21 PyPI: https://pypi.org/project/music21/
