# Phase 2: Morphing Workbench - Research

**Researched:** 2026-04-02
**Domain:** Morphing workflow implementation for a Gradio-based symbolic music workbench
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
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

### Claude's Discretion
- Exact morph gallery layout and ordering of accumulated runs
- Exact phrasing and placement of chunking/approximation warnings
- Exact visual design of the static piano-roll comparison
- Exact save-session file format and persistence mechanism

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PIPE-04 | System can process material longer than the model's native segment assumptions through an explicit chunking/concatenation strategy. | Chunk-by-segment adapter orchestration, run-level approximation notes, and per-segment concatenation pattern. |
| TRAN-02 | User can run `morphing` between two source MIDIs. | Adapter-owned morph API and source-pair reuse from Phase 1 intake. |
| TRAN-04 | User can control the number of generated morph intermediates. | Morph-family session model with one run containing N ordered intermediates. |
| TRAN-06 | User can generate multiple result variants without reloading the source MIDIs. | Session accumulation via Gradio state and retained analyzed source pair. |
| PREV-01 | User can audition generated results through a simple synthesized audio preview. | `pretty_midi` synthesis fallback and `gr.Audio` output pattern. |
| PREV-02 | User can visualize source and generated material in piano-roll form. | `pretty_midi` piano-roll extraction plus `matplotlib` static figure generation. |
| PREV-03 | User can compare original and generated variants within the interface. | Side-by-side plot/audio comparison surface and run headers carrying warnings/notes. |
| PREV-04 | User can inspect more than one generated variant during a session. | Session-level run list that appends new morph families instead of replacing old ones. |
</phase_requirements>

## Summary

Phase 2 should be planned as the first real vertical slice through the current architecture, not as a UI-only enhancement. The existing repository already has the right seams: warning-aware intake in [`temas/midi/intake.py`](/workspace/tema-s/temas/midi/intake.py), typed warning/approximation records in [`temas/midi/types.py`](/workspace/tema-s/temas/midi/types.py), a stable adapter boundary in [`temas/model/adapter.py`](/workspace/tema-s/temas/model/adapter.py), and a Gradio shell in [`temas/ui/app.py`](/workspace/tema-s/temas/ui/app.py). The missing piece is a real morphing pipeline that stays behind the adapter and returns a full run family with preview artifacts.

The core planning constraint is that long-material handling, preview generation, and session accumulation are part of the same Phase 2 workflow. If the plan treats them as separate nice-to-haves, it will miss the actual requirement coupling: chunking affects warnings and run metadata, preview depends on stable decoded outputs, and session accumulation depends on preserving run-family structure rather than individual files.

The safest implementation path is: keep Phase 1 intake untouched, add adapter-owned morph orchestration, introduce explicit run/result view models, generate static piano-roll and simple audio preview artifacts from decoded MIDI, and store runs in session state with optional explicit save/load. Treat notebook code in `/workspace/genArts2025` as algorithm reference only; it does not provide a reusable app architecture.

**Primary recommendation:** Plan Phase 2 around one adapter method that returns `MorphRun` objects containing ordered intermediates, run-level approximation notes, and ready-to-display preview artifacts.

## Project Constraints (from CLAUDE.md)

- Start from the clean `tema-s` repository; reference repos are sources of ideas, not direct shipping structure.
- Stay on one supported VAE model and one weight-loading path for v1.
- Keep the model's temporal and metric limits visible in UI copy and warning records.
- Manual listening and composer validation are required parts of phase completion.
- The interface should feel app-like and pleasant enough for repeated use, but visual sophistication is not the goal.
- Core logic must remain modular so future interface variants, including tutorial/Colab reuse, do not require rewrites.
- Interoperability with downstream MIDI/MusicXML workflows remains a project constraint, even if export lands later.
- Development should keep markdown process notes and artistic reflections alongside code.
- Operationally, repo edits are expected to happen through GSD workflows, not ad hoc direct editing.

## Local Context Notes

