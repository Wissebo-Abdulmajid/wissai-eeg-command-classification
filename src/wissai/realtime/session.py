"""Typed replay-session events, summaries, and JSON conversion."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np


@dataclass(frozen=True)
class ReplaySessionConfig:
    """Configuration for a replay-mode inference session."""

    window_size: int = 40
    step_size: int = 20
    feature_set: str = "channel_stats_28"
    confidence_threshold: float = 0.5
    max_windows: int | None = None
    dry_run: bool = False
    predictor_name: str = "none"


@dataclass(frozen=True)
class ReplaySessionEvent:
    """Public-safe replay event without raw EEG rows."""

    event_type: str
    window_index: int
    timestamp_start: Any | None = None
    timestamp_end: Any | None = None
    predicted_label: str | None = None
    confidence: float | None = None
    accepted: bool | None = None
    reason: str | None = None
    probabilities: dict[str, float] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ReplaySessionSummary:
    """Aggregate replay-session metrics."""

    total_rows: int
    total_windows: int
    total_predictions: int
    accepted_predictions: int
    rejected_predictions: int
    accepted_rate: float
    label_counts: dict[str, int]
    accepted_label_counts: dict[str, int]
    mean_confidence: float | None
    config: dict[str, Any]


def _sorted_counts(values: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def _infer_total_rows(events: list[ReplaySessionEvent]) -> int:
    totals = [
        int(event.metadata["total_rows"])
        for event in events
        if "total_rows" in event.metadata and event.metadata["total_rows"] is not None
    ]
    if totals:
        return max(totals)

    row_indices = [
        int(event.metadata["row_index"])
        for event in events
        if "row_index" in event.metadata and event.metadata["row_index"] is not None
    ]
    return max(row_indices) + 1 if row_indices else 0


def summarise_session(
    events: list[ReplaySessionEvent],
    config: ReplaySessionConfig,
) -> ReplaySessionSummary:
    """Build aggregate counts from replay events."""

    window_indices = {
        event.window_index for event in events if event.event_type in {"window_ready", "prediction"}
    }
    prediction_events = [event for event in events if event.event_type == "prediction"]
    accepted_events = [event for event in prediction_events if event.accepted is True]
    rejected_events = [event for event in prediction_events if event.accepted is False]
    labels = [event.predicted_label for event in prediction_events if event.predicted_label]
    accepted_labels = [
        event.predicted_label for event in accepted_events if event.predicted_label is not None
    ]
    confidences = [
        float(event.confidence) for event in prediction_events if event.confidence is not None
    ]
    total_predictions = len(prediction_events)
    return ReplaySessionSummary(
        total_rows=_infer_total_rows(events),
        total_windows=len(window_indices),
        total_predictions=total_predictions,
        accepted_predictions=len(accepted_events),
        rejected_predictions=len(rejected_events),
        accepted_rate=(len(accepted_events) / total_predictions if total_predictions else 0.0),
        label_counts=_sorted_counts(labels),
        accepted_label_counts=_sorted_counts(accepted_labels),
        mean_confidence=(sum(confidences) / len(confidences) if confidences else None),
        config=asdict(config),
    )


def session_to_json(
    summary: ReplaySessionSummary,
    events: list[ReplaySessionEvent],
) -> dict[str, Any]:
    """Convert a session to a public-safe JSON dictionary without raw EEG rows."""

    return _json_safe(
        {
            "summary": asdict(summary),
            "events": [asdict(event) for event in events],
        }
    )


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    return value
