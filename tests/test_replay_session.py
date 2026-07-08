from __future__ import annotations

import pytest

from wissai.realtime import (
    ReplaySessionConfig,
    ReplaySessionEvent,
    session_to_json,
    summarise_session,
)


def test_session_summary_counts_acceptance_and_labels() -> None:
    config = ReplaySessionConfig(confidence_threshold=0.7, predictor_name="DemoPredictor")
    events = [
        ReplaySessionEvent(
            event_type="prediction",
            window_index=0,
            predicted_label="go",
            confidence=0.8,
            accepted=True,
            metadata={"row_index": 39, "total_rows": 60},
        ),
        ReplaySessionEvent(
            event_type="prediction",
            window_index=1,
            predicted_label="stop",
            confidence=0.4,
            accepted=False,
            reason="below_threshold",
            metadata={"row_index": 59, "total_rows": 60},
        ),
    ]

    summary = summarise_session(events, config)

    assert summary.total_rows == 60
    assert summary.total_windows == 2
    assert summary.total_predictions == 2
    assert summary.accepted_predictions == 1
    assert summary.rejected_predictions == 1
    assert summary.accepted_rate == 0.5
    assert summary.label_counts == {"go": 1, "stop": 1}
    assert summary.accepted_label_counts == {"go": 1}
    assert summary.mean_confidence == pytest.approx(0.6)


def test_session_json_does_not_include_raw_rows() -> None:
    config = ReplaySessionConfig(dry_run=True)
    events = [
        ReplaySessionEvent(
            event_type="window_ready",
            window_index=0,
            metadata={"row_index": 39, "window_shape": (40, 4), "total_rows": 60},
        )
    ]
    payload = session_to_json(summarise_session(events, config), events)

    assert "summary" in payload
    assert "events" in payload
    assert "raw_rows" not in str(payload)
    assert "TP9" not in str(payload)


def test_empty_session_summary_is_graceful() -> None:
    summary = summarise_session([], ReplaySessionConfig(dry_run=True))

    assert summary.total_rows == 0
    assert summary.total_windows == 0
    assert summary.total_predictions == 0
    assert summary.accepted_rate == 0.0
    assert summary.mean_confidence is None
