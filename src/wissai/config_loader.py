"""YAML configuration loading and validation for WissAI pipelines."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

REQUIRED_CONFIG_PATHS: tuple[tuple[str, ...], ...] = (
    ("data", "expected_columns"),
    ("data", "eeg_channels"),
    ("data", "label_mode"),
    ("preprocessing", "window_size"),
    ("preprocessing", "step_size"),
    ("outputs", "reports_dir"),
    ("outputs", "report_path"),
    ("outputs", "model_registry_path"),
    ("outputs", "save_model"),
    ("random_seed",),
)


class ConfigError(ValueError):
    """Raised when a pipeline configuration is missing or invalid."""


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(f"Configuration file does not exist: {path}")
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
    except yaml.YAMLError as exc:
        raise ConfigError(f"Configuration file is not valid YAML: {path}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"Configuration root must be a mapping: {path}")
    return data


def _get_nested(config: dict[str, Any], path: tuple[str, ...]) -> Any:
    current: Any = config
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def validate_config(config: dict[str, Any]) -> None:
    """Validate required config keys and simple value constraints."""

    missing = [
        ".".join(path) for path in REQUIRED_CONFIG_PATHS if _get_nested(config, path) is None
    ]
    if missing:
        raise ConfigError(f"Configuration is missing required key(s): {', '.join(missing)}")

    expected_columns = config["data"]["expected_columns"]
    eeg_channels = config["data"]["eeg_channels"]
    if not isinstance(expected_columns, list) or not all(
        isinstance(col, str) for col in expected_columns
    ):
        raise ConfigError("data.expected_columns must be a list of column names.")
    if not isinstance(eeg_channels, list) or not all(isinstance(col, str) for col in eeg_channels):
        raise ConfigError("data.eeg_channels must be a list of channel names.")
    missing_channels = [channel for channel in eeg_channels if channel not in expected_columns]
    if missing_channels:
        raise ConfigError(
            "data.eeg_channels must be included in data.expected_columns. "
            f"Missing: {', '.join(missing_channels)}"
        )

    label_mode = config["data"]["label_mode"]
    if label_mode not in {"filename", "column"}:
        raise ConfigError("data.label_mode must be either 'filename' or 'column'.")
    if label_mode == "column" and not config["data"].get("label_column"):
        raise ConfigError("data.label_column is required when data.label_mode is 'column'.")

    for key in ("window_size", "step_size"):
        value = config["preprocessing"][key]
        if not isinstance(value, int) or value <= 0:
            raise ConfigError(f"preprocessing.{key} must be a positive integer.")

    if not isinstance(config["random_seed"], int):
        raise ConfigError("random_seed must be an integer.")
    if not isinstance(config["outputs"]["save_model"], bool):
        raise ConfigError("outputs.save_model must be true or false.")


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML config, optionally merging an ``inherits`` base config."""

    config_path = Path(path)
    config = _read_yaml(config_path)
    inherits = config.pop("inherits", None)
    if inherits:
        base_path = (config_path.parent / str(inherits)).resolve()
        base_config = load_config(base_path)
        config = _deep_merge(base_config, config)

    validate_config(config)
    return config
