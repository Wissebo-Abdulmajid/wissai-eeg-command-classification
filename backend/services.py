"""Service layer for public-safe WissAI API operations."""

from __future__ import annotations

from dataclasses import asdict
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pandas as pd

from backend.schemas import (
    CSVValidationResponse,
    MetadataResponse,
    ReadinessCheck,
    ReadinessResponse,
    ReplayEventSummary,
    ReplayResponse,
)
from backend.settings import Settings
from wissai.config import (
    EXPECTED_EEG_COLUMNS,
    KNOWN_DATASET_LABELS,
    PROJECT_ROOT,
)
from wissai.data_schema import validate_eeg_dataframe
from wissai.features import SUPPORTED_FEATURE_SETS
from wissai.predictors import DemoPredictor
from wissai.preprocessing import create_windows
from wissai.realtime import ReplaySessionConfig, run_replay_session
from wissai.teaching import get_teaching_lessons

SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"


def read_csv_text(csv_text: str, settings: Settings) -> tuple[pd.DataFrame, list[str]]:
    """Parse CSV text with row-count limits and user-facing errors."""

    try:
        frame = pd.read_csv(StringIO(csv_text))
    except Exception as exc:  # noqa: BLE001
        return pd.DataFrame(), [f"Could not parse CSV text: {exc}"]

    if len(frame) > settings.max_upload_rows:
        return frame, [f"CSV row count exceeds MAX_UPLOAD_ROWS={settings.max_upload_rows}."]
    return frame, []


def validate_frame(
    frame: pd.DataFrame,
    parse_errors: list[str] | None = None,
) -> CSVValidationResponse:
    """Validate a dataframe and return a stable API response."""

    errors = list(parse_errors or [])
    if not errors:
        _, validation_errors = validate_eeg_dataframe(frame)
        errors.extend(validation_errors)
    return CSVValidationResponse(
        valid=not errors,
        errors=errors,
        row_count=int(len(frame)),
        columns=[str(column) for column in frame.columns],
    )


def validate_csv_text(csv_text: str, settings: Settings) -> CSVValidationResponse:
    """Validate CSV text against the public EEG schema."""

    frame, parse_errors = read_csv_text(csv_text, settings)
    return validate_frame(frame, parse_errors)


def create_window_summary(
    csv_text: str,
    window_size: int,
    step_size: int,
    settings: Settings,
) -> tuple[CSVValidationResponse, int]:
    """Validate CSV text and count windows without returning raw rows."""

    frame, parse_errors = read_csv_text(csv_text, settings)
    validation = validate_frame(frame, parse_errors)
    if not validation.valid:
        return validation, 0
    windows = create_windows(frame, window_size=window_size, step=step_size)
    return validation, int(len(windows))


def metadata_response() -> MetadataResponse:
    """Return public platform metadata."""

    return MetadataResponse(
        supported_eeg_columns=list(EXPECTED_EEG_COLUMNS),
        supported_feature_sets=list(SUPPORTED_FEATURE_SETS),
        public_labels=list(KNOWN_DATASET_LABELS),
        modes_available=["public_classroom", "private_research_planned", "live_bci_future"],
        limitations=[
            "Public API uses synthetic sample data and demo prediction only.",
            "No private EEG data or model artefacts are loaded by this service.",
            "Replay mode simulates runtime flow from CSV; live hardware streaming is future work.",
            "This service does not make medical, clinical, emergency, or assistive claims.",
        ],
    )


def readiness_response(settings: Settings) -> ReadinessResponse:
    """Check whether public-safe API dependencies are available."""

    checks: dict[str, ReadinessCheck] = {}
    checks["sample_csv"] = ReadinessCheck(
        ok=SAMPLE_CSV_PATH.is_file(),
        detail=str(SAMPLE_CSV_PATH.relative_to(PROJECT_ROOT))
        if SAMPLE_CSV_PATH.is_file()
        else "Data/sample/sample_eeg.csv is missing",
    )

    try:
        import wissai  # noqa: F401

        checks["core_package"] = ReadinessCheck(ok=True, detail="wissai imports")
    except Exception as exc:  # noqa: BLE001
        checks["core_package"] = ReadinessCheck(ok=False, detail=str(exc))

    try:
        predictor = DemoPredictor()
        checks["demo_predictor"] = ReadinessCheck(
            ok=bool(predictor.labels),
            detail=f"DemoPredictor initialised with {len(predictor.labels)} labels",
        )
    except Exception as exc:  # noqa: BLE001
        checks["demo_predictor"] = ReadinessCheck(ok=False, detail=str(exc))

    return ReadinessResponse(
        ready=all(check.ok for check in checks.values()),
        service=settings.service_name,
        mode=settings.wissai_mode,
        checks=checks,
    )


def _write_replay_csv(csv_text: str | None, settings: Settings, directory: Path) -> Path:
    if csv_text is None:
        return SAMPLE_CSV_PATH

    frame, parse_errors = read_csv_text(csv_text, settings)
    validation = validate_frame(frame, parse_errors)
    if not validation.valid:
        raise ValueError("; ".join(validation.errors))

    path = directory / "api_replay.csv"
    frame.to_csv(path, index=False)
    return path


def run_public_replay(
    *,
    csv_text: str | None,
    confidence_threshold: float,
    window_size: int,
    step_size: int,
    max_windows: int | None,
    dry_run: bool,
    feature_set: str,
    settings: Settings,
) -> ReplayResponse:
    """Run public replay mode and return event summaries without raw EEG rows."""

    capped_max_windows = max_windows
    if capped_max_windows is None or capped_max_windows > settings.demo_max_windows:
        capped_max_windows = settings.demo_max_windows

    with TemporaryDirectory() as temporary_directory:
        csv_path = _write_replay_csv(csv_text, settings, Path(temporary_directory))
        predictor = None if dry_run else DemoPredictor()
        config = ReplaySessionConfig(
            window_size=window_size,
            step_size=step_size,
            feature_set=feature_set,
            confidence_threshold=confidence_threshold,
            max_windows=capped_max_windows,
            dry_run=dry_run,
            predictor_name="none" if dry_run else "DemoPredictor",
        )
        summary, events = run_replay_session(csv_path, predictor=predictor, config=config)

    event_summaries = [
        ReplayEventSummary(
            event_type=event.event_type,
            window_index=event.window_index,
            timestamp_start=event.timestamp_start,
            timestamp_end=event.timestamp_end,
            predicted_label=event.predicted_label,
            confidence=event.confidence,
            accepted=event.accepted,
            reason=event.reason,
            metadata=event.metadata,
        )
        for event in events
    ]
    warnings = [
        "DemoPredictor is deterministic simulation only; it is not a trained EEG model.",
        "Replay mode returns metadata and event summaries only, not raw EEG rows.",
    ]
    return ReplayResponse(
        summary=asdict(summary),
        events=event_summaries,
        is_demo_predictor=not dry_run,
        warnings=warnings,
    )


def teaching_lessons_response() -> dict[str, Any]:
    """Return structured public teaching lessons."""

    return {"lessons": get_teaching_lessons()}
