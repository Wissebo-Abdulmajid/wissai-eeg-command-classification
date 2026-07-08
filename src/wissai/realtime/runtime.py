"""Replay/simulation BCI runtime wiring stream, buffer, and optional inference."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from wissai.data_schema import validate_eeg_dataframe
from wissai.features import extract_features_for_windows
from wissai.predictors import BasePredictor, DemoPredictor, apply_confidence_policy
from wissai.realtime.buffer import EEGWindowBuffer
from wissai.realtime.session import (
    ReplaySessionConfig,
    ReplaySessionEvent,
    ReplaySessionSummary,
    summarise_session,
)
from wissai.realtime.stream import BaseEEGStream, CSVReplayEEGStream

InferenceCallback = Callable[[np.ndarray], dict[str, Any]]


class BCIRuntime:
    """Run replay-mode EEG windows through an optional inference callback."""

    def __init__(
        self,
        stream: BaseEEGStream,
        buffer: EEGWindowBuffer,
        inference_callback: InferenceCallback | None = None,
        confidence_threshold: float = 0.5,
    ) -> None:
        self.stream = stream
        self.buffer = buffer
        self.inference_callback = inference_callback
        self.confidence_threshold = confidence_threshold

    def run(
        self, max_rows: int | None = None, max_windows: int | None = None
    ) -> list[dict[str, Any]]:
        """Run the replay runtime and return structured runtime events."""

        events: list[dict[str, Any]] = []
        windows_seen = 0
        for row_index, row in enumerate(self.stream.rows()):
            if max_rows is not None and row_index >= max_rows:
                break
            try:
                window = self.buffer.add_row(row)
            except ValueError as exc:
                events.append({"type": "error", "row_index": row_index, "message": str(exc)})
                continue

            if window is None:
                continue

            events.append(
                {
                    "type": "window_ready",
                    "row_index": row_index,
                    "window_shape": tuple(window.shape),
                }
            )
            windows_seen += 1

            if self.inference_callback is not None:
                prediction = self.inference_callback(window)
                confidence = float(prediction.get("confidence", 0.0))
                events.append(
                    {
                        "type": "prediction_ready",
                        "row_index": row_index,
                        "prediction": prediction,
                    }
                )
                if confidence < self.confidence_threshold:
                    events.append(
                        {
                            "type": "low_confidence",
                            "row_index": row_index,
                            "confidence": confidence,
                            "threshold": self.confidence_threshold,
                        }
                    )

            if max_windows is not None and windows_seen >= max_windows:
                break
        return events


def _validate_replay_config(config: ReplaySessionConfig) -> None:
    if config.window_size <= 0:
        raise ValueError("window_size must be positive.")
    if config.step_size <= 0:
        raise ValueError("step_size must be positive.")
    if config.max_windows is not None and config.max_windows <= 0:
        raise ValueError("max_windows must be positive when provided.")
    if not 0.0 <= float(config.confidence_threshold) <= 1.0:
        raise ValueError("confidence_threshold must be between 0 and 1.")


def _validate_replay_csv(csv_path: str | Path) -> tuple[Path, int]:
    path = Path(csv_path)
    if not path.exists():
        raise ValueError(f"CSV file does not exist: {path}")
    try:
        frame = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Could not read replay CSV: {exc}") from exc

    is_valid, errors = validate_eeg_dataframe(frame)
    if not is_valid:
        raise ValueError(f"Replay CSV failed validation: {'; '.join(errors)}")
    return path, len(frame)


def run_replay_session(
    csv_path: str | Path,
    predictor: BasePredictor | None = None,
    config: ReplaySessionConfig | None = None,
) -> tuple[ReplaySessionSummary, list[ReplaySessionEvent]]:
    """Run a public-safe CSV replay inference session.

    If no predictor is supplied and `dry_run` is false, the runner uses
    `DemoPredictor`, a deterministic simulation predictor that is not a trained
    EEG model. If `dry_run` is true, the session emits only window-ready events.
    """

    session_config = config or ReplaySessionConfig()
    _validate_replay_config(session_config)
    path, total_rows = _validate_replay_csv(csv_path)

    active_predictor = predictor
    if active_predictor is None and not session_config.dry_run:
        active_predictor = DemoPredictor()
    if active_predictor is not None:
        session_config = replace(
            session_config,
            dry_run=False,
            predictor_name=active_predictor.__class__.__name__,
        )
    elif session_config.predictor_name == "none":
        session_config = replace(session_config, predictor_name="none")

    stream = CSVReplayEEGStream(path)
    buffer = EEGWindowBuffer(
        window_size=session_config.window_size,
        step_size=session_config.step_size,
    )
    events: list[ReplaySessionEvent] = []
    timestamp_buffer: list[Any] = []
    windows_seen = 0

    for row_index, row in enumerate(stream.rows()):
        timestamp_buffer.append(row.get("Timestamp"))
        try:
            window = buffer.add_row(row)
        except ValueError as exc:
            raise ValueError(f"Malformed replay row {row_index}: {exc}") from exc

        if window is None:
            continue

        timestamps = timestamp_buffer[: session_config.window_size]
        timestamp_buffer = timestamp_buffer[session_config.step_size :]
        window_index = windows_seen
        windows_seen += 1
        metadata = {
            "row_index": row_index,
            "window_shape": tuple(int(value) for value in window.shape),
            "feature_set": session_config.feature_set,
            "total_rows": total_rows,
        }

        if active_predictor is None:
            events.append(
                ReplaySessionEvent(
                    event_type="window_ready",
                    window_index=window_index,
                    timestamp_start=timestamps[0] if timestamps else None,
                    timestamp_end=timestamps[-1] if timestamps else None,
                    metadata=metadata,
                )
            )
        else:
            features = extract_features_for_windows(
                window.reshape(1, *window.shape),
                feature_set=session_config.feature_set,
            )
            prediction = active_predictor.predict_features(features)[0]
            prediction = apply_confidence_policy(
                prediction,
                session_config.confidence_threshold,
            )
            events.append(
                ReplaySessionEvent(
                    event_type="prediction",
                    window_index=window_index,
                    timestamp_start=timestamps[0] if timestamps else None,
                    timestamp_end=timestamps[-1] if timestamps else None,
                    predicted_label=prediction.label,
                    confidence=prediction.confidence,
                    accepted=prediction.accepted,
                    reason=prediction.reason,
                    probabilities=prediction.probabilities,
                    metadata={
                        **metadata,
                        "predictor_name": session_config.predictor_name,
                        "predictor_is_demo": bool(getattr(active_predictor, "is_demo", False)),
                    },
                )
            )

        if session_config.max_windows is not None and windows_seen >= session_config.max_windows:
            break

    if windows_seen == 0:
        raise ValueError(
            "Replay CSV does not contain enough rows to create one full EEG window "
            f"of size {session_config.window_size}."
        )

    return summarise_session(events, session_config), events
