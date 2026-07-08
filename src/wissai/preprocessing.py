"""Inference-time preprocessing for WissAI EEG CSV data.

This module intentionally implements only the minimal preprocessing that is
evidenced by the current saved artefacts: channel selection and fixed-size
windowing into 40x4 windows. The original notebooks include additional research
steps such as scaling, smoothing, and augmentation; those need to be formalised
before being claimed as the production training/inference pipeline.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from wissai.config import DEFAULT_STEP, DEFAULT_WINDOW_SIZE, EEG_CHANNELS
from wissai.data_schema import validate_eeg_dataframe


def create_windows(
    df: pd.DataFrame,
    window_size: int = DEFAULT_WINDOW_SIZE,
    step: int = DEFAULT_STEP,
) -> np.ndarray:
    """Convert a validated EEG dataframe into overlapping windows.

    Returns an array with shape ``(n_windows, window_size, 4)``. If there are not
    enough rows for one full window, an empty array with the expected trailing
    dimensions is returned.
    """

    is_valid, errors = validate_eeg_dataframe(df)
    if not is_valid:
        raise ValueError("; ".join(errors))

    if window_size <= 0:
        raise ValueError("window_size must be positive.")
    if step <= 0:
        raise ValueError("step must be positive.")

    channel_values = (
        df.loc[:, EEG_CHANNELS].apply(pd.to_numeric, errors="raise").to_numpy(dtype=np.float32)
    )

    if len(channel_values) < window_size:
        return np.empty((0, window_size, len(EEG_CHANNELS)), dtype=np.float32)

    windows = [
        channel_values[start : start + window_size]
        for start in range(0, len(channel_values) - window_size + 1, step)
    ]
    return np.asarray(windows, dtype=np.float32)
