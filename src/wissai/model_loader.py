"""Model and artefact discovery/loading for WissAI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from wissai.config import (
    DEFAULT_LABELS_FILENAME,
    DEFAULT_MODEL_FILENAME,
    DEFAULT_X_TEST_FILENAME,
    DEFAULT_Y_TEST_FILENAME,
    MODEL_SEARCH_DIRS,
)


class ArtifactError(RuntimeError):
    """Raised when required model artefacts are missing or inconsistent."""


@dataclass(frozen=True)
class ArtifactBundle:
    """Resolved model and evaluation artefacts."""

    model_path: Path
    labels_path: Path
    x_test_path: Path | None
    y_test_path: Path | None
    warnings: tuple[str, ...] = ()


def _existing_file(directory: Path, filename: str) -> Path | None:
    path = directory / filename
    return path if path.is_file() else None


def find_default_artifacts(search_dirs: tuple[Path, ...] = MODEL_SEARCH_DIRS) -> ArtifactBundle:
    """Discover the default model, labels, and optional saved test arrays.

    The legacy app location is preferred for compatibility. If additional model
    files are found elsewhere, warnings are returned instead of silently hiding
    the ambiguity.
    """

    model_candidates: list[Path] = []
    labels_candidates: list[Path] = []
    x_test_candidates: list[Path] = []
    y_test_candidates: list[Path] = []

    for directory in search_dirs:
        if not directory.exists():
            continue
        model = _existing_file(directory, DEFAULT_MODEL_FILENAME)
        labels = _existing_file(directory, DEFAULT_LABELS_FILENAME)
        x_test = _existing_file(directory, DEFAULT_X_TEST_FILENAME)
        y_test = _existing_file(directory, DEFAULT_Y_TEST_FILENAME)
        if model:
            model_candidates.append(model)
        if labels:
            labels_candidates.append(labels)
        if x_test:
            x_test_candidates.append(x_test)
        if y_test:
            y_test_candidates.append(y_test)

    if not model_candidates:
        raise ArtifactError(
            f"No {DEFAULT_MODEL_FILENAME} file found in: "
            + ", ".join(str(path) for path in search_dirs)
        )
    if not labels_candidates:
        raise ArtifactError(
            f"No {DEFAULT_LABELS_FILENAME} file found in: "
            + ", ".join(str(path) for path in search_dirs)
        )

    warnings: list[str] = []
    if len(model_candidates) > 1:
        warnings.append(
            "Multiple default Keras model files were found. Using "
            f"{model_candidates[0]} for compatibility; review duplicate artefacts."
        )
    if len(labels_candidates) > 1:
        warnings.append(
            "Multiple label files were found. Using "
            f"{labels_candidates[0]} for compatibility; review duplicate artefacts."
        )

    return ArtifactBundle(
        model_path=model_candidates[0],
        labels_path=labels_candidates[0],
        x_test_path=x_test_candidates[0] if x_test_candidates else None,
        y_test_path=y_test_candidates[0] if y_test_candidates else None,
        warnings=tuple(warnings),
    )


def load_labels(path: Path | str) -> list[str]:
    """Load class labels from a NumPy label artefact."""

    labels_path = Path(path)
    if not labels_path.is_file():
        raise ArtifactError(f"Labels file does not exist: {labels_path}")

    labels = np.load(labels_path, allow_pickle=False)
    if labels.ndim != 1 or labels.size == 0:
        raise ArtifactError(f"Labels file must contain a non-empty 1D array: {labels_path}")

    return [str(label) for label in labels.tolist()]


def load_keras_model(path: Path | str) -> Any:
    """Load a Keras model from disk with a clear error if TensorFlow is unavailable."""

    model_path = Path(path)
    if not model_path.is_file():
        raise ArtifactError(f"Model file does not exist: {model_path}")

    try:
        from tensorflow.keras.models import load_model
    except ImportError as exc:
        raise ArtifactError(
            "TensorFlow is not installed. Install optional Keras support with "
            '`python -m pip install ".[keras]"` before loading local .keras model artefacts.'
        ) from exc

    return load_model(model_path)


def load_optional_array(path: Path | str | None) -> np.ndarray | None:
    """Load an optional NumPy artefact if present."""

    if path is None:
        return None
    array_path = Path(path)
    if not array_path.is_file():
        return None
    return np.load(array_path, allow_pickle=False)
