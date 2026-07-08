"""Lightweight baseline training pipeline for WissAI EEG CSV data."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from wissai.config_loader import load_config
from wissai.data_inventory import infer_label_from_filename, scan_eeg_csv_folder
from wissai.data_schema import validate_eeg_dataframe
from wissai.preprocessing import create_windows
from wissai.reporting import build_metrics_report, class_distribution, write_json_report


class TrainingDataError(ValueError):
    """Raised when the available data cannot support baseline training."""


def _labels_for_file(df: pd.DataFrame, csv_path: Path, config: dict[str, Any]) -> list[str]:
    label_mode = config["data"]["label_mode"]
    if label_mode == "column":
        label_column = config["data"]["label_column"]
        if label_column not in df.columns:
            raise TrainingDataError(f"Label column '{label_column}' is missing from {csv_path}.")
        labels = df[label_column].dropna().astype(str).unique().tolist()
        if len(labels) != 1:
            raise TrainingDataError(
                f"Expected one label per CSV for baseline window labels in {csv_path}; "
                f"found {len(labels)}."
            )
        return labels

    label = infer_label_from_filename(csv_path)
    if label is None:
        raise TrainingDataError(
            f"Could not infer a label from filename '{csv_path.name}'. "
            "Use filenames containing known labels or configure data.label_mode='column'."
        )
    return [label]


def load_windowed_dataset(config: dict[str, Any]) -> tuple[np.ndarray, list[str]]:
    """Load CSV files, validate schema, create windows, and align labels."""

    input_path = config["data"].get("input_path")
    if not input_path:
        raise TrainingDataError("data.input_path is required for training.")

    files = scan_eeg_csv_folder(input_path)
    if not files:
        raise TrainingDataError(f"No CSV files found under {input_path}.")

    all_windows: list[np.ndarray] = []
    all_labels: list[str] = []
    window_size = int(config["preprocessing"]["window_size"])
    step_size = int(config["preprocessing"]["step_size"])

    for csv_path in files:
        df = pd.read_csv(csv_path)
        is_valid, errors = validate_eeg_dataframe(df)
        if not is_valid:
            raise TrainingDataError(f"{csv_path} failed EEG schema validation: {'; '.join(errors)}")
        labels = _labels_for_file(df, csv_path, config)
        windows = create_windows(df, window_size=window_size, step=step_size)
        if len(windows) == 0:
            continue
        all_windows.append(windows)
        all_labels.extend([labels[0]] * len(windows))

    if not all_windows:
        raise TrainingDataError("No full EEG windows could be created from the supplied CSV files.")

    return np.concatenate(all_windows, axis=0), all_labels


def _build_classifier(config: dict[str, Any]) -> Pipeline:
    model_type = config.get("model", {}).get("type", "logistic_regression")
    seed = int(config["random_seed"])
    if model_type == "random_forest":
        classifier = RandomForestClassifier(n_estimators=50, random_state=seed)
        return Pipeline([("classifier", classifier)])
    if model_type != "logistic_regression":
        raise TrainingDataError(f"Unsupported baseline model type: {model_type}")
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000, random_state=seed)),
        ]
    )


def _config_summary(config: dict[str, Any]) -> dict[str, Any]:
    return {
        "data": {
            "input_path": config["data"].get("input_path"),
            "label_mode": config["data"]["label_mode"],
        },
        "preprocessing": config["preprocessing"],
        "model": config.get("model", {"type": "logistic_regression"}),
        "random_seed": config["random_seed"],
        "outputs": {
            "report_path": config["outputs"]["report_path"],
            "save_model": config["outputs"]["save_model"],
        },
    }


def _insufficient_data_report(config: dict[str, Any], reason: str, labels: list[str] | None = None):
    report = {
        "status": "skipped",
        "reason": reason,
        "class_distribution": class_distribution(labels or []),
        "training_config": _config_summary(config),
    }
    write_json_report(report, config["outputs"]["report_path"])
    return report


def run_baseline_training(config_path: str | Path) -> dict[str, Any]:
    """Run a public-safe baseline training pipeline and write a JSON report."""

    config = load_config(config_path)
    try:
        windows, labels = load_windowed_dataset(config)
    except TrainingDataError as exc:
        return _insufficient_data_report(config, str(exc))

    unique_labels = sorted(set(labels))
    if len(unique_labels) < 2:
        return _insufficient_data_report(
            config,
            "At least two labels/classes are required for supervised baseline training.",
            labels,
        )
    label_counts = class_distribution(labels)
    if any(count < 2 for count in label_counts.values()):
        return _insufficient_data_report(
            config,
            "Each class needs at least two windows so a train/test split can include all labels.",
            labels,
        )

    features = windows.reshape((len(windows), -1))
    test_size = float(config.get("model", {}).get("test_size", 0.3))
    try:
        x_train, x_test, y_train, y_test = train_test_split(
            features,
            labels,
            test_size=test_size,
            random_state=int(config["random_seed"]),
            stratify=labels,
        )
    except ValueError as exc:
        return _insufficient_data_report(
            config, f"Could not create train/test split: {exc}", labels
        )

    classifier = _build_classifier(config)
    classifier.fit(x_train, y_train)
    y_pred = classifier.predict(x_test).tolist()
    report = build_metrics_report(
        y_true=list(y_test),
        y_pred=y_pred,
        labels=unique_labels,
        model_metadata={
            "model_type": config.get("model", {}).get("type", "logistic_regression"),
            "n_train_windows": int(len(x_train)),
            "n_test_windows": int(len(x_test)),
            "model_saved": False,
        },
        config_summary=_config_summary(config),
    )
    write_json_report(report, config["outputs"]["report_path"])
    return report
