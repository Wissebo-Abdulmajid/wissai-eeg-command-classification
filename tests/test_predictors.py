from __future__ import annotations

import numpy as np
import pytest

from wissai.config import KNOWN_DATASET_LABELS
from wissai.predictors import (
    DemoPredictor,
    PredictionResult,
    SklearnPredictor,
    apply_confidence_policy,
)


class FakeProbabilityModel:
    def __init__(self, probabilities: np.ndarray) -> None:
        self.probabilities = probabilities

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        return np.repeat(self.probabilities, len(features), axis=0)


def test_demo_predictor_is_deterministic_and_public_demo() -> None:
    features = np.arange(56, dtype=np.float32).reshape(2, 28)
    predictor = DemoPredictor()

    first = predictor.predict_features(features)
    second = predictor.predict_features(features)

    assert predictor.is_demo is True
    assert first == second


def test_demo_predictor_probabilities_sum_to_one_and_labels_are_valid() -> None:
    result = DemoPredictor().predict_features(np.ones((1, 28), dtype=np.float32))[0]

    assert result.label in KNOWN_DATASET_LABELS
    assert sum(result.probabilities.values()) == pytest.approx(1.0)
    assert set(result.probabilities) == set(KNOWN_DATASET_LABELS)


def test_confidence_policy_accepts_and_rejects() -> None:
    result = PredictionResult(
        label="go",
        confidence=0.6,
        probabilities={"go": 0.6, "stop": 0.4},
        accepted=True,
    )

    assert apply_confidence_policy(result, 0.5).accepted is True
    rejected = apply_confidence_policy(result, 0.9)
    assert rejected.accepted is False
    assert rejected.reason == "below_threshold"


def test_sklearn_predictor_wraps_probability_model() -> None:
    model = FakeProbabilityModel(np.asarray([[0.2, 0.8]], dtype=np.float32))
    predictor = SklearnPredictor(model, labels=["go", "stop"])

    result = predictor.predict_features(np.ones((3, 4), dtype=np.float32))[0]

    assert result.label == "stop"
    assert result.confidence == pytest.approx(0.8)
    assert result.probabilities == {"go": pytest.approx(0.2), "stop": pytest.approx(0.8)}


def test_sklearn_predictor_errors_on_probability_label_mismatch() -> None:
    model = FakeProbabilityModel(np.asarray([[0.2, 0.3, 0.5]], dtype=np.float32))
    predictor = SklearnPredictor(model, labels=["go", "stop"])

    with pytest.raises(ValueError, match="probabilities"):
        predictor.predict_features(np.ones((1, 4), dtype=np.float32))


def test_sklearn_predictor_requires_predict_proba() -> None:
    with pytest.raises(ValueError, match="predict_proba"):
        SklearnPredictor(object(), labels=["go"])
