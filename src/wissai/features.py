"""Deterministic feature extraction utilities for EEG windows.

Feature extraction must match the feature set expected by a trained model. The
public replay pipeline uses these functions only with synthetic/demo data unless
an approved model is supplied through a predictor interface.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np

from wissai.config import EEG_CHANNELS

CHANNEL_STATS: tuple[str, ...] = ("mean", "std", "min", "max", "median", "q25", "q75")
EXTENDED_STATS: tuple[str, ...] = (*CHANNEL_STATS, "range", "abs_mean")
SUPPORTED_FEATURE_SETS: tuple[str, ...] = (
    "channel_stats_28",
    "extended_stats",
    "flattened_window",
    "flattened_windows",
)


def _channel_names(channel_names: Sequence[str] | None, n_channels: int) -> tuple[str, ...]:
    names = tuple(channel_names or EEG_CHANNELS)
    if len(names) != n_channels:
        raise ValueError(
            f"Expected {n_channels} channel name(s), received {len(names)} channel name(s)."
        )
    return names


def _validate_window(window: np.ndarray, channel_names: Sequence[str] | None = None) -> np.ndarray:
    values = np.asarray(window, dtype=np.float32)
    if values.ndim != 2:
        raise ValueError("window must be a 2D array shaped as (window_size, n_channels).")
    if values.shape[0] == 0:
        raise ValueError("window_size must be positive.")
    if values.shape[1] != len(_channel_names(channel_names, values.shape[1])):
        raise ValueError("window channel count does not match channel_names.")
    if not np.isfinite(values).all():
        raise ValueError("window must contain only finite numeric values.")
    return values


def _validate_windows(windows: np.ndarray) -> np.ndarray:
    values = np.asarray(windows, dtype=np.float32)
    if values.ndim != 3:
        raise ValueError(
            "windows must be a 3D array shaped as (n_windows, window_size, n_channels)."
        )
    if values.shape[1] <= 0 or values.shape[2] <= 0:
        raise ValueError("windows must have positive window_size and channel dimensions.")
    if not np.isfinite(values).all():
        raise ValueError("windows must contain only finite numeric values.")
    return values


def extract_channel_stats(
    window: np.ndarray,
    channel_names: Sequence[str] | None = None,
) -> dict[str, float]:
    """Extract mean/std/min/max/median/q25/q75 per channel from one EEG window.

    The key order is deterministic and stat-major, matching the public baseline
    training direction: all channel means first, then standard deviations, and
    so on. A model trained on a different feature order must use its matching
    extraction function.
    """

    values = _validate_window(window, channel_names)
    names = _channel_names(channel_names, values.shape[1])
    arrays = {
        "mean": np.mean(values, axis=0),
        "std": np.std(values, axis=0),
        "min": np.min(values, axis=0),
        "max": np.max(values, axis=0),
        "median": np.median(values, axis=0),
        "q25": np.quantile(values, 0.25, axis=0),
        "q75": np.quantile(values, 0.75, axis=0),
    }
    return {
        f"{stat}_{channel}": float(arrays[stat][channel_index])
        for stat in CHANNEL_STATS
        for channel_index, channel in enumerate(names)
    }


def extract_extended_stats(
    window: np.ndarray,
    channel_names: Sequence[str] | None = None,
) -> dict[str, float]:
    """Extract channel statistics plus simple deterministic range/abs-mean values.

    This feature set is public-safe and dependency-light, but it still must be
    matched exactly by any trained model that consumes it.
    """

    values = _validate_window(window, channel_names)
    names = _channel_names(channel_names, values.shape[1])
    features = extract_channel_stats(values, names)
    arrays = {
        "range": np.max(values, axis=0) - np.min(values, axis=0),
        "abs_mean": np.mean(np.abs(values), axis=0),
    }
    for stat in ("range", "abs_mean"):
        for channel_index, channel in enumerate(names):
            features[f"{stat}_{channel}"] = float(arrays[stat][channel_index])
    return features


def features_to_vector(features: Mapping[str, float]) -> np.ndarray:
    """Convert an ordered feature mapping to a finite numeric vector."""

    values = np.asarray(list(features.values()), dtype=np.float32)
    if values.ndim != 1:
        raise ValueError("features must convert to a 1D numeric vector.")
    if not np.isfinite(values).all():
        raise ValueError("features must contain only finite numeric values.")
    return values


def extract_features_for_windows(
    windows: np.ndarray,
    feature_set: str = "channel_stats_28",
) -> np.ndarray:
    """Extract a 2D feature matrix for a batch of EEG windows.

    Supported feature sets are `channel_stats_28`, `extended_stats`, and
    `flattened_window`. The `flattened_windows` alias is accepted for compatibility
    with older training configuration files.
    """

    values = _validate_windows(windows)
    if values.shape[0] == 0:
        if feature_set == "channel_stats_28":
            return np.empty((0, values.shape[2] * len(CHANNEL_STATS)), dtype=np.float32)
        if feature_set == "extended_stats":
            return np.empty((0, values.shape[2] * len(EXTENDED_STATS)), dtype=np.float32)
        if feature_set in {"flattened_window", "flattened_windows"}:
            return np.empty((0, values.shape[1] * values.shape[2]), dtype=np.float32)

    if feature_set == "channel_stats_28":
        vectors = [features_to_vector(extract_channel_stats(window)) for window in values]
        return np.vstack(vectors).astype(np.float32)
    if feature_set == "extended_stats":
        vectors = [features_to_vector(extract_extended_stats(window)) for window in values]
        return np.vstack(vectors).astype(np.float32)
    if feature_set in {"flattened_window", "flattened_windows"}:
        return values.reshape((len(values), -1)).astype(np.float32)

    raise ValueError(f"Unsupported feature set: {feature_set}")
