from __future__ import annotations

import numpy as np
import pytest

from wissai.evaluation import classification_report_dataframe, confusion_matrix_dataframe


def test_confusion_matrix_dataframe_shape() -> None:
    labels = ["go", "no", "stop", "yes"]
    y_true = np.array([0, 1, 2, 3])
    y_pred = np.array([0, 1, 1, 3])

    matrix = confusion_matrix_dataframe(y_true, y_pred, labels)

    assert matrix.shape == (4, 4)


def test_classification_report_returns_dataframe() -> None:
    labels = ["go", "no"]
    y_true = np.array([0, 1, 1])
    y_pred = np.array([0, 0, 1])

    report = classification_report_dataframe(y_true, y_pred, labels)

    assert "precision" in report.columns
    assert "go" in report.index
    assert "no" in report.index


def test_label_order_is_respected() -> None:
    labels = ["yes", "no"]
    y_true = np.array([0, 1])
    y_pred = np.array([1, 1])

    matrix = confusion_matrix_dataframe(y_true, y_pred, labels)

    assert list(matrix.index) == labels
    assert list(matrix.columns) == labels


def test_mismatched_lengths_raise_clear_error() -> None:
    labels = ["go", "no"]
    y_true = np.array([0, 1, 1])
    y_pred = np.array([0, 1])

    with pytest.raises(ValueError, match="inconsistent"):
        confusion_matrix_dataframe(y_true, y_pred, labels)
