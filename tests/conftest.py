from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def valid_eeg_dataframe() -> pd.DataFrame:
    rows = 60
    timestamps = np.arange(rows, dtype=np.float64) / 256.0
    return pd.DataFrame(
        {
            "Timestamp": timestamps,
            "TP9": np.linspace(-1.0, 1.0, rows),
            "AF7": np.linspace(0.0, 2.0, rows),
            "AF8": np.linspace(1.0, -1.0, rows),
            "TP10": np.sin(np.linspace(0.0, np.pi, rows)),
        }
    )


@pytest.fixture
def short_eeg_dataframe(valid_eeg_dataframe: pd.DataFrame) -> pd.DataFrame:
    return valid_eeg_dataframe.head(20).copy()


@pytest.fixture
def dummy_labels() -> list[str]:
    return ["go", "no", "stop", "yes"]


class DummyModel:
    def __init__(self, output_width: int = 4) -> None:
        self.output_width = output_width
        self.input_shape = (None, 40, 4)

    def predict(self, windows, verbose: int = 0):  # noqa: ARG002
        base = np.zeros((len(windows), self.output_width), dtype=np.float32)
        if self.output_width == 0:
            return base
        pattern = np.arange(1, self.output_width + 1, dtype=np.float32)
        pattern = pattern / pattern.sum()
        base[:] = pattern
        return base


@pytest.fixture
def dummy_model() -> DummyModel:
    return DummyModel()
