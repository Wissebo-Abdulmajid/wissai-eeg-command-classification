"""Central project configuration for WissAI."""

from __future__ import annotations

import os
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent


def _resolve_project_root() -> Path:
    override = os.getenv("WISSAI_PROJECT_ROOT")
    if override:
        return Path(override).expanduser().resolve()
    return PACKAGE_ROOT.parents[1]


PROJECT_ROOT = _resolve_project_root()

EXPECTED_EEG_COLUMNS: tuple[str, ...] = ("Timestamp", "TP9", "AF7", "AF8", "TP10")
EEG_CHANNELS: tuple[str, ...] = ("TP9", "AF7", "AF8", "TP10")

KNOWN_DATASET_LABELS: tuple[str, ...] = (
    "call",
    "cancel",
    "go",
    "help",
    "left",
    "no",
    "right",
    "select",
    "stop",
    "yes",
)

DEFAULT_MODEL_FILENAME = "best_cnn_lstm_model.keras"
DEFAULT_LABELS_FILENAME = "label_classes.npy"
DEFAULT_X_TEST_FILENAME = "X_test_real.npy"
DEFAULT_Y_TEST_FILENAME = "y_test_real.npy"

# The legacy Streamlit app loads from "models/..." relative to eegnet_app.
# Prefer that location for behavioural compatibility, then search cleaner
# future locations and legacy research folders.
MODEL_SEARCH_DIRS: tuple[Path, ...] = (
    PROJECT_ROOT / "eegnet_app" / "models",
    PROJECT_ROOT / "models",
    PROJECT_ROOT / "Models",
    PROJECT_ROOT,
)

DEFAULT_WINDOW_SIZE = 40
DEFAULT_STEP = 20
