# Phase 1: Ingestion & Authorial Contract - Context

**Gathered:** 2026-04-01
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 1 establishes the first trustworthy TEMA-S lab surface: a clean new-repo foundation, an app-like laboratory interface, two-MIDI intake, short objective warnings, and a stable encode/decode contract around the current VAE model. This phase is not yet about delivering the full transformation workbench; it is about making ingestion, inspection, and authorial trust concrete enough that later morphing, sampling, and projection phases can build on a stable base.

</domain>

<decisions>
## Implementation Decisions

### Repository Foundation
- **D-01:** The new project repository should be centered on a top-level `temas/` package as the core of the system.
- **D-02:** Existing demo repositories such as `demovaebar-choro/` and `genArts2025/` are reference sources only; they should inform understanding and selective reimplementation, not be copied wholesale as the new base.
- **D-03:** The new repository should include a `notes/` area for project-facing notes and a `journal/` area for process documentation.

### Interface Shape
- **D-04:** The interface should feel like a laboratory panel rather than a generic dashboard or notebook wrapper.
- **D-05:** The preferred Phase 1 workflow order is: `Upload → Encode/Decode → Warnings → Inspect`.
- **D-06:** Warnings should live in a distinct area of the interface, almost like a separate inspection panel, rather than being visually mixed into every other action.
- **D-07:** Phase 1 should already let the user run encode/decode and inspect the result, even before the later compositional operations are fully built.

### Warning Behavior
- **D-08:** Warning messages should be short and objective in tone.
- **D-09:** Warnings should appear both immediately after upload and again after deeper analysis/preprocessing when more precise issues are known.
- **D-10:** Warning style and wording conventions should be documented in a dedicated file rather than left implicit.
- **D-11:** The system remains semi-controlled: warnings clarify limits, but do not block experimentation.

### Model Contract
- **D-12:** The application should interact with the current model through a stable adapter boundary rather than binding UI logic directly to raw model-loading internals.
- **D-13:** Credits to the original model authors should remain visible throughout the project and interface.
- **D-14:** The composer's authorship should also remain visible in the interface.
- **D-15:** A practical first interpretation of the model contract includes stable paths for loading weights, encode, and decode, while fuller operation methods can expand in later phases.
- **D-16:** Detailed representational limitations can live in documentation rather than overcrowding the interface itself.

### Language and Identity
- **D-17:** The application UI language should always be English.
- **D-18:** Process notes and reflective writing may be written in Portuguese.
- **D-19:** Credits/identity in the UI should be discrete, such as in a header or footer, not dominant branding.

### Artistic Ritual
- **D-20:** Phase 1 must include a markdown-based journal practice from the start.
- **D-21:** The process record should capture both observations about materials/transformations and reflections about the affordances of the system.
- **D-22:** A suitable Phase 1 creative exercise is to load two personal MIDIs, inspect warnings, run reconstruction/encode-decode, and record what the model preserves, distorts, or opens creatively.

### the agent's Discretion
- Exact visual styling of the lab panel
- Exact file/folder naming around support modules outside the locked `temas/`, `notes/`, and `journal/` decisions
- Exact structure of the warning documentation file
- Exact internal adapter API shape beyond the locked expectations around stable load/encode/decode boundaries

</decisions>

<specifics>
## Specific Ideas

- The interface should feel like a lab, somewhat closer to how Max can separate concerns into visible panels.
- Having encode/decode available early is important so the user can "keep their feet on the ground" and inspect the real behavior of the system before more elaborate transformations arrive.
- The project should foreground both the original model authors and the composer, but in a discreet way.
- The project is simultaneously a compositional tool and a laboratory for navigating the qualitative behavior of the VAE.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Core project definition
- `.planning/PROJECT.md` — full project framing, core value, constraints, and key decisions for TEMA-S
- `.planning/REQUIREMENTS.md` — checkable requirements for v1, v2, and out-of-scope boundaries
- `.planning/ROADMAP.md` — phase boundary and success criteria for Phase 1
- `.planning/STATE.md` — current project position and active phase focus

### Research guidance
- `.planning/research/SUMMARY.md` — recommended stack, major risks, and overall implementation direction
- `.planning/research/STACK.md` — rationale for `Python + Gradio + pretty_midi + music21`
- `.planning/research/ARCHITECTURE.md` — recommended modular layer structure for the app
- `.planning/research/PITFALLS.md` — specific risks to avoid in Phase 1

### Brownfield reference context
- `.planning/codebase/ARCHITECTURE.md` — current workspace structure and relationship between demo/reference repos
- `.planning/codebase/STRUCTURE.md` — physical layout of the current multi-repo workspace
- `.planning/codebase/CONCERNS.md` — structural risks of inheriting the existing workspace too directly

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Existing VAE-related code and demos live primarily in `demovaebar-choro/` and `genArts2025/`; these are useful as logic references, not as direct product structure.
- Current symbolic music utilities already use `pretty_midi` in files such as `demovaebar-choro/funcoesUteis/utilProcessing.py` and `genArts2025/midiOutputQuantization.py`.
- Existing model code appears in repeated `poly_dis/model.py` implementations, which is useful reference material for defining a cleaner adapter boundary.

### Established Patterns
- The current workspace is notebook-heavy and artifact-heavy; Phase 1 should deliberately avoid reproducing that sprawl in the new repo.
- Existing research code mixes exploratory workflow and reusable logic; the new repo should separate those concerns much more clearly.

### Integration Points
- Phase 1 planning should assume the new repo will extract ideas from demo encode/decode and model-loading paths, then reframe them into a modular Python package plus UI shell.
- The recommended stack from research points toward a Gradio-based first app shell with a Python musical core.

</code_context>

<deferred>
## Deferred Ideas

- Full morphing workflow details belong mainly to Phase 2.
- Full sampling workbench belongs mainly to Phase 3.
- Projection behavior belongs mainly to Phase 4.
- Direct external integration with Max or MuseScore remains outside v1; file compatibility is the current target.

</deferred>

---
*Phase: 01-ingestion-authorial-contract*
*Context gathered: 2026-04-01*
