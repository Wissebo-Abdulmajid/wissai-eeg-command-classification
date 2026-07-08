"""Lightweight baseline training pipeline for WissAI EEG CSV data."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from wissai.config_loader import load_config
from wissai.data_inventory import infer_label_from_filename, scan_eeg_csv_folder
from wissai.data_schema import validate_eeg_dataframe
from wissai.preprocessing import create_windows
from wissai.reporting import build_metrics_report, class_distribution, write_json_report
from wissai.splitting import (
    SplitError,
    build_class_balanced_recording_folds,
    build_recording_level_folds,
    infer_recording_id,
)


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


def load_windowed_dataset_with_metadata(
    config: dict[str, Any],
) -> tuple[np.ndarray, list[str], list[dict[str, Any]]]:
    """Load CSV files, validate schema, create windows, and align labels/metadata."""

    input_path = config["data"].get("input_path")
    if not input_path:
        raise TrainingDataError("data.input_path is required for training.")

    files = scan_eeg_csv_folder(input_path)
    if not files:
        raise TrainingDataError(f"No CSV files found under {input_path}.")

    all_windows: list[np.ndarray] = []
    all_labels: list[str] = []
    all_metadata: list[dict[str, Any]] = []
    window_size = int(config["preprocessing"]["window_size"])
    step_size = int(config["preprocessing"]["step_size"])
    window_index = 0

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
        recording_id = infer_recording_id(csv_path)
        for recording_window_index in range(len(windows)):
            all_metadata.append(
                {
                    "window_index": window_index,
                    "recording_id": recording_id,
                    "label": labels[0],
                    "recording_window_index": recording_window_index,
                }
            )
            window_index += 1

    if not all_windows:
        raise TrainingDataError("No full EEG windows could be created from the supplied CSV files.")

    return np.concatenate(all_windows, axis=0), all_labels, all_metadata


def load_windowed_dataset(config: dict[str, Any]) -> tuple[np.ndarray, list[str]]:
    """Load CSV files, validate schema, create windows, and align labels."""

    windows, labels, _metadata = load_windowed_dataset_with_metadata(config)
    return windows, labels


def _build_classifier(config: dict[str, Any]) -> Pipeline:
    model_type = config.get("model", {}).get("type", "logistic_regression")
    seed = int(config["random_seed"])
    if model_type == "random_forest":
        classifier = RandomForestClassifier(n_estimators=50, random_state=seed)
        return Pipeline([("classifier", classifier)])
    if model_type == "svm_rbf":
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("classifier", SVC(kernel="rbf", random_state=seed)),
            ]
        )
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
        "evaluation": {
            "split_strategy": _split_strategy(config),
            "n_splits": _n_splits(config),
        },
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


def _split_strategy(config: dict[str, Any]) -> str:
    return str(
        config.get("split_strategy")
        or config.get("evaluation", {}).get("split_strategy")
        or config.get("model", {}).get("split_strategy", "window_train_test")
    )


def _n_splits(config: dict[str, Any]) -> int:
    return int(
        config.get("n_splits")
        or config.get("evaluation", {}).get("n_splits")
        or config.get("model", {}).get("n_splits", 5)
    )


def _feature_set(config: dict[str, Any]) -> str:
    return str(
        config.get("features", {}).get("type")
        or config.get("feature_set")
        or config.get("model", {}).get("feature_set", "flattened_windows")
    )


def _extract_features(windows: np.ndarray, config: dict[str, Any]) -> np.ndarray:
    feature_set = _feature_set(config)
    if feature_set == "flattened_windows":
        return windows.reshape((len(windows), -1))
    if feature_set != "channel_stats_28":
        raise TrainingDataError(f"Unsupported feature set: {feature_set}")

    stats = [
        np.mean(windows, axis=1),
        np.std(windows, axis=1),
        np.min(windows, axis=1),
        np.max(windows, axis=1),
        np.median(windows, axis=1),
        np.quantile(windows, 0.25, axis=1),
        np.quantile(windows, 0.75, axis=1),
    ]
    return np.concatenate(stats, axis=1).astype(np.float32)


def _build_cv_folds(
    metadata: list[dict[str, Any]],
    *,
    split_strategy: str,
    n_splits: int,
    random_seed: int,
) -> list[dict[str, Any]]:
    if split_strategy == "recording_level_cv":
        return build_recording_level_folds(
            metadata,
            n_splits=n_splits,
            random_seed=random_seed,
        )
    if split_strategy == "class_balanced_recording_cv":
        return build_class_balanced_recording_folds(
            metadata,
            n_splits=n_splits,
            random_seed=random_seed,
        )
    raise TrainingDataError(f"Unsupported split strategy: {split_strategy}")


def _fold_label_distribution(indices: list[int], labels: list[str]) -> dict[str, int]:
    return class_distribution([labels[index] for index in indices])


def _run_recording_cv(
    *,
    features: np.ndarray,
    labels: list[str],
    metadata: list[dict[str, Any]],
    config: dict[str, Any],
    unique_labels: list[str],
) -> dict[str, Any]:
    split_strategy = _split_strategy(config)
    n_splits = _n_splits(config)
    try:
        folds = _build_cv_folds(
            metadata,
            split_strategy=split_strategy,
            n_splits=n_splits,
            random_seed=int(config["random_seed"]),
        )
    except SplitError as exc:
        return _insufficient_data_report(config, str(exc), labels)

    classifier_template = _build_classifier(config)
    y_true_all: list[str] = []
    y_pred_all: list[str] = []
    fold_summaries: list[dict[str, Any]] = []
    for fold in folds:
        train_indices = fold["train_indices"]
        test_indices = fold["test_indices"]
        classifier = clone(classifier_template)
        classifier.fit(features[train_indices], [labels[index] for index in train_indices])
        fold_predictions = classifier.predict(features[test_indices]).tolist()
        fold_truth = [labels[index] for index in test_indices]
        y_true_all.extend(fold_truth)
        y_pred_all.extend(fold_predictions)
        fold_summaries.append(
            {
                "fold": fold["fold"],
                "n_train_windows": len(train_indices),
                "n_test_windows": len(test_indices),
                "n_train_recordings": len(fold["train_recording_ids"]),
                "n_test_recordings": len(fold["test_recording_ids"]),
                "test_class_distribution": _fold_label_distribution(test_indices, labels),
            }
        )

    recording_ids = {row["recording_id"] for row in metadata}
    report = build_metrics_report(
        y_true=y_true_all,
        y_pred=y_pred_all,
        labels=unique_labels,
        model_metadata={
            "model_type": config.get("model", {}).get("type", "logistic_regression"),
            "feature_set": _feature_set(config),
            "split_strategy": split_strategy,
            "n_splits": n_splits,
            "n_windows": int(len(features)),
            "n_recordings": len(recording_ids),
            "model_saved": False,
        },
        config_summary=_config_summary(config),
        evaluation_metadata={
            "split_strategy": split_strategy,
            "n_splits": n_splits,
            "random_seed": int(config["random_seed"]),
            "folds": fold_summaries,
            "leakage_guard": "recording_id is exclusive to train or test within each fold",
        },
    )
    write_json_report(report, config["outputs"]["report_path"])
    return report


def run_baseline_training(config_path: str | Path) -> dict[str, Any]:
    """Run a public-safe baseline training pipeline and write a JSON report."""

    config = load_config(config_path)
    try:
        windows, labels, metadata = load_windowed_dataset_with_metadata(config)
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

    try:
        features = _extract_features(windows, config)
    except TrainingDataError as exc:
        return _insufficient_data_report(config, str(exc), labels)

    split_strategy = _split_strategy(config)
    if split_strategy in {"recording_level_cv", "class_balanced_recording_cv"}:
        return _run_recording_cv(
            features=features,
            labels=labels,
            metadata=metadata,
            config=config,
            unique_labels=unique_labels,
        )
    if split_strategy != "window_train_test":
        return _insufficient_data_report(
            config,
            f"Unsupported split strategy: {split_strategy}",
            labels,
        )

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
            "feature_set": _feature_set(config),
            "split_strategy": split_strategy,
            "n_train_windows": int(len(x_train)),
            "n_test_windows": int(len(x_test)),
            "model_saved": False,
        },
        config_summary=_config_summary(config),
    )
    write_json_report(report, config["outputs"]["report_path"])
    return report