- `AGENTS.md` was not present in `/workspace/tema-s`.
- No project-local skills were found under `.claude/skills/` or `.agents/skills/`.
- `.planning/STATE.md` confirms current focus is Phase 2 and repeats the concern that warning language must stay honest while the adapter moves from placeholder to real model-backed behavior.
- The Phase 2 UI contract in [02-UI-SPEC.md](/workspace/tema-s/.planning/phases/02-morphing-workbench/02-UI-SPEC.md) already locks the lab framing, two-column compare surface, run accumulation, and explicit save-session behavior.

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.11.11 in current env | Core application/runtime | Matches repo requirement `>=3.11` and existing package layout. |
| Gradio | repo floor `>=4.44`; docs verified on 4.44.1 | App shell, event wiring, session state, audio/plot outputs | Already used in Phase 1 shell and officially supports `Audio`, `State`, tabs, and plot outputs. |
| pretty_midi | 0.2.10 installed; docs verified for 0.2.10/0.2.11 | MIDI parsing, piano-roll extraction, simple synthesis | Already in repo dependencies and provides both `get_piano_roll` and preview synthesis primitives. |
| matplotlib | 3.10.0 installed | Static piano-roll rendering | Already in repo dependencies and fits the static, inspection-oriented plot requirement. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| music21 | 9.7.0 installed | Symbolic interchange and future export reuse | Keep in the stack, but Phase 2 should not block on MusicXML-specific work. |
| pytest | repo floor `>=8.0`; not installed in current env | Automated validation | Use for new adapter/session/preview tests once dev dependencies are installed. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `gradio` | Streamlit | Streamlit is viable for dashboards, but the repo already uses Gradio and the current phase needs component-style event/state handling rather than a rerun-driven app. |
| `pretty_midi.synthesize()` | FluidSynth-based render | FluidSynth can sound better, but it is a missing system dependency here; Phase 2 should default to pure-Python preview. |
| One-result morph actions | Per-result generation buttons | That would violate the locked decision that one run returns a full family. |

**Installation:**
```bash
python3 -m pip install -e .[dev]
```

**Version verification:**
- Repo-declared floors come from [`pyproject.toml`](/workspace/tema-s/pyproject.toml).
- Current environment verification:
```bash
python3 --version
python3 - <<'PY'
import importlib
for name in ["pretty_midi", "music21", "matplotlib"]:
    m = importlib.import_module(name)
    print(name, getattr(m, "__version__", "unknown"))
PY
```
- Current findings: Python `3.11.11`, `pretty_midi 0.2.10`, `music21 9.7.0`, `matplotlib 3.10.0`.
- `gradio` and `pytest` are declared by the project but missing from the current environment.

## Architecture Patterns

### Recommended Project Structure
```text
temas/
├── midi/              # Intake, metadata analysis, segmentation helpers
├── model/             # Adapter, model loading, morph orchestration
├── preview/           # Audio rendering and piano-roll plot builders
├── session/           # Morph run/result persistence models
└── ui/                # Gradio wiring only
```

### Pattern 1: Adapter-Owned Morph Pipeline
**What:** Keep all encode/morph/decode/chunk orchestration inside the model layer, with the UI passing only a source pair, morph count, and optional save/load actions.
**When to use:** Always for actual morph execution.
**Example:**
```python
@dataclass(slots=True)
class MorphRun:
    run_id: str
    source_pair: SourcePair
    morph_count: int
    results: list["MorphResult"]
    warnings: list[WarningRecord]
    approximations: list[ApproximationNote]

class TemaSModelAdapter:
    def morph(self, pair: SourcePair, morph_count: int) -> MorphRun:
        encoded_a = self.encode(pair.source_a)
        encoded_b = self.encode(pair.source_b)
        return self._morph_encoded_pair(encoded_a, encoded_b, morph_count)
```
**Why:** This preserves the Phase 1 separation already asserted by tests in [test_app_shell.py](/workspace/tema-s/tests/test_app_shell.py).

### Pattern 2: Chunk Pair -> Morph -> Concatenate
**What:** If either source exceeds native local scope, segment both sources into aligned chunks, morph chunk pairs for every interpolation step, then concatenate decoded chunks back into one result per intermediate.
**When to use:** Any input where `segment_bars > 2` or equivalent future analysis says local scope is exceeded.
**Example:**
```python
for chunk_a, chunk_b in zip(chunks_a, chunks_b, strict=True):
    chunk_family = adapter.morph_chunk(chunk_a, chunk_b, morph_count)
    for idx, decoded_chunk in enumerate(chunk_family):
        families[idx].append(decoded_chunk)

decoded_intermediates = [concatenate_chunks(parts) for parts in families]
```
**Why:** This directly satisfies `PIPE-04` while keeping the UI permissive and moving approximation detail into run metadata.

### Pattern 3: Preview Artifact Builder, Not UI Inline Logic
**What:** Convert each decoded result into preview artifacts in a dedicated layer: MIDI object or file, static piano-roll figure, and audio output tuple/path.
**When to use:** Immediately after decode and before UI rendering.
**Example:**
```python
def build_preview_artifacts(pm_obj: pretty_midi.PrettyMIDI) -> PreviewArtifacts:
    piano_roll = pm_obj.instruments[0].get_piano_roll(fs=32)
    figure = render_piano_roll(piano_roll)
    audio = (44100, pm_obj.synthesize(fs=44100))
    return PreviewArtifacts(figure=figure, audio=audio)
```
**Source:** official pretty_midi docs for `get_piano_roll` and `synthesize`, and Gradio `Audio` docs for tuple outputs.

