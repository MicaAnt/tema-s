# Requirements: TEMA-S

**Defined:** 2026-04-01
**Core Value:** TEMA-S must make latent-model exploration musically usable, creatively stimulating, and transparent about the model's limitations.

## v1 Requirements

### Inputs

- [ ] **INPT-01**: User can load two MIDI files in the interface as source material for compositional operations.
- [ ] **INPT-02**: System analyzes uploaded MIDIs for meter, duration, and quantization characteristics before transformation.
- [ ] **INPT-03**: System shows warnings when a MIDI exceeds model assumptions, without blocking the user from proceeding.
- [ ] **INPT-04**: User can identify which loaded file is being used as source A and source B in operations that require pairing.

### Model Pipeline

- [ ] **PIPE-01**: System can load the current supported VAE model and its pretrained weights through a stable adapter interface.
- [ ] **PIPE-02**: System can encode uploaded MIDI material into the model representation used by the current VAE workflow.
- [ ] **PIPE-03**: System can decode model outputs back into symbolic musical material usable for preview and export.
- [x] **PIPE-04**: System can process material longer than the model's native segment assumptions through an explicit chunking/concatenation strategy.
- [ ] **PIPE-05**: System records when preprocessing or reconstruction is approximate because of model limitations.

### Transformations

- [ ] **TRAN-01**: User can run `sampling` from encoded source material.
- [x] **TRAN-02**: User can run `morphing` between two source MIDIs.
- [ ] **TRAN-03**: User can run `projection` by combining harmonic and textural representations from different sources.
- [x] **TRAN-04**: User can control the number of generated morph intermediates.
- [ ] **TRAN-05**: User can control essential local sampling parameters around a latent representation.
- [x] **TRAN-06**: User can generate multiple result variants without reloading the source MIDIs.

### Preview and Comparison

- [x] **PREV-01**: User can audition generated results through a simple synthesized audio preview.
- [x] **PREV-02**: User can visualize source and generated material in piano-roll form.
- [ ] **PREV-03**: User can compare original and generated variants within the interface.
- [x] **PREV-04**: User can inspect more than one generated variant during a session.
- [ ] **PREV-05**: User can focus listening on a minimal excerpt/segment if that can be implemented without destabilizing v1.

### Export

- [ ] **EXPT-01**: User can export generated results as MIDI files.
- [ ] **EXPT-02**: User can export generated results as MusicXML files.
- [ ] **EXPT-03**: Exported MIDI and MusicXML files are compatible with downstream use in notation and patching workflows such as MuseScore and Max.

### Interface and Usability

- [ ] **UX-01**: Interface presents the workflow as an app-like experience rather than only a collection of raw notebooks or scripts.
- [ ] **UX-02**: Interface keeps transformation controls understandable for users with some familiarity with Python and computer music.
- [ ] **UX-03**: Interface separates input setup, transformation, comparison, and export clearly enough that repeated use feels practical.

### Manual Validation and Process

- [ ] **VAL-01**: Each phase includes manual listening-based validation by the project author.
- [ ] **VAL-02**: Each phase includes explicit checks of generated artifacts in downstream environments when relevant.
- [ ] **VAL-03**: Each phase includes at least one creative exercise or compositional prompt tied to the current feature set.
- [ ] **VAL-04**: Project keeps markdown-based process notes that document both technical development and artistic reflection.

## v2 Requirements

### Tutorial Layer

- **TUTO-01**: Project provides a tutorial-friendly version that can be run in Colab.
- **TUTO-02**: Tutorial flow guides students through loading material, running transformations, and interpreting warnings.
- **TUTO-03**: Tutorial materials include pedagogical framing for what the model can and cannot represent.

### Extensibility

- **EXT-01**: System can support later model versions through the adapter architecture without rewriting the whole interface.
- **EXT-02**: System can expand comparison workflows to larger families of related materials.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Multiple model backends in v1 | Focus on one working model first so the pipeline becomes stable and interpretable |
| Direct Max integration | File compatibility matters in v1; direct integration can come later |
| Direct MuseScore integration | MusicXML export is sufficient for v1 |
| Detailed note or score editing inside the interface | TEMA-S v1 is a transformation and exploration tool, not a full editor |
| Perfect support for arbitrary MIDI without caveats | The current model has representational limits that must remain visible |
| Locking the final tutorial interface format now | The teaching format should follow from a stable authorial workflow |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| INPT-01 | Phase 1 | Pending |
| INPT-02 | Phase 1 | Pending |
| INPT-03 | Phase 1 | Pending |
| INPT-04 | Phase 1 | Pending |
| PIPE-01 | Phase 1 | Pending |
| PIPE-02 | Phase 1 | Pending |
| PIPE-03 | Phase 1 | Pending |
| PIPE-04 | Phase 2 | Complete |
| PIPE-05 | Phase 1 | Pending |
| TRAN-01 | Phase 3 | Pending |
| TRAN-02 | Phase 2 | Complete |
| TRAN-03 | Phase 4 | Pending |
| TRAN-04 | Phase 2 | Complete |
| TRAN-05 | Phase 3 | Pending |
| TRAN-06 | Phase 2 | Complete |
| PREV-01 | Phase 2 | Complete |
| PREV-02 | Phase 2 | Complete |
| PREV-03 | Phase 2 | Pending |
| PREV-04 | Phase 2 | Complete |
| PREV-05 | Phase 4 | Pending |
| EXPT-01 | Phase 5 | Pending |
| EXPT-02 | Phase 5 | Pending |
| EXPT-03 | Phase 5 | Pending |
| UX-01 | Phase 1 | Pending |
| UX-02 | Phase 1 | Pending |
| UX-03 | Phase 1 | Pending |
| VAL-01 | Phase 1 | Pending |
| VAL-02 | Phase 5 | Pending |
| VAL-03 | Phase 1 | Pending |
| VAL-04 | Phase 1 | Pending |

**Coverage:**
- v1 requirements: 30 total
- Mapped to phases: 30
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-01*
*Last updated: 2026-04-01 after initial definition*
