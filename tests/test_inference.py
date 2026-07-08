from __future__ import annotations

import numpy as np
import pytest

from wissai.inference import predict_windows


def _windows(count: int = 3) -> np.ndarray:
    return np.ones((count, 40, 4), dtype=np.float32)


def test_predict_windows_returns_one_prediction_per_window(dummy_model, dummy_labels) -> None:
    predictions = predict_windows(dummy_model, _windows(3), dummy_labels)

    assert len(predictions) == 3


def test_prediction_structure(dummy_model, dummy_labels) -> None:
    prediction = predict_windows(dummy_model, _windows(1), dummy_labels)[0]

    assert set(prediction) == {"predicted_label", "confidence", "probabilities"}
    assert isinstance(prediction["probabilities"], dict)


def test_confidence_is_between_zero_and_one(dummy_model, dummy_labels) -> None:
    prediction = predict_windows(dummy_model, _windows(1), dummy_labels)[0]

    assert 0.0 <= prediction["confidence"] <= 1.0


def test_predicted_label_is_known(dummy_model, dummy_labels) -> None:
    prediction = predict_windows(dummy_model, _windows(1), dummy_labels)[0]

    assert prediction["predicted_label"] in dummy_labels


def test_mismatched_label_count_raises(dummy_model, dummy_labels) -> None:
    model = dummy_model.__class__(output_width=3)

    with pytest.raises(ValueError, match="probabilities"):
        predict_windows(model, _windows(1), dummy_labels)


def test_bad_input_shape_raises(dummy_model, dummy_labels) -> None:
    with pytest.raises(ValueError, match="3D"):
        predict_windows(dummy_model, np.ones((40, 4), dtype=np.float32), dummy_labels)


def test_empty_windows_are_handled(dummy_model, dummy_labels) -> None:
    predictions = predict_windows(dummy_model, np.empty((0, 40, 4), dtype=np.float32), dummy_labels)

    assert predictions == []
