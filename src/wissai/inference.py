"""Inference helpers for WissAI models."""

from __future__ import annotations

from typing import Any

import numpy as np


def predict_windows(model: Any, windows: np.ndarray, labels: list[str]) -> list[dict[str, object]]:
    """Predict labels and probabilities for EEG windows.

    The current artefacts expect 3D input shaped like ``(batch, 40, 4)`` and
    produce one probability vector per window.
    """

    if windows.ndim != 3:
        raise ValueError(
            "windows must be a 3D array shaped as (n_windows, window_size, n_channels)."
        )
    if windows.shape[0] == 0:
        return []
    if not labels:
        raise ValueError("labels must not be empty.")

    raw_probs = np.asarray(model.predict(windows, verbose=0))
    if raw_probs.ndim != 2:
        raise ValueError("model output must be a 2D probability array.")
    if raw_probs.shape[0] != windows.shape[0]:
        raise ValueError("model output row count does not match input windows.")
    if raw_probs.shape[1] != len(labels):
        raise ValueError(
            f"model returned {raw_probs.shape[1]} probabilities but {len(labels)} labels exist."
        )

    predictions: list[dict[str, object]] = []
    for row in raw_probs:
        index = int(np.argmax(row))
        probabilities = {label: float(row[label_index]) for label_index, label in enumerate(labels)}
        predictions.append(
            {
                "predicted_label": labels[index],
                "confidence": float(row[index]),
                "probabilities": probabilities,
            }
        )

    return predictions
