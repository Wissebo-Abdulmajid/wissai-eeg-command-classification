"""Predictor interfaces for replay-mode inference sessions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from wissai.config import KNOWN_DATASET_LABELS


@dataclass(frozen=True)
class PredictionResult:
    """One predictor result after optional confidence-policy handling."""

    label: str
    confidence: float
    probabilities: dict[str, float]
    accepted: bool
    reason: str | None = None


class BasePredictor(ABC):
    """Interface for predictors that consume extracted EEG feature matrices."""

    is_demo = False

    @property
    @abstractmethod
    def labels(self) -> tuple[str, ...]:
        """Ordered labels corresponding to probability columns."""

    @abstractmethod
    def predict_features(self, features: np.ndarray) -> list[PredictionResult]:
        """Predict one result per row in a 2D feature matrix."""


def _validate_feature_matrix(features: np.ndarray) -> np.ndarray:
    values = np.asarray(features, dtype=np.float32)
    if values.ndim != 2:
        raise ValueError("features must be a 2D array shaped as (n_samples, n_features).")
    if not np.isfinite(values).all():
        raise ValueError("features must contain only finite numeric values.")
    return values


def _normalise_probabilities(raw_probabilities: np.ndarray, labels: tuple[str, ...]) -> np.ndarray:
    probabilities = np.asarray(raw_probabilities, dtype=np.float64)
    if probabilities.ndim != 2:
        raise ValueError("predictor probabilities must be a 2D array.")
    if probabilities.shape[1] != len(labels):
        raise ValueError(
            f"predictor returned {probabilities.shape[1]} probabilities but "
            f"{len(labels)} labels exist."
        )
    if not np.isfinite(probabilities).all():
        raise ValueError("predictor probabilities must be finite.")
    if (probabilities < 0).any():
        raise ValueError("predictor probabilities must be non-negative.")

    row_sums = probabilities.sum(axis=1, keepdims=True)
    if (row_sums <= 0).any():
        raise ValueError("predictor probability rows must sum to a positive value.")
    return probabilities / row_sums


def _results_from_probabilities(
    probabilities: np.ndarray,
    labels: tuple[str, ...],
) -> list[PredictionResult]:
    results: list[PredictionResult] = []
    for row in probabilities:
        index = int(np.argmax(row))
        probability_map = {
            label: float(row[label_index]) for label_index, label in enumerate(labels)
        }
        results.append(
            PredictionResult(
                label=labels[index],
                confidence=float(row[index]),
                probabilities=probability_map,
                accepted=True,
                reason=None,
            )
        )
    return results


class DemoPredictor(BasePredictor):
    """Deterministic public-safe replay predictor.

    This predictor is for demo/replay mode only. It is not trained on private EEG
    data and must not be presented as production model output.
    """

    is_demo = True

    def __init__(self, labels: tuple[str, ...] | list[str] | None = None) -> None:
        self._labels = tuple(labels or KNOWN_DATASET_LABELS)
        if not self._labels:
            raise ValueError("labels must not be empty.")

    @property
    def labels(self) -> tuple[str, ...]:
        return self._labels

    def predict_features(self, features: np.ndarray) -> list[PredictionResult]:
        values = _validate_feature_matrix(features)
        if values.shape[0] == 0:
            return []

        weights = np.linspace(0.5, 1.5, values.shape[1], dtype=np.float64)
        projection = values.astype(np.float64) @ weights
        offsets = np.arange(1, len(self.labels) + 1, dtype=np.float64)
        scores = np.abs(np.sin(projection[:, None] * offsets + offsets * 0.37)) + 0.01
        dominant_indices = np.floor(np.abs(projection) * 1000).astype(np.int64) % len(self.labels)
        scores[np.arange(values.shape[0]), dominant_indices] += 8.0
        probabilities = _normalise_probabilities(scores, self.labels)
        return _results_from_probabilities(probabilities, self.labels)


class SklearnPredictor(BasePredictor):
    """Wrapper for fitted sklearn-style models with `predict_proba`.

    This class accepts an already constructed model object. It does not discover,
    load, or bundle private model artefacts.
    """

    def __init__(self, model: Any, labels: tuple[str, ...] | list[str]) -> None:
        self.model = model
        self._labels = tuple(labels)
        if not self._labels:
            raise ValueError("labels must not be empty.")
        if not hasattr(model, "predict_proba"):
            raise ValueError("SklearnPredictor requires a model with predict_proba.")

    @property
    def labels(self) -> tuple[str, ...]:
        return self._labels

    def predict_features(self, features: np.ndarray) -> list[PredictionResult]:
        values = _validate_feature_matrix(features)
        if values.shape[0] == 0:
            return []
        probabilities = _normalise_probabilities(self.model.predict_proba(values), self.labels)
        if probabilities.shape[0] != values.shape[0]:
            raise ValueError("predictor output row count does not match input features.")
        return _results_from_probabilities(probabilities, self.labels)


def apply_confidence_policy(result: PredictionResult, threshold: float) -> PredictionResult:
    """Apply a simple confidence threshold to one prediction result."""

    threshold_value = float(threshold)
    if not 0.0 <= threshold_value <= 1.0:
        raise ValueError("threshold must be between 0 and 1.")
    if result.confidence >= threshold_value:
        return replace(result, accepted=True, reason=None)
    return replace(result, accepted=False, reason="below_threshold")