### Pattern 4: Session Holds Runs, Not Loose Files
**What:** Session state should be a list of `MorphRun` records appended over time. Each run owns its intermediates, source labels, warnings, and save metadata.
**When to use:** For both in-memory session accumulation and save/load.
**Example:**
```python
@dataclass(slots=True)
class MorphWorkbenchSession:
    source_pair: SourcePair | None = None
    runs: list[MorphRun] = field(default_factory=list)
```
**Why:** This is the simplest way to satisfy `TRAN-06` and `PREV-04` without rebuilding state from scattered component values.

### Anti-Patterns to Avoid
- **UI-owned morph logic:** If `temas/ui/app.py` starts calling chunkers, interpolation math, or file writers directly, Phase 1's boundary is broken.
- **Single representative output:** Returning only the midpoint morph makes the interface contradict `D-01` through `D-03`.
- **Late preview generation in callbacks:** Rendering plots/audio ad hoc in several click handlers will duplicate logic and break save/load symmetry.
- **Fluidsynth-only preview:** It will fail in this environment because `fluidsynth` is not installed.
- **Implicit session persistence:** Browser session state is not the same as explicit saved sessions; treat save/load as file operations, not just `gr.State`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| MIDI parsing/timing | A custom MIDI reader | `pretty_midi.PrettyMIDI` | Tempo, note timing, piano-roll, and synthesis support already exist. |
| Piano-roll matrices | Manual note-to-grid code for every preview | `get_piano_roll()` plus `matplotlib` | Lower bug risk and consistent time axis handling. |
| Audio player transport | A custom playback widget | `gr.Audio` | Official output support already handles tuples, files, and playback UI. |
| Session memory | Ad hoc global variables in callbacks | `gr.State` plus dataclass session objects | Matches Gradio's state model and current session requirement. |
| Run persistence | Pickled internal Python objects | Explicit JSON manifest plus saved artifact files | Safer, inspectable, and easier to reopen across sessions. |

**Key insight:** Phase 2 is complex because it combines model orchestration, preview generation, and session comparison. Using library primitives for transport, plotting, MIDI parsing, and UI state reduces the work to the actual domain problem: morph-family generation.

## Common Pitfalls

### Pitfall 1: Treating long-form handling as a post-process
**What goes wrong:** The code morphs first and only later tries to stitch or pad outputs, which breaks comparison integrity.
**Why it happens:** Chunking is seen as an export concern instead of part of the morph contract.
**How to avoid:** Make chunking an adapter concern before interpolation results are exposed.
**Warning signs:** Run headers cannot explain why lengths differ; preview code has to special-case long results.

### Pitfall 2: Losing approximation notes at the run level
**What goes wrong:** Warnings are attached only to sources, so the user cannot tell which morph families were concatenated or otherwise approximate.
**Why it happens:** Phase 1 warning structures are reused without adding run/result metadata.
**How to avoid:** Carry source warnings forward and add run-specific approximation notes during chunked morph execution.
**Warning signs:** The UI can show warnings before execution but not after a run is generated.

### Pitfall 3: Replacing session history on every run
**What goes wrong:** Generating a new morph family wipes older comparisons, forcing source reloads and breaking `TRAN-06`.
**Why it happens:** Callbacks return only current outputs instead of updating a session object.
**How to avoid:** Make every morph action append a `MorphRun` to session state and re-render from the session model.
**Warning signs:** The UI state is only current component values, with no run identifiers.

### Pitfall 4: Over-investing in audio quality too early
**What goes wrong:** Work stalls on synthesis fidelity or SoundFont setup before the morph pipeline is stable.
**Why it happens:** Listening matters, so preview polish looks urgent.
**How to avoid:** Keep Phase 2 preview simple and deterministic with `pretty_midi.synthesize()` as the default.
**Warning signs:** System dependency setup becomes a prerequisite for basic tests or manual validation.

### Pitfall 5: Treating notebook code as app-ready
**What goes wrong:** The plan assumes the reference repos provide reusable function boundaries, but the executable logic is still notebook-centric.
**Why it happens:** The demos prove feasibility, so it is tempting to overestimate their packaging quality.
**How to avoid:** Extract algorithmic steps only; design new module boundaries in `tema-s`.
**Warning signs:** Planned tasks reference notebook cells instead of functions/modules.

