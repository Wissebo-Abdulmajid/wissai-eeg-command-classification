"""Evaluation helpers for saved WissAI demo artefacts."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix


def one_hot_to_indices(y: np.ndarray) -> np.ndarray:
    """Convert one-hot labels to class indices, or pass through 1D indices."""

    labels = np.asarray(y)
    if labels.ndim == 1:
        return labels.astype(int)
    if labels.ndim == 2:
        return np.argmax(labels, axis=1)
    raise ValueError("labels must be a 1D index array or 2D one-hot array.")


def confusion_matrix_dataframe(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    labels: list[str],
) -> pd.DataFrame:
    """Return a labelled confusion matrix dataframe."""

    class_indices = list(range(len(labels)))
    matrix = confusion_matrix(
        one_hot_to_indices(y_true),
        one_hot_to_indices(y_pred),
        labels=class_indices,
    )
    return pd.DataFrame(matrix, index=labels, columns=labels)


def classification_report_dataframe(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    labels: list[str],
) -> pd.DataFrame:
    """Return a sklearn classification report as a dataframe."""

    report = classification_report(
        one_hot_to_indices(y_true),
        one_hot_to_indices(y_pred),
        labels=list(range(len(labels))),
        target_names=labels,
        output_dict=True,
        zero_division=0,
    )
    return pd.DataFrame(report).transpose()
