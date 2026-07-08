"""Replay/simulation BCI runtime wiring stream, buffer, and optional inference."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np

from wissai.realtime.buffer import EEGWindowBuffer
from wissai.realtime.stream import BaseEEGStream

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
