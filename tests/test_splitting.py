from __future__ import annotations

import pytest

from wissai.splitting import (
    SplitError,
    build_class_balanced_recording_folds,
    build_recording_level_folds,
    group_windows_by_recording,
    infer_recording_id,
)


def _metadata(recordings_by_label: dict[str, list[str]], windows_per_recording: int = 2):
    rows = []
    window_index = 0
    for label, recording_ids in recordings_by_label.items():
        for recording_id in recording_ids:
            for recording_window_index in range(windows_per_recording):
                rows.append(
                    {
                        "window_index": window_index,
                        "recording_id": recording_id,
                        "recording_window_index": recording_window_index,
                        "label": label,
                    }
                )
                window_index += 1
    return rows


def test_infer_recording_id_uses_filename_stem() -> None:
    assert infer_recording_id("private/path/subject_go_trial_01.csv") == "subject_go_trial_01"


def test_recording_level_folds_have_no_recording_leakage() -> None:
    metadata = _metadata({"go": ["go_1", "go_2"], "stop": ["stop_1", "stop_2"]})

    folds = build_recording_level_folds(metadata, n_splits=2, random_seed=11)

    for fold in folds:
        assert set(fold["train_recording_ids"]).isdisjoint(fold["test_recording_ids"])
        assert set(fold["train_indices"]).isdisjoint(fold["test_indices"])


def test_class_balanced_folds_include_each_label_in_each_test_fold() -> None:
    metadata = _metadata(
        {
            "go": ["go_1", "go_2", "go_3"],
            "stop": ["stop_1", "stop_2", "stop_3"],
        },
        windows_per_recording=1,
    )
    grouped = group_windows_by_recording(metadata)

    folds = build_class_balanced_recording_folds(metadata, n_splits=3, random_seed=3)

    for fold in folds:
        labels = {grouped[recording_id]["label"] for recording_id in fold["test_recording_ids"]}
        assert labels == {"go", "stop"}


def test_class_balanced_folds_raise_for_insufficient_recordings() -> None:
    metadata = _metadata({"go": ["go_1"], "stop": ["stop_1", "stop_2"]})

    with pytest.raises(SplitError, match="at least 2 recordings per label"):
        build_class_balanced_recording_folds(metadata, n_splits=2, random_seed=3)


def test_recording_level_folds_are_deterministic_with_seed() -> None:
    metadata = _metadata({"go": ["go_1", "go_2"], "stop": ["stop_1", "stop_2"]})

    first = build_recording_level_folds(metadata, n_splits=2, random_seed=19)
    second = build_recording_level_folds(metadata, n_splits=2, random_seed=19)

    assert first == second
