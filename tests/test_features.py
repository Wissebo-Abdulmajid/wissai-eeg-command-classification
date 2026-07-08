from __future__ import annotations

import numpy as np
import pytest

from wissai.features import (
    extract_channel_stats,
    extract_extended_stats,
    extract_features_for_windows,
    features_to_vector,
)


def _window() -> np.ndarray:
    return np.arange(160, dtype=np.float32).reshape(40, 4)


def test_channel_stats_shape_and_ordering() -> None:
    features = extract_channel_stats(_window())
    vector = features_to_vector(features)

    assert vector.shape == (28,)
    assert list(features)[:4] == ["mean_TP9", "mean_AF7", "mean_AF8", "mean_TP10"]
    np.testing.assert_allclose(vector[:4], np.mean(_window(), axis=0))


def test_extended_stats_shape() -> None:
    features = extract_extended_stats(_window())

    assert features_to_vector(features).shape == (36,)
    assert "range_TP9" in features
    assert "abs_mean_TP10" in features


def test_extract_features_for_windows_selects_feature_sets() -> None:
    windows = np.stack([_window(), _window() + 1], axis=0)

    assert extract_features_for_windows(windows, "channel_stats_28").shape == (2, 28)
    assert extract_features_for_windows(windows, "extended_stats").shape == (2, 36)
    assert extract_features_for_windows(windows, "flattened_window").shape == (2, 160)


def test_feature_extraction_is_deterministic() -> None:
    windows = np.stack([_window(), _window() + 1], axis=0)

    first = extract_features_for_windows(windows, "channel_stats_28")
    second = extract_features_for_windows(windows, "channel_stats_28")

    np.testing.assert_array_equal(first, second)


def test_feature_extraction_rejects_invalid_shapes_and_non_finite_values() -> None:
    with pytest.raises(ValueError, match="3D"):
        extract_features_for_windows(np.ones((40, 4), dtype=np.float32))

    bad = np.ones((1, 40, 4), dtype=np.float32)
    bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="finite"):
        extract_features_for_windows(bad)
