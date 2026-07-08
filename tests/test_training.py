from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from wissai.training import run_baseline_training


def _write_eeg_csv(path: Path, offset: float) -> None:
    rows = 80
    frame = pd.DataFrame(
        {
            "Timestamp": np.arange(rows),
            "TP9": np.linspace(0.0 + offset, 1.0 + offset, rows),
            "AF7": np.linspace(1.0 + offset, 2.0 + offset, rows),
            "AF8": np.linspace(2.0 + offset, 1.0 + offset, rows),
            "TP10": np.sin(np.linspace(0.0, np.pi, rows)) + offset,
        }
    )
    frame.to_csv(path, index=False)


def _write_training_config(tmp_path: Path, data_path: Path) -> Path:
    config = {
        "data": {
            "input_path": str(data_path),
            "expected_columns": ["Timestamp", "TP9", "AF7", "AF8", "TP10"],
            "eeg_channels": ["TP9", "AF7", "AF8", "TP10"],
            "label_mode": "filename",
        },
        "preprocessing": {"window_size": 20, "step_size": 20},
        "outputs": {
            "reports_dir": str(tmp_path / "reports"),
            "report_path": str(tmp_path / "reports" / "baseline.json"),
            "model_registry_path": str(tmp_path / "Models"),
            "save_model": False,
        },
        "random_seed": 7,
        "model": {"type": "logistic_regression", "test_size": 0.5},
    }
    config_path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    return config_path


def test_training_skips_public_sample_with_no_inferred_label(tmp_path: Path) -> None:
    config_path = _write_training_config(tmp_path, Path("Data") / "sample")

    report = run_baseline_training(config_path)

    assert report["status"] == "skipped"
    assert "Could not infer a label" in report["reason"]


def test_training_runs_on_temporary_multiclass_csvs(tmp_path: Path) -> None:
    data_path = tmp_path / "data"
    data_path.mkdir()
    _write_eeg_csv(data_path / "subject_go_trial.csv", offset=0.0)
    _write_eeg_csv(data_path / "subject_stop_trial.csv", offset=5.0)
    config_path = _write_training_config(tmp_path, data_path)

    report = run_baseline_training(config_path)

    assert report["status"] == "trained"
    assert report["model_metadata"]["n_train_windows"] > 0
    assert (tmp_path / "reports" / "baseline.json").exists()


def test_training_skips_grouped_cv_when_recordings_per_class_are_insufficient(
    tmp_path: Path,
) -> None:
    data_path = tmp_path / "data"
    data_path.mkdir()
    _write_eeg_csv(data_path / "subject_go_trial.csv", offset=0.0)
    _write_eeg_csv(data_path / "subject_stop_trial.csv", offset=5.0)
    config_path = _write_training_config(tmp_path, data_path)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["model"]["split_strategy"] = "class_balanced_recording_cv"
    config["model"]["n_splits"] = 2
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")

    report = run_baseline_training(config_path)

    assert report["status"] == "skipped"
    assert "recordings per label" in report["reason"]
