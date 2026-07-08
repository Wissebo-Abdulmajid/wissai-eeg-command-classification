"""JSON reporting helpers for training and evaluation pipelines."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


def class_distribution(labels: list[str]) -> dict[str, int]:
    """Return class counts with stable string keys."""

    distribution: dict[str, int] = {}
    for label in labels:
        distribution[label] = distribution.get(label, 0) + 1
    return dict(sorted(distribution.items()))


def build_metrics_report(
    *,
    y_true: list[str],
    y_pred: list[str],
    labels: list[str],
    model_metadata: dict[str, Any],
    config_summary: dict[str, Any],
    evaluation_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a serialisable metrics report without inventing unavailable results."""

    ordered_labels = sorted(set(labels))
    matrix = confusion_matrix(y_true, y_pred, labels=ordered_labels)
    report = {
        "status": "trained",
        "metrics": {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "classification_report": classification_report(
                y_true,
                y_pred,
                labels=ordered_labels,
                output_dict=True,
                zero_division=0,
            ),
        },
        "class_distribution": class_distribution(y_true),
        "confusion_matrix": {
            "labels": ordered_labels,
            "matrix": matrix.astype(int).tolist(),
        },
        "model_metadata": model_metadata,
        "training_config": config_summary,
    }
    if evaluation_metadata is not None:
        report["evaluation"] = evaluation_metadata
    return report


def write_json_report(report: dict[str, Any], output_path: str | Path) -> None:
    """Write a JSON report with a trailing newline."""

    report_path = Path(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