## Code Examples

Verified patterns from official sources and current repo conventions:

### Build Audio Output For Gradio
```python
import pretty_midi

def preview_audio(pm_obj: pretty_midi.PrettyMIDI) -> tuple[int, "np.ndarray"]:
    audio = pm_obj.synthesize(fs=44100)
    return 44100, audio
```
Source: Gradio Audio docs (`Audio` output accepts `(sample_rate, numpy_array)`), pretty_midi docs (`PrettyMIDI.synthesize`).

### Build A Static Piano Roll
```python
import matplotlib.pyplot as plt

def render_piano_roll(pm_obj):
    piano_roll = pm_obj.instruments[0].get_piano_roll(fs=32)
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.imshow(piano_roll, aspect="auto", origin="lower", interpolation="nearest")
    ax.set_xlabel("Frames")
    ax.set_ylabel("MIDI pitch")
    return fig
```
Source: pretty_midi docs for `get_piano_roll`; Gradio plot support for matplotlib figures.

### Session Accumulation With Explicit Save Boundary
```python
def add_run(session: MorphWorkbenchSession, run: MorphRun) -> MorphWorkbenchSession:
    session.runs.append(run)
    return session
```
Source: current repo dataclass pattern in [`view_models.py`](/workspace/tema-s/temas/ui/view_models.py) and Gradio `State` docs.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Notebook-only morph experiments in `genArts2025/latentComposition.ipynb` | Adapter-backed workflow in a clean Python package | Current repo planning, 2026 | Reproducible plan with testable module boundaries |
| Treating long material as a warning only | Chunking/concatenation as an explicit pipeline behavior | Locked for Phase 2 on 2026-04-02 | Long inputs stay usable without pretending native support |
| One-off generated outputs in research folders | Session-accumulated morph families in the app | Phase 2 decisions, 2026-04-02 | Better compositional comparison across runs |
| System-audio dependency assumptions | Pure-Python preview default with optional higher-fidelity future path | Recommended for current env, 2026-04-02 | Fewer setup blockers and simpler validation |

**Deprecated/outdated:**
- Using the Phase 1 adapter as a placeholder-only contract is no longer sufficient for this phase.
- Relying on browser-tab state as "saved session" is not acceptable for `D-12`.

## Open Questions

1. **Where is the reusable morphing algorithm boundary in the reference work?**
   - What we know: `genArts2025/README.md` says morphing lives in `latentComposition.ipynb`, not in packaged Python modules.
   - What's unclear: Which exact notebook cells or helper functions should be extracted first.
   - Recommendation: Make the first plan item a code-reading spike that identifies the minimal model calls needed for `adapter.morph()`.

2. **How much of `segment_bars` can be inferred automatically in Phase 2?**
   - What we know: Phase 1 currently depends on metadata plus file existence checks; it does not compute true bar counts from MIDI.
   - What's unclear: Whether actual bar counting is necessary now or whether the current metadata path is enough for Phase 2.
   - Recommendation: Plan for metadata-driven chunking first; treat automatic bar inference as a follow-up only if needed by real test material.

3. **What should the save-session artifact layout be?**
   - What we know: The user wants explicit save/reopen, and a JSON-like manifest aligns with the current clean-repo constraint.
   - What's unclear: Whether saved sessions should embed regenerated preview artifacts or regenerate them on load.
   - Recommendation: Save manifest + generated MIDI/PNG/audio artifacts in a session directory first; regeneration can come later.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | all Phase 2 code | ✓ | 3.11.11 | — |
| pretty_midi | MIDI IO, piano roll, preview synthesis | ✓ | 0.2.10 | — |
| music21 | future export compatibility reuse | ✓ | 9.7.0 | Can be unused in core Phase 2 path |
| matplotlib | static piano-roll rendering | ✓ | 3.10.0 | Could save arrays only, but not recommended |
| numpy | audio tuples, piano-roll arrays | ✓ | 1.26.4 | — |
| gradio | Phase 2 interface surface | ✗ | — | Install project deps before UI verification |
| pytest | automated validation commands | ✗ | — | Manual smoke checks only until installed |
| fluidsynth CLI | high-fidelity soundfont rendering | ✗ | — | Use `pretty_midi.synthesize()` |

**Missing dependencies with no fallback:**
- `gradio` for actual UI execution
- `pytest` for automated test execution

