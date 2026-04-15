"""Explicit manifest-backed persistence for morphing workbench sessions."""

from __future__ import annotations

import json
import wave
from dataclasses import asdict
from pathlib import Path
from typing import Any

try:
    import numpy as np
except ImportError:  # pragma: no cover - environment dependent
    np = None

from temas.midi.types import ApproximationNote, DecodeResult, MidiSource, SourcePair, WarningRecord
from temas.model.preview import AudioPreviewArtifact, MorphPreviewArtifacts, PianoRollPreviewArtifact

from .view_models import (
    MorphResultViewModel,
    MorphRunViewModel,
    MorphWorkbenchSession,
    SessionLoadResult,
    SessionSaveResult,
)


def save_session(session: MorphWorkbenchSession, destination: str | Path) -> SessionSaveResult:
    """Persist a workbench session as a JSON manifest plus artifact files."""

    session_dir = Path(destination)
    artifact_dir = session_dir / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    manifest_runs = []
    for run in session.runs:
        run_dir = artifact_dir / run.run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        manifest_results = []
        for result in run.results:
            audio_path = _write_audio_artifact(run_dir, result)
            piano_roll_path = _write_piano_roll_artifact(run_dir, result)
            result.audio_path = audio_path
            result.piano_roll_path = piano_roll_path
            manifest_results.append(_serialize_result(result, session_dir))
        manifest_runs.append(_serialize_run(run, manifest_results))

    manifest = {
        "pair": _serialize_pair(session.pair),
        "selected_run_id": session.selected_run_id,
        "selected_result_id": session.selected_result_id,
        "is_dirty": False,
        "saved_session_path": str(session_dir),
        "runs": manifest_runs,
    }
    manifest_path = session_dir / "session.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    session.mark_saved(session_dir)
    return SessionSaveResult(
        session_dir=session_dir,
        manifest_path=manifest_path,
        artifact_dir=artifact_dir,
        run_count=len(session.runs),
    )


def load_session(destination: str | Path) -> SessionLoadResult:
    """Load a previously saved workbench session manifest."""

    session_dir = Path(destination)
    manifest_path = session_dir / "session.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    session = MorphWorkbenchSession(
        pair=_deserialize_pair(manifest.get("pair")),
        selected_run_id=manifest.get("selected_run_id"),
        selected_result_id=manifest.get("selected_result_id"),
        is_dirty=bool(manifest.get("is_dirty", False)),
        saved_session_path=session_dir,
        runs=[_deserialize_run(run_data, session_dir) for run_data in manifest.get("runs", [])],
    )
    if session.pair is not None:
        session.set_pair(session.pair)
    session.mark_saved(session_dir)
    return SessionLoadResult(session=session, manifest_path=manifest_path)


def _write_audio_artifact(run_dir: Path, result: MorphResultViewModel) -> Path | None:
    preview = result.preview.audio
    if preview.status != "ready" or preview.samples is None or preview.sample_rate is None:
        return None

    path = run_dir / f"{result.result_id}-audio.wav"
    samples = preview.samples
    if np is not None:
        array = np.asarray(samples, dtype=np.float32)
        clipped = np.clip(array, -1.0, 1.0)
        pcm = (clipped * 32767).astype(np.int16)
        frame_bytes = pcm.tobytes()
    else:  # pragma: no cover - numpy is an installed dependency
        integers = bytearray()
        for sample in samples:
            value = max(-1.0, min(1.0, float(sample)))
            pcm_value = int(value * 32767)
            integers.extend(int(pcm_value).to_bytes(2, byteorder="little", signed=True))
        frame_bytes = bytes(integers)

    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(preview.sample_rate)
        handle.writeframes(frame_bytes)
    return path


def _write_piano_roll_artifact(run_dir: Path, result: MorphResultViewModel) -> Path | None:
    preview = result.preview.piano_roll
    if preview.status != "ready" or preview.image_bytes is None:
        return None

    path = run_dir / f"{result.result_id}-pianoroll.png"
    path.write_bytes(preview.image_bytes)
    return path


def _serialize_run(run: MorphRunViewModel, manifest_results: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "run_id": run.run_id,
        "morph_count": run.morph_count,
        "source_a_name": run.source_a_name,
        "source_b_name": run.source_b_name,
        "warnings_count": run.warnings_count,
        "approximation_count": run.approximation_count,
        "chunking_used": run.chunking_used,
        "results": manifest_results,
    }


