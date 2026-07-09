from __future__ import annotations

import builtins
from pathlib import Path

import numpy as np
import pytest

from wissai.model_loader import ArtifactError, find_default_artifacts, load_keras_model, load_labels


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"placeholder")


def test_load_labels_from_npy(tmp_path: Path) -> None:
    labels_path = tmp_path / "label_classes.npy"
    np.save(labels_path, np.array(["go", "no", "stop", "yes"]))

    assert load_labels(labels_path) == ["go", "no", "stop", "yes"]


def test_missing_labels_file_raises(tmp_path: Path) -> None:
    with pytest.raises(ArtifactError, match="does not exist"):
        load_labels(tmp_path / "missing.npy")


def test_find_default_artifacts_in_temp_structure(tmp_path: Path) -> None:
    model_dir = tmp_path / "models"
    _touch(model_dir / "best_cnn_lstm_model.keras")
    np.save(model_dir / "label_classes.npy", np.array(["go", "no"]))
    np.save(model_dir / "X_test_real.npy", np.zeros((1, 40, 4)))
    np.save(model_dir / "y_test_real.npy", np.zeros((1, 2)))

    bundle = find_default_artifacts(search_dirs=(model_dir,))

    assert bundle.model_path == model_dir / "best_cnn_lstm_model.keras"
    assert bundle.labels_path == model_dir / "label_classes.npy"
    assert bundle.x_test_path == model_dir / "X_test_real.npy"
    assert bundle.y_test_path == model_dir / "y_test_real.npy"
    assert bundle.warnings == ()


def test_duplicate_artifacts_return_warnings(tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for directory in (first, second):
        _touch(directory / "best_cnn_lstm_model.keras")
        np.save(directory / "label_classes.npy", np.array(["go", "no"]))

    bundle = find_default_artifacts(search_dirs=(first, second))

    assert bundle.model_path == first / "best_cnn_lstm_model.keras"
    assert len(bundle.warnings) == 2
    assert "Multiple default Keras model files" in bundle.warnings[0]


def test_missing_model_artifacts_report_clear_error(tmp_path: Path) -> None:
    with pytest.raises(ArtifactError, match="No best_cnn_lstm_model.keras"):
        find_default_artifacts(search_dirs=(tmp_path,))


def test_load_keras_model_reports_missing_tensorflow(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    model_path = tmp_path / "best_cnn_lstm_model.keras"
    _touch(model_path)
    real_import = builtins.__import__

    def block_tensorflow(name: str, *args: object, **kwargs: object) -> object:
        if name == "tensorflow" or name.startswith("tensorflow."):
            raise ImportError("No module named 'tensorflow'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", block_tensorflow)

    with pytest.raises(ArtifactError, match="Install optional Keras support"):
        load_keras_model(model_path)
