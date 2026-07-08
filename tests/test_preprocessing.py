from __future__ import annotations

import numpy as np
import pandas as pd

from wissai.preprocessing import create_windows


def test_valid_dataframe_creates_windows(valid_eeg_dataframe: pd.DataFrame) -> None:
    windows = create_windows(valid_eeg_dataframe)

    assert len(windows) > 0


def test_window_shape_is_expected(valid_eeg_dataframe: pd.DataFrame) -> None:
    windows = create_windows(valid_eeg_dataframe, window_size=40, step=20)

    assert windows.shape == (2, 40, 4)


def test_window_dtype_is_float32(valid_eeg_dataframe: pd.DataFrame) -> None:
    windows = create_windows(valid_eeg_dataframe)

    assert windows.dtype == np.float32


def test_short_dataframe_returns_empty_windows(short_eeg_dataframe: pd.DataFrame) -> None:
    windows = create_windows(short_eeg_dataframe, window_size=40, step=20)

    assert windows.shape == (0, 40, 4)


def test_windowing_is_deterministic(valid_eeg_dataframe: pd.DataFrame) -> None:
    first = create_windows(valid_eeg_dataframe)
    second = create_windows(valid_eeg_dataframe)

    np.testing.assert_array_equal(first, second)


def test_step_size_affects_number_of_windows(valid_eeg_dataframe: pd.DataFrame) -> None:
    step_20 = create_windows(valid_eeg_dataframe, window_size=40, step=20)
    step_10 = create_windows(valid_eeg_dataframe, window_size=40, step=10)

    assert len(step_10) > len(step_20)


def test_windows_have_no_nan_or_infinity(valid_eeg_dataframe: pd.DataFrame) -> None:
    windows = create_windows(valid_eeg_dataframe)

    assert np.isfinite(windows).all()
