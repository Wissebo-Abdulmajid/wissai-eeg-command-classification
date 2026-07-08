from __future__ import annotations

import json
from pathlib import Path

from wissai.reporting import build_metrics_report, class_distribution, write_json_report


def test_class_distribution_counts_labels() -> None:
    assert class_distribution(["go", "stop", "go"]) == {"go": 2, "stop": 1}


def test_build_metrics_report_contains_confusion_matrix() -> None:
    report = build_metrics_report(
        y_true=["go", "go", "stop"],
        y_pred=["go", "stop", "stop"],
        labels=["go", "stop"],
        model_metadata={"model_type": "test"},
        config_summary={"experiment": "unit"},
    )

    assert report["status"] == "trained"
    assert report["confusion_matrix"]["labels"] == ["go", "stop"]
    assert report["metrics"]["accuracy"] == 2 / 3


def test_build_metrics_report_can_include_grouped_cv_metadata() -> None:
    report = build_metrics_report(
        y_true=["go", "stop"],
        y_pred=["go", "go"],
        labels=["go", "stop"],
        model_metadata={"model_type": "test"},
        config_summary={"experiment": "unit"},
        evaluation_metadata={
            "split_strategy": "recording_level_cv",
            "n_splits": 2,
            "folds": [{"fold": 0, "n_test_recordings": 1}],
        },
    )

    assert report["evaluation"]["split_strategy"] == "recording_level_cv"
    assert report["evaluation"]["folds"][0]["n_test_recordings"] == 1


def test_write_json_report(tmp_path: Path) -> None:
    output_path = tmp_path / "report.json"

    write_json_report({"status": "ok"}, output_path)

    assert json.loads(output_path.read_text(encoding="utf-8"))["status"] == "ok"
