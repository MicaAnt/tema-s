# Roadmap: TEMA-S

## Overview

TEMA-S v1 delivers a usable authorial composition tool before it chases breadth: first establish a warning-aware ingestion and model contract in a clean modular Python core with an app-like shell, then make morphing artistically usable, then expand into sampling and projection, and finally close the loop with export and downstream validation. Manual listening, creative exercises, and written reflection are part of the product in every phase, not post-hoc documentation.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Ingestion & Authorial Contract** - Establish the warning-aware two-MIDI intake, stable model adapter, app shell, and artistic process baseline.
- [ ] **Phase 2: Morphing Workbench** - Deliver the first complete authorial workflow around morphing with preview and comparison, including real model-backed transformation and full-family comparison.
- [ ] **Phase 3: Sampling Expansion** - Add controlled sampling so one source can generate reusable variant families.
- [ ] **Phase 4: Projection & Focused Audition** - Add projection and excerpt-focused listening for more deliberate hybrid exploration.
- [ ] **Phase 5: Export & Downstream Validation** - Make generated material portable to external composition workflows and verify compatibility.

## Phase Details

### Phase 1: Ingestion & Authorial Contract
**Goal**: Users can load two MIDI files into an app-like TEMA-S interface, understand how the system interprets them, and trust the core encode/decode path and warning behavior enough to begin real artistic exploration.
**Depends on**: Nothing (first phase)
**Requirements**: INPT-01, INPT-02, INPT-03, INPT-04, PIPE-01, PIPE-02, PIPE-03, PIPE-05, UX-01, UX-02, UX-03, VAL-01, VAL-03, VAL-04
**Success Criteria** (what must be TRUE):
  1. User can load two MIDI files, identify them as source A and source B, and see pre-transform analysis of meter, duration, and quantization inside the interface.
  2. User can proceed with off-assumption material after seeing clear warnings and approximation notes rather than being blocked by rigid validation.
  3. The app presents input setup, model readiness, and next actions in a way that feels like a repeatable authorial tool rather than a loose notebook workflow.
  4. The supported VAE adapter can encode and decode loaded material through one stable path that later phases can reuse without reinterpreting the contract.
  5. The project already contains markdown process notes and phase rituals for listening-based review and a creative exercise tied to the loaded material.
**Plans**:
- [x] 01-01: Project scaffold, warning style, and journal ritual
- [x] 01-02: Two-MIDI intake and stable adapter boundary
- [x] 01-03: Gradio laboratory shell for upload, warnings, and inspect
**UI hint**: yes

### Phase 2: Morphing Workbench
**Goal**: Users can run morphing on real source pairs, inspect longer-material handling, and compare multiple audible results well enough for practical compositional use, with real model-backed transformation rather than placeholder decoding.
**Depends on**: Phase 1
**Requirements**: PIPE-04, TRAN-02, TRAN-04, TRAN-06, PREV-01, PREV-02, PREV-03, PREV-04
**Success Criteria** (what must be TRUE):
  1. User can morph between source A and source B and choose how many intermediates are generated in one run.
  2. User can work with material longer than the native model scope through an explicit chunking or concatenation strategy whose limits remain visible.
  3. User can audition generated morphs through synthesized playback and inspect them alongside the source material in piano-roll form.
  4. User can compare multiple generated variants within the same session without reloading the original MIDIs.
**Plans**: 13 plans
Plans:
- [x] 02-01-PLAN.md — Adapter-owned morph family contracts and chunked long-form pipeline
- [x] 02-02-PLAN.md — Preview/session models plus explicit save-load persistence
- [x] 02-03-PLAN.md — Initial Gradio morphing workbench and side-by-side comparison surface
- [x] 02-04-PLAN.md — Real PolyDis backend integration and weights loading
- [x] 02-05-PLAN.md — MIDI-to-model feature preparation pipeline
- [x] 02-06-PLAN.md — Real latent encode, morph, and decode pipeline
- [x] 02-07-PLAN.md — Full-family compare gallery and renewed manual sign-off
- [x] 02-08-PLAN.md — Integrated debug, bugfix hardening, and checkpointed manual break-testing
- [ ] 02-09-PLAN.md — Creative same-length morphing lab and musical journal
- [ ] 02-10-PLAN.md — External MIDI export validation
- [ ] 02-11-PLAN.md — Metadata, MIDI reading, and warning policy
- [ ] 02-12-PLAN.md — File length and total beat-count policy
- [ ] 02-13-PLAN.md — Piano timbre and SoundFont rendering policy
**UI hint**: yes

### Phase 3: Sampling Expansion
**Goal**: Users can explore the local neighborhood around a source in latent space and harvest multiple musically distinct sampling variants from one setup.
**Depends on**: Phase 2
**Requirements**: TRAN-01, TRAN-05
**Success Criteria** (what must be TRUE):
  1. User can run sampling from encoded source material without reconfiguring the core pipeline outside the interface.
  2. User can adjust the essential local sampling controls around a latent point and hear or observe the resulting musical differences.
  3. Sampling produces a usable family of related variants that supports exploratory composition rather than a one-off demo output.
**Plans**: TBD
**UI hint**: yes

### Phase 4: Projection & Focused Audition
**Goal**: Users can deliberately combine different musical roles across sources through projection and, when needed, focus evaluation on a small excerpt.
**Depends on**: Phase 3
**Requirements**: TRAN-03, PREV-05
**Success Criteria** (what must be TRUE):
  1. User can run projection that combines harmonic and textural representations from different source materials.
  2. User can focus listening or inspection on a minimal excerpt when evaluating a generated result, without destabilizing the broader workflow.
  3. Projection behaves as a distinct compositional operation rather than a relabeled morph or sampling shortcut.
**Plans**: TBD
**UI hint**: yes

### Phase 5: Export & Downstream Validation
**Goal**: Users can move generated material out of TEMA-S into external composition tools and confirm that the output survives real downstream use.
**Depends on**: Phase 4
**Requirements**: EXPT-01, EXPT-02, EXPT-03, VAL-02
**Success Criteria** (what must be TRUE):
  1. User can export generated results from the interface as MIDI files.
  2. User can export generated results from the interface as MusicXML files.
  3. Exported artifacts open and remain usable in downstream notation or patching workflows such as MuseScore and Max-level toolchains.
  4. Phase completion requires explicit manual checks of exported artifacts in relevant downstream environments, not just in-app confirmation.
**Plans**: TBD
**UI hint**: yes

## Backlog

### Phase 999.1: Flexible Meter Preparation & Chunked Concatenation (BACKLOG)
**Goal:** Capture the future design for handling arbitrary-length MIDI material and broader binary/quaternary meter families without pretending the current model is rhythmically universal.
**Requirements:** TBD
**Plans:** 1/3 plans executed

Plans:
- [ ] TBD (promote with $gsd-review-backlog when ready)

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Ingestion & Authorial Contract | 3/3 | Complete | Yes |
| 2. Morphing Workbench | 8/13 | In Progress |  |
| 3. Sampling Expansion | 0/TBD | Not started | - |
| 4. Projection & Focused Audition | 0/TBD | Not started | - |
| 5. Export & Downstream Validation | 0/TBD | Not started | - |
