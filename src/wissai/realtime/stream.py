"""Replay-mode EEG stream interfaces."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pandas as pd


class BaseEEGStream(ABC):
    """Abstract interface for EEG row streams."""

    @abstractmethod
    def rows(self) -> Iterator[dict[str, Any]]:
        """Yield EEG rows in stream order."""


class CSVReplayEEGStream(BaseEEGStream):
    """Replay a CSV file row-by-row without requiring live EEG hardware."""

    def __init__(self, path: str | Path, playback_speed: float | None = None) -> None:
        self.path = Path(path)
        self.playback_speed = playback_speed

    def rows(self) -> Iterator[dict[str, Any]]:
        frame = pd.read_csv(self.path)
        delay = None
        if self.playback_speed is not None and self.playback_speed > 0:
            delay = 1.0 / self.playback_speed
        for row in frame.to_dict(orient="records"):
            if delay is not None:
                time.sleep(delay)
            yield row
