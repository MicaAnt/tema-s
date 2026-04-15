"""UI-facing session and preview structures for TEMA-S."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from temas.midi.types import DecodeResult, SourcePair, WarningRecord
from temas.model.morphing import MorphResult, MorphRun
from temas.model.preview import MorphPreviewArtifacts, SourcePreviewArtifacts, build_preview_artifacts, build_source_preview


@dataclass(slots=True)
class SourceSummary:
    source_id: str
    original_name: str
    warning_count: int
    approximation_count: int


@dataclass(slots=True)
class InspectionSummary:
    source_id: str
    title: str
    lines: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PhaseOneSession:
    pair: SourcePair
    decoded_results: list[DecodeResult]
    warnings: list[WarningRecord]
    credits_text: str


@dataclass(slots=True)
class MorphResultViewModel:
    result_id: str
    position: int
    interpolation_position: float
    chunk_count: int
    warnings_count: int
    approximation_count: int
    preview: MorphPreviewArtifacts
    decoded_output: DecodeResult
    audio_path: Path | None = None
    piano_roll_path: Path | None = None

    @classmethod
    def from_result(cls, result: MorphResult) -> "MorphResultViewModel":
        preview = build_preview_artifacts(result, include_audio=False)
        return cls(
            result_id=result.result_id,
            position=result.position,
            interpolation_position=result.interpolation_position,
            chunk_count=result.chunk_count,
            warnings_count=len(result.warnings),
            approximation_count=len(result.approximations),
            preview=preview,
            decoded_output=result.decoded_output,
        )


@dataclass(slots=True)
class MorphRunViewModel:
    run_id: str
    morph_count: int
    source_a_name: str
    source_b_name: str
    warnings_count: int
    approximation_count: int
    chunking_used: bool
    results: list[MorphResultViewModel] = field(default_factory=list)

    @classmethod
    def from_run(cls, run: MorphRun) -> "MorphRunViewModel":
        return cls(
            run_id=run.run_id,
            morph_count=run.morph_count,
            source_a_name=run.source_pair.source_a.original_name,
            source_b_name=run.source_pair.source_b.original_name,
            warnings_count=len(run.warnings),
            approximation_count=len(run.approximations),
            chunking_used=bool(run.chunk_plan and run.chunk_plan.uses_chunking),
            results=[MorphResultViewModel.from_result(result) for result in run.results],
        )


@dataclass(slots=True)
class MorphWorkbenchSession:
    pair: SourcePair | None = None
    runs: list[MorphRunViewModel] = field(default_factory=list)
    source_previews: dict[str, SourcePreviewArtifacts] = field(default_factory=dict)
    selected_run_id: str | None = None
    selected_result_id: str | None = None
    is_dirty: bool = False
    saved_session_path: Path | None = None

    def append_run(self, run: MorphRun) -> MorphRunViewModel:
        run_view = MorphRunViewModel.from_run(run)
        self.set_pair(run.source_pair)
        self.runs.append(run_view)
        self.selected_run_id = run_view.run_id
        if run_view.results:
            self.selected_result_id = run_view.results[0].result_id
        self.is_dirty = True
        return run_view

    def set_pair(self, pair: SourcePair) -> None:
        self.pair = pair
        self.source_previews = {
            pair.source_a.source_id: build_source_preview(pair.source_a, include_audio=False),
            pair.source_b.source_id: build_source_preview(pair.source_b, include_audio=False),
        }

    def select_result(self, run_id: str, result_id: str) -> None:
        self.selected_run_id = run_id
        self.selected_result_id = result_id

    def mark_saved(self, session_path: Path) -> None:
        self.saved_session_path = session_path
        self.is_dirty = False

    def selected_result(self) -> MorphResultViewModel | None:
        for run in self.runs:
            if run.run_id != self.selected_run_id:
                continue
            for result in run.results:
                if result.result_id == self.selected_result_id:
                    return result
        return None


@dataclass(slots=True)
class SessionSaveResult:
    session_dir: Path
    manifest_path: Path
    artifact_dir: Path
    run_count: int


@dataclass(slots=True)
class SessionLoadResult:
    session: MorphWorkbenchSession
    manifest_path: Path
