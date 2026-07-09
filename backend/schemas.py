"""Pydantic schemas for the WissAI public API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    mode: str


class ReadinessCheck(BaseModel):
    ok: bool
    detail: str


class ReadinessResponse(BaseModel):
    ready: bool
    service: str
    mode: str
    checks: dict[str, ReadinessCheck]


class MetadataResponse(BaseModel):
    supported_eeg_columns: list[str]
    supported_feature_sets: list[str]
    public_labels: list[str]
    modes_available: list[str]
    limitations: list[str]


class CSVTextRequest(BaseModel):
    csv_text: str = Field(..., min_length=1, description="CSV text with WissAI EEG columns.")


class CSVValidationResponse(BaseModel):
    valid: bool
    errors: list[str]
    row_count: int
    columns: list[str]


class WindowRequest(BaseModel):
    csv_text: str = Field(..., min_length=1)
    window_size: int = Field(default=40, ge=1, le=1000)
    step_size: int = Field(default=20, ge=1, le=1000)


class WindowResponse(BaseModel):
    validation: CSVValidationResponse
    window_size: int
    step_size: int
    window_count: int


class ReplayRequest(BaseModel):
    csv_text: str | None = Field(
        default=None,
        description="Optional CSV text. Uses sample if absent.",
    )
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    window_size: int = Field(default=40, ge=1, le=1000)
    step_size: int = Field(default=20, ge=1, le=1000)
    max_windows: int | None = Field(default=5, ge=1, le=100)
    dry_run: bool = False
    feature_set: str = "channel_stats_28"


class ReplayEventSummary(BaseModel):
    event_type: str
    window_index: int
    timestamp_start: Any | None = None
    timestamp_end: Any | None = None
    predicted_label: str | None = None
    confidence: float | None = None
    accepted: bool | None = None
    reason: str | None = None
    metadata: dict[str, Any]


class ReplayResponse(BaseModel):
    summary: dict[str, Any]
    events: list[ReplayEventSummary]
    is_demo_predictor: bool
    warnings: list[str]

    model_config = ConfigDict(json_schema_extra={"description": "No raw EEG rows are returned."})


class TeachingLessonsResponse(BaseModel):
    lessons: list[dict[str, Any]]
