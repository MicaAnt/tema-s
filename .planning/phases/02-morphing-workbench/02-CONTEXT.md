# Phase 2: Morphing Workbench - Context

**Gathered:** 2026-04-02
**Status:** Re-opened after blocked sign-off

<domain>
## Phase Boundary

Phase 2 delivers the first real morphing workflow in TEMA-S. Users should be able to run morphing on a pair of MIDI sources, request a chosen number of intermediates, inspect the resulting family of morphs, audition them, and compare them visually well enough for practical compositional use. This phase includes longer-material handling through a structured chunking/concatenation strategy, but does not yet expand into sampling, projection, or final export validation.

</domain>

<decisions>
## Implementation Decisions

### Morph Output Shape
- **D-01:** A morph run must return the full family of generated morph results for that run, not a single representative output.
- **D-02:** The user-defined morph count means the number of intermediaries between source A and source B.
- **D-03:** If the user asks for 5 morphs, the interface should show and allow audition of 5 intermediate results; if the user asks for 7, it should show and allow audition of 7.

### Longer-Material Handling
- **D-04:** The interface should accept longer material such as 4-bar input without making length itself feel like a user-facing problem.
- **D-05:** Phase 2 should implement a structured chunking-plus-concatenation workflow behind the scenes when material exceeds the model's native local scope.
- **D-06:** The documentation may state clearly that the model encodes local 2-bar segments and that longer results are produced through concatenation.
- **D-07:** Warnings and documentation should remain honest about approximation, but the user-facing interaction should stay permissive and smooth rather than burdening the user with preprocessing complexity.

### Audition and Visual Comparison
- **D-08:** The main comparison view should place piano roll and audio playback side by side.
- **D-09:** The piano roll can be static image-like visualization rather than a cursor-synced animated display.
- **D-10:** The purpose of the side-by-side view is to let the user see the symbolic shape while listening to the audio in parallel.

### Session and Run Management
- **D-11:** Morph runs should accumulate within the current interface session rather than replacing the previous run each time.
- **D-12:** Session persistence is desirable: if the user explicitly saves a session, it should be possible to reopen it later.
- **D-13:** If the user does not save, the session may disappear when the interface closes.

### Real Model Integration
- **D-14:** Phase 2 cannot be signed off while morphing still uses placeholder decoding; the real PolyDis model path must be integrated into TEMA-S.
- **D-15:** TEMA-S should extract only the proven transformation logic from the reference repositories and rewrite it into clean local modules rather than importing structural sprawl wholesale.
- **D-16:** The first real-model milestone may target the known demo material path before full arbitrary-MIDI generalization, as long as the code is organized for later extension.

### Compare Family Workflow
- **D-17:** The compare view should show the whole morph family for a run at once, not force one-result-at-a-time inspection through selectors.
- **D-18:** Each family member should expose at least a stable identifier, a static piano-roll view, and an audio preview in a sequence suitable for fast compositional comparison.
- **D-19:** Selector-driven inspection may remain as a secondary affordance, but the primary compare experience should be the full family plotted in order.

### the agent's Discretion
- Exact morph gallery layout and ordering of accumulated runs
- Exact phrasing and placement of chunking/approximation warnings
- Exact visual design of the static piano-roll comparison
- Exact save-session file format and persistence mechanism

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Core project definition
- `.planning/PROJECT.md` — overall product framing, constraints, and cross-phase artistic priorities
- `.planning/REQUIREMENTS.md` — active requirements including morphing, preview, visual comparison, and manual validation expectations
- `.planning/ROADMAP.md` — Phase 2 goal, dependencies, and success criteria
- `.planning/STATE.md` — current project position and active concerns after Phase 1

### Prior phase context
- `.planning/phases/01-ingestion-authorial-contract/01-CONTEXT.md` — locked Phase 1 decisions about lab-like UI, warning style, English UI language, adapter boundary, and non-blocking behavior
- `.planning/phases/999.1-flexible-meter-preparation-chunked-concatenation/NOTES.md` — backlog note defining the intended framing for chunking/concatenation and broader meter-family handling

### Research guidance
- `.planning/research/SUMMARY.md` — overall recommended architecture and risks
- `.planning/research/ARCHITECTURE.md` — modular Python core plus thin interface guidance
- `.planning/research/STACK.md` — stack rationale for Python, Gradio, and symbolic music tooling
- `.planning/research/PITFALLS.md` — major risks around overpromising model capability and preserving a usable authorial workflow

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `temas/ui/app.py` — existing Gradio-based lab shell already handles two-source input, a weights field, and the Phase 1 panel structure
- `temas/model/adapter.py` — stable adapter boundary already exists and is the right place to grow morph-related model operations without leaking them into the UI
- `temas/ui/inspect.py` and `temas/ui/view_models.py` — current inspection formatting and session-oriented structures can inform how morph result families are represented
- `temas/midi/intake.py` and `temas/midi/analysis.py` — existing intake/warning path should remain the entry point for Phase 2 material

### Established Patterns
- The UI is already framed as a laboratory workflow, not a generic dashboard, and Phase 2 should preserve that feel
- Warning behavior is short, objective, and non-blocking; Phase 2 should keep that tone when longer-material approximations appear
- The adapter is still placeholder infrastructure, so Phase 2 is the first phase that should connect the real model-backed transformation path
- The current Phase 2 UI shell is not approved yet because the real model path is still absent and the compare surface is still too narrow for family-level evaluation

### Integration Points
- Morphing should extend the current source-pair workflow rather than invent a separate input pipeline
- Chunking/concatenation logic should connect to the existing adapter/intake boundary so the interface can stay simple
- Audio playback and piano-roll comparison will need to slot into the current Gradio shell as the first richer comparison surface
- Reference repositories already contain preprocessing and latent utilities, but those should be distilled into new TEMA-S modules with smaller interfaces

</code_context>

<specifics>
## Specific Ideas

- The user wants morphing to feel like generating a whole family of intermediate musical objects, not one output at a time.
- The user wants a practical program of concatenation for longer inputs rather than treating model-local 2-bar scope as an interface limitation.
- The user specifically wants piano roll and audio player visible side by side.
- Session accumulation should help compositional comparison, and explicit session saving should allow later reopening.
- The user does not approve the current Phase 2 sign-off because meaningful evaluation still depends on real model-backed musical output.
- The user wants the compare surface to feel like a plotted family of morphs that can be scanned and auditioned quickly in one pass.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---
*Phase: 02-morphing-workbench*
*Context gathered: 2026-04-02*
