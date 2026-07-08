from __future__ import annotations

from pathlib import Path

import pytest

from wissai.config_loader import ConfigError, load_config, validate_config


def test_load_default_config() -> None:
    config = load_config(Path("configs") / "default.yaml")

    assert config["preprocessing"]["window_size"] == 40
    assert config["outputs"]["save_model"] is False


def test_load_experiment_config_inherits_default() -> None:
    config = load_config(Path("configs") / "experiments" / "baseline_synthetic.yaml")

    assert config["data"]["input_path"] == "Data/sample"
    assert config["data"]["expected_columns"][0] == "Timestamp"


def test_validate_config_reports_missing_key() -> None:
    with pytest.raises(ConfigError, match="preprocessing.window_size"):
        validate_config(
            {
                "data": {
                    "expected_columns": ["Timestamp", "TP9"],
                    "eeg_channels": ["TP9"],
                    "label_mode": "filename",
                },
                "preprocessing": {"step_size": 20},
                "outputs": {
                    "reports_dir": "reports",
                    "report_path": "reports/report.json",
                    "model_registry_path": "Models",
                    "save_model": False,
                },
                "random_seed": 42,
            }
        )
