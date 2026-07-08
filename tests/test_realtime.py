from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from wissai.realtime import BCIRuntime, CSVReplayEEGStream, EEGWindowBuffer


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


def test_csv_replay_stream_yields_rows(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path, rows=3)

    rows = list(CSVReplayEEGStream(csv_path).rows())

    assert len(rows) == 3
    assert rows[0]["TP9"] == 0.0


def test_window_buffer_emits_expected_shape(valid_eeg_dataframe: pd.DataFrame) -> None:
    buffer = EEGWindowBuffer(window_size=40, step_size=20)
    emitted = None
    for row in valid_eeg_dataframe.head(40).to_dict(orient="records"):
        emitted = buffer.add_row(row)

    assert emitted is not None
    assert emitted.shape == (40, 4)


def test_runtime_works_without_model(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)
    runtime = BCIRuntime(
        stream=CSVReplayEEGStream(csv_path),
        buffer=EEGWindowBuffer(window_size=40, step_size=20),
    )

    events = runtime.run(max_windows=1)

    assert events[0]["type"] == "window_ready"


def test_runtime_calls_dummy_inference_callback(tmp_path: Path) -> None:
    csv_path = tmp_path / "stream.csv"
    _write_stream_csv(csv_path)

    def infer(window: np.ndarray) -> dict[str, object]:
        return {"label": "go", "confidence": 0.25, "window_mean": float(window.mean())}

    runtime = BCIRuntime(
        stream=CSVReplayEEGStream(csv_path),
        buffer=EEGWindowBuffer(window_size=40, step_size=20),
        inference_callback=infer,
        confidence_threshold=0.99,
    )

    events = runtime.run(max_windows=1)
    event_types = [event["type"] for event in events]

    assert "prediction_ready" in event_types
    assert "low_confidence" in event_types