**Missing dependencies with fallback:**
- `fluidsynth` — pure-Python preview is sufficient for Phase 2 planning and likely implementation

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | `pytest` (declared in `pyproject.toml`, not installed in current env) |
| Config file | none |
| Quick run command | `python3 -m pytest tests/test_morphing_workbench.py -q` |
| Full suite command | `python3 -m pytest -q` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| PIPE-04 | Chunked morphing returns concatenated intermediates plus approximation notes | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_chunked_morph_run_carries_approximation_notes -q` | ❌ Wave 0 |
| TRAN-02 | Morphing can run from analyzed source pair | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_adapter_morphs_source_pair -q` | ❌ Wave 0 |
| TRAN-04 | Morph count controls number of returned intermediates | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_morph_count_means_number_of_intermediates -q` | ❌ Wave 0 |
| TRAN-06 | Re-running morph appends runs without reloading sources | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_session_accumulates_runs -q` | ❌ Wave 0 |
| PREV-01 | Generated result produces audio preview tuple or file path | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_preview_audio_artifact_is_generated -q` | ❌ Wave 0 |
| PREV-02 | Generated result produces static piano-roll figure | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_piano_roll_figure_is_generated -q` | ❌ Wave 0 |
| PREV-03 | UI-facing compare payload includes source and generated variants together | integration | `python3 -m pytest tests/test_morphing_workbench.py::test_compare_payload_contains_sources_and_results -q` | ❌ Wave 0 |
| PREV-04 | More than one generated variant is inspectable in session state | unit | `python3 -m pytest tests/test_morphing_workbench.py::test_session_exposes_multiple_variants -q` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `python3 -m pytest tests/test_morphing_workbench.py -q`
- **Per wave merge:** `python3 -m pytest -q`
- **Phase gate:** Full suite green plus manual UI listening pass before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `pytest` install: `python3 -m pip install -e .[dev]`
- [ ] `tests/test_morphing_workbench.py` — Phase 2 adapter/session/preview coverage
- [ ] Preview test fixtures for short and long MIDI examples
- [ ] A manual validation note template for listening across multiple morph families

## Sources

### Primary (HIGH confidence)
- [`pyproject.toml`](/workspace/tema-s/pyproject.toml) - repo-declared dependencies and Python version floor
- [`temas/ui/app.py`](/workspace/tema-s/temas/ui/app.py) - existing Gradio shell and current UI/core boundary
- [`temas/model/adapter.py`](/workspace/tema-s/temas/model/adapter.py) - stable adapter seam that Phase 2 must extend
- [`temas/midi/analysis.py`](/workspace/tema-s/temas/midi/analysis.py) - current warning and approximation behavior for over-scope material
- [`tests/test_app_shell.py`](/workspace/tema-s/tests/test_app_shell.py) - existing architectural expectation that the UI does not embed core logic
- Phase 2 context and UI contract:
  - [02-CONTEXT.md](/workspace/tema-s/.planning/phases/02-morphing-workbench/02-CONTEXT.md)
  - [02-UI-SPEC.md](/workspace/tema-s/.planning/phases/02-morphing-workbench/02-UI-SPEC.md)
- Gradio Audio docs: https://www.gradio.app/4.44.1/docs/gradio/audio
- Gradio State docs: https://www.gradio.app/4.44.1/docs/gradio/state
- pretty_midi docs index and piano-roll docs: https://craffel.github.io/pretty-midi/index.html?highlight=piano

### Secondary (MEDIUM confidence)
- [`genArts2025/README.md`](/workspace/genArts2025/README.md) - confirms morphing currently lives in notebook-first workflows
- [`demovaebar-choro/funcoesUteis/utilProcessing.py`](/workspace/demovaebar-choro/funcoesUteis/utilProcessing.py) - useful evidence for beat/quantization utility patterns, but not clean app boundaries
- [`genArts2025/midiOutputQuantization.py`](/workspace/genArts2025/midiOutputQuantization.py) - evidence for fixed-grid MIDI writing patterns
- music21 PyPI page: https://pypi.org/project/music21/
- matplotlib PyPI page: https://pypi.org/project/matplotlib/

### Tertiary (LOW confidence)
- Inference that a JSON manifest plus saved artifacts is the best initial save-session format; this is based on project constraints and not an official library requirement.
- Inference that actual morph extraction from notebook code will require a dedicated spike because the reusable Python boundary is not visible from the non-notebook sources alone.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - grounded in repo dependencies, installed environment checks, and official docs for key components.
- Architecture: MEDIUM - strongly supported by current code boundaries, but exact morph extraction from notebook code still needs a spike.
- Pitfalls: MEDIUM - supported by repo state and prior research, but some implementation risks depend on the hidden notebook logic.

**Research date:** 2026-04-02
**Valid until:** 2026-05-02
