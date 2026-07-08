from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from wissai.predictors import DemoPredictor
from wissai.realtime import ReplaySessionConfig, run_replay_session, session_to_json


def _write_stream_csv(path: Path, rows: int = 60) -> None:
    frame = pd.DataFrame(
        {
            "Timestamp": np.arange(rows),
            "TP9": np.linspace(0.0, 1.0, rows),
            "AF7": np.linspace(1.0, 2.0, rows),
            "AF8": np.linspace(2.0, 1.0, rows),
            "TP10": np.sin(np.linspace(0.0, np.pi, rows)),
        }
    )
    frame.to_csv(path, index=False)


def test_dry_run_replay_produces_window_events(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)
    config = ReplaySessionConfig(window_size=40, step_size=20, dry_run=True)

    summary, events = run_replay_session(csv_path, config=config)

    assert summary.total_windows == 2
    assert summary.total_predictions == 0
    assert {event.event_type for event in events} == {"window_ready"}


def test_demo_predictor_replay_produces_prediction_events(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)
    config = ReplaySessionConfig(window_size=40, step_size=20, max_windows=1)

    summary, events = run_replay_session(csv_path, predictor=DemoPredictor(), config=config)

    assert summary.total_windows == 1
    assert summary.total_predictions == 1
    assert events[0].event_type == "prediction"
    assert events[0].metadata["predictor_is_demo"] is True


def test_high_threshold_rejects_demo_predictions(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)
    config = ReplaySessionConfig(confidence_threshold=1.0, max_windows=2)

    summary, events = run_replay_session(csv_path, predictor=DemoPredictor(), config=config)

    assert summary.rejected_predictions == 2
    assert all(event.accepted is False for event in events)
    assert all(event.reason == "below_threshold" for event in events)


def test_invalid_csv_fails_clearly(tmp_path: Path) -> None:
    csv_path = tmp_path / "bad.csv"
    pd.DataFrame({"Timestamp": [0], "TP9": [0.1]}).to_csv(csv_path, index=False)

    with pytest.raises(ValueError, match="failed validation"):
        run_replay_session(csv_path, config=ReplaySessionConfig(dry_run=True))


def test_max_windows_limits_replay_runtime(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path, rows=100)

    summary, events = run_replay_session(
        csv_path,
        config=ReplaySessionConfig(dry_run=True, max_windows=2),
    )

    assert summary.total_windows == 2
    assert len(events) == 2


def test_replay_session_output_excludes_raw_eeg_rows(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)

    summary, events = run_replay_session(
        csv_path,
        predictor=DemoPredictor(),
        config=ReplaySessionConfig(max_windows=1),
    )
    payload = session_to_json(summary, events)

    assert "raw_rows" not in str(payload)
    assert "TP9" not in str(payload)