def _serialize_result(result: MorphResultViewModel, session_dir: Path) -> dict[str, Any]:
    return {
        "result_id": result.result_id,
        "position": result.position,
        "interpolation_position": result.interpolation_position,
        "chunk_count": result.chunk_count,
        "warnings_count": result.warnings_count,
        "approximation_count": result.approximation_count,
        "preview": {
            "result_id": result.preview.result_id,
            "audio": _serialize_audio_preview(result.preview.audio),
            "piano_roll": _serialize_piano_roll_preview(result.preview.piano_roll),
            "summary_lines": list(result.preview.summary_lines),
        },
        "decoded_output": {
            "source_id": result.decoded_output.source_id,
            "payload": result.decoded_output.payload,
            "warnings": [asdict(warning) for warning in result.decoded_output.warnings],
            "approximations": [asdict(note) for note in result.decoded_output.approximations],
        },
        "audio_path": _relative_path(result.audio_path, session_dir),
        "piano_roll_path": _relative_path(result.piano_roll_path, session_dir),
    }


def _serialize_audio_preview(preview: AudioPreviewArtifact) -> dict[str, Any]:
    return {
        "status": preview.status,
        "sample_rate": preview.sample_rate,
        "format": preview.format,
        "detail": preview.detail,
        "sample_count": preview.sample_count,
    }


def _serialize_piano_roll_preview(preview: PianoRollPreviewArtifact) -> dict[str, Any]:
    return {
        "status": preview.status,
        "detail": preview.detail,
        "note_count": preview.note_count,
        "dimensions": list(preview.dimensions) if preview.dimensions else None,
    }


def _relative_path(path: Path | None, session_dir: Path) -> str | None:
    if path is None:
        return None
    return str(path.relative_to(session_dir))


def _serialize_pair(pair: SourcePair | None) -> dict[str, Any] | None:
    if pair is None:
        return None
    return {
        "source_a": _serialize_source(pair.source_a),
        "source_b": _serialize_source(pair.source_b),
    }


def _serialize_source(source: MidiSource) -> dict[str, Any]:
    return {
        "source_id": source.source_id,
        "path": str(source.path),
        "original_name": source.original_name,
        "warnings": [asdict(warning) for warning in source.warnings],
        "approximations": [asdict(note) for note in source.approximations],
        "metadata": dict(source.metadata),
    }


def _deserialize_run(run_data: dict[str, Any], session_dir: Path) -> MorphRunViewModel:
    return MorphRunViewModel(
        run_id=run_data["run_id"],
        morph_count=run_data["morph_count"],
        source_a_name=run_data["source_a_name"],
        source_b_name=run_data["source_b_name"],
        warnings_count=run_data["warnings_count"],
        approximation_count=run_data["approximation_count"],
        chunking_used=run_data["chunking_used"],
        results=[_deserialize_result(result_data, session_dir) for result_data in run_data.get("results", [])],
    )


def _deserialize_result(result_data: dict[str, Any], session_dir: Path) -> MorphResultViewModel:
    preview_data = result_data["preview"]
    return MorphResultViewModel(
        result_id=result_data["result_id"],
        position=result_data["position"],
        interpolation_position=result_data["interpolation_position"],
        chunk_count=result_data["chunk_count"],
        warnings_count=result_data["warnings_count"],
        approximation_count=result_data["approximation_count"],
        preview=MorphPreviewArtifacts(
            result_id=preview_data["result_id"],
            audio=AudioPreviewArtifact(**preview_data["audio"]),
            piano_roll=PianoRollPreviewArtifact(
                **{
                    **preview_data["piano_roll"],
                    "dimensions": tuple(preview_data["piano_roll"]["dimensions"])
                    if preview_data["piano_roll"].get("dimensions")
                    else None,
                }
            ),
            summary_lines=list(preview_data.get("summary_lines", [])),
        ),
        decoded_output=DecodeResult(
            source_id=result_data["decoded_output"]["source_id"],
            payload=result_data["decoded_output"]["payload"],
            warnings=[WarningRecord(**warning) for warning in result_data["decoded_output"].get("warnings", [])],
            approximations=[
                ApproximationNote(**note) for note in result_data["decoded_output"].get("approximations", [])
            ],
        ),
        audio_path=_resolve_path(result_data.get("audio_path"), session_dir),
        piano_roll_path=_resolve_path(result_data.get("piano_roll_path"), session_dir),
    )


def _resolve_path(path: str | None, session_dir: Path) -> Path | None:
    if path is None:
        return None
    return session_dir / path


def _deserialize_pair(pair_data: dict[str, Any] | None) -> SourcePair | None:
    if pair_data is None:
        return None
    return SourcePair(
        source_a=_deserialize_source(pair_data["source_a"]),
        source_b=_deserialize_source(pair_data["source_b"]),
    )


def _deserialize_source(source_data: dict[str, Any]) -> MidiSource:
    return MidiSource(
        source_id=source_data["source_id"],
        path=Path(source_data["path"]),
        original_name=source_data["original_name"],
        warnings=[WarningRecord(**warning) for warning in source_data.get("warnings", [])],
        approximations=[ApproximationNote(**note) for note in source_data.get("approximations", [])],
        metadata=dict(source_data.get("metadata", {})),
    )
