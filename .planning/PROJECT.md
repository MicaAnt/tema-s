# TEMA-S

## What This Is

TEMA-S is a new Python-based computer-assisted symbolic composition project built around a VAE model and informed by the existing demos in `demovaebar-choro/` and `genArts2025/`. Its first goal is to become a practical compositional tool for the author: a functional interface for loading MIDI material, navigating latent transformations such as sampling, morphing, and projection, auditioning results, and exporting them back into external music workflows. Its second goal is to evolve into a tutorial-friendly version that can later be integrated with Colab for teaching.

This project is not just software packaging. It is both a compositional laboratory for qualitatively exploring what the model can and cannot represent, and a reusable creative tool for generating families of textures and harmonic materials during real composition work.

## Core Value

TEMA-S must make latent-model exploration musically usable, creatively stimulating, and transparent about the model's limitations.

## Requirements

### Validated

- ✓ Existing demo implementations for `sampling`, `morphing`, and `projection` exist in the reference repositories and prove the compositional operations are technically possible — existing demos
- ✓ Existing encoding/decoding logic and model-loading conventions exist in the reference repositories, even though they are currently hard to reproduce and not yet flexible enough — existing demos

### Active

- [ ] Build TEMA-S in a new clean repository, using `demovaebar-choro/` and `genArts2025/` only as references to extract and reorganize code from.
- [ ] Define a modular Python architecture so encoding, decoding, model loading, transformation logic, preview, export, and future model swaps are clearly separated.
- [ ] Create a first interface with a real app-like feel, while staying pragmatic and easy to use for people with some familiarity with Python and computer music.
- [ ] Support a minimum workflow based on at least two MIDI files so morphing is available from the start.
- [ ] Support the three core compositional operations: sampling, morphing, and projection.
- [ ] Include substeps/parameters inside those operations where needed, such as the number of morph intermediates and local sampling around a latent point.
- [ ] Accept arbitrary input MIDI files, even when they exceed the model's training assumptions, while showing clear warnings about meter, quantization, and representational limits.
- [ ] Implement a semi-controlled interaction model: warn users when the material falls outside model assumptions, but do not block experimentation.
- [ ] Improve the current encoding/decoding path so longer files can be handled through a workable concatenation-based strategy, even if that strategy is explicitly a partial or "fake" extension of the model's native scope.
- [ ] Provide auditory preview of generated results through a simple synthesized piano playback.
- [ ] Provide visual comparison tools, especially piano-roll views and comparison between original and generated variants.
- [ ] If feasible in v1, include minimal control over listening to or focusing on a specific excerpt/segment.
- [ ] Export results to MIDI and MusicXML in a way that is compatible with downstream use in tools like MuseScore and Max, even though direct integration is out of scope for v1.
- [ ] Keep the tool useful both for evaluating the representational behavior of the VAE and for generating compositional material.
- [ ] Build the project so manual artistic validation is the norm: every meaningful phase must involve human listening, creative evaluation, and composer approval rather than only automated checks.
- [ ] Integrate creative exercises and reflection prompts into development so the project remains a site of artistic practice, not just engineering.
- [ ] Create `.md` process-writing artifacts that document both software development and artistic creation over time, including reflections seeded by important moments from this conversation.
- [ ] Prepare the architecture so a later tutorial/Colab-facing version can reuse the same compositional core.

### Out of Scope

- Multiple model backends in v1 — focus on one model first so the architecture can stabilize around a real working path.
- Direct integration with Max or MuseScore in v1 — compatible file export is necessary, direct integration is not.
- Detailed in-app note editing or score editing in v1 — the tool should support exploration and generation, not become a full notation editor.
- Perfect representation of arbitrary meter, harmony, or temporal structures — the system should expose limitations honestly instead of pretending full coverage.
- Locking the tutorial version format right now — whether it becomes a notebook-first Colab experience, a simplified interface, or both can be decided after the authorial workflow is stable.

## Context

The current workspace contains multiple nested repositories and exploratory code, especially `demovaebar-choro/`, `genArts2025/`, and `vae-tuning-texutres/`. These repos include notebook-driven experiments, VAE-related model code, MIDI processing utilities, and demos that already implement the core compositional ideas, but in ways that are hard to reproduce, weakly modular, and not ready to serve as a stable creative interface.

The existing model has important representational constraints. It was trained around short segments such as 2-bar material in 2/4 and 4/4, with semiquaver-based quantization. The project must not hide these constraints. Instead, TEMA-S should make them legible through warnings, while still allowing musicians to push the system beyond its ideal operating conditions because those "incorrect" reconstructions may themselves be artistically valuable.

The user is a composer, and that changes the project's success criteria. This is not only about correctness or engineering elegance; it is about whether the tool supports real compositional thinking, encourages qualitative listening, and helps generate reusable families of textures and harmonic behavior for future works. Manual validation, creative checkpoints, and written process reflection are therefore part of the product, not peripheral extras.

## Constraints

- **Project Structure**: TEMA-S must start in a new clean repository — the current demo repositories are references, not the shipping codebase.
- **Model Scope**: Initial support is limited to one existing VAE model and its pretrained weight-loading path — breadth comes later.
- **Representation**: The model was trained with strong temporal and metric assumptions — the UI and workflow must communicate this clearly.
- **Validation**: Phase validation must involve the user manually through listening, comparison, export checks, and creative use.
- **Usability**: The first interface does not need to be visually sophisticated, but it does need to feel like an app and be pleasant enough to invite repeated use.
- **Reusability**: Core logic must be modular enough to support future interface variations, including a later tutorial/Colab version.
- **Interoperability**: MIDI and MusicXML export must be good enough to continue work in external music tools.
- **Research Practice**: Development should generate process documents and artistic reflections in markdown alongside technical progress.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Start TEMA-S in a new clean repository | The current workspace is multi-repo, artifact-heavy, and unsuitable as a direct production base | — Pending |
| Use existing demo repos only as references | The demos prove feasibility but are not reproducible or modular enough to become the product unchanged | — Pending |
| Adopt a hybrid architecture | A modular Python core plus a thin interface best balances app feel, reuse, and future Colab/tutorial reuse | — Pending |
| Optimize v1 for authorial compositional use first | A real tool for the composer is the best foundation for any later teaching version | — Pending |
| Require at least two MIDIs in the minimum useful flow | Morphing is central to the creative value of the system | — Pending |
| Use semi-controlled warnings instead of hard restrictions | The model's limitations matter, but creative misuse is also musically valuable | — Pending |
| Treat manual artistic validation as part of the system | Listening, comparison, export testing, and creative judgment are central to project quality | — Pending |
| Integrate process writing and creative exercises into development | The project is both a software system and an artistic research practice | — Pending |
| Keep the app language in English while allowing process notes in Portuguese | The interface should stay stable and didactic, while artistic reflection remains natural to write | Phase 1 |
| Treat long MIDI support as a future chunking/concatenation strategy rather than a hard limitation of the interface | The model is locally constrained to short segments, but the interface should remain permissive and transparent | Phase 1 |
| Treat meter compatibility as a broader binary/quaternary family problem instead of a literal supported-meter string list | The first manual UI runs showed that musical usefulness depends more on transparent preparation logic than on narrow label matching | Phase 1 |
| Keep the current Phase 1 `Weights path` field optional while the adapter remains placeholder infrastructure | The shell is already useful for warning-aware inspection, but should not imply that a real VAE path is working before Phase 2 connects it | Phase 1 |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `$gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `$gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-02 after Phase 1 state refresh*
