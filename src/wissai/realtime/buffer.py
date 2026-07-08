"""Window buffer for replay-mode EEG runtime."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from wissai.config import DEFAULT_STEP, DEFAULT_WINDOW_SIZE, EEG_CHANNELS


class EEGWindowBuffer:
    """Collect stream rows and emit fixed-size ``(40, 4)`` windows by default."""

    def __init__(
        self,
        window_size: int = DEFAULT_WINDOW_SIZE,
        step_size: int = DEFAULT_STEP,
        channels: tuple[str, ...] = EEG_CHANNELS,
    ) -> None:
        if window_size <= 0:
            raise ValueError("window_size must be positive.")
        if step_size <= 0:
            raise ValueError("step_size must be positive.")
        self.window_size = window_size
        self.step_size = step_size
        self.channels = channels
        self._rows: list[list[float]] = []

    def add_row(self, row: dict[str, Any]) -> np.ndarray | None:
        """Add one row and return a ready window, or ``None`` if incomplete."""

        missing = [channel for channel in self.channels if channel not in row]
        if missing:
            raise ValueError(f"Stream row missing channel(s): {', '.join(missing)}.")
        values = pd.to_numeric(
            pd.Series([row[channel] for channel in self.channels]), errors="coerce"
        )
        if values.isna().any():
            raise ValueError("Stream row contains non-numeric or missing EEG channel values.")

        self._rows.append(values.to_numpy(dtype=np.float32).tolist())
        if len(self._rows) < self.window_size:
            return None

        window = np.asarray(self._rows[: self.window_size], dtype=np.float32)
        self._rows = self._rows[self.step_size :]
        return window
