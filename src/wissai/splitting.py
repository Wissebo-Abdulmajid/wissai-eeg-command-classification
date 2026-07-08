"""Recording-level split helpers for EEG window evaluation."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np


class SplitError(ValueError):
    """Raised when recording-level folds cannot be constructed safely."""


def infer_recording_id(path: str | Path) -> str:
    """Infer a stable recording identifier from a file path or filename."""

    stem = Path(path).stem.strip()
    if not stem:
        raise SplitError(f"Could not infer a recording id from path: {path}")
    return stem


def _as_metadata_list(metadata: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = [dict(row) for row in metadata]
    if not rows:
        raise SplitError("At least one metadata row is required to build recording folds.")
    return rows


def _recording_id_for_row(row: dict[str, Any], recording_key: str) -> str:
    recording_id = row.get(recording_key)
    if recording_id is None and row.get("path") is not None:
        recording_id = infer_recording_id(row["path"])
    if recording_id is None or str(recording_id).strip() == "":
        raise SplitError(
            f"Metadata row is missing '{recording_key}' and cannot infer it from 'path'."
        )
    return str(recording_id)


def group_windows_by_recording(
    metadata: Iterable[dict[str, Any]],
    *,
    recording_key: str = "recording_id",
    label_key: str = "label",
) -> dict[str, dict[str, Any]]:
    """Group aligned window metadata by recording and validate one label per recording."""

    grouped: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(_as_metadata_list(metadata)):
        recording_id = _recording_id_for_row(row, recording_key)
        label = row.get(label_key)
        if label is None or str(label).strip() == "":
            raise SplitError(f"Metadata row for recording '{recording_id}' is missing a label.")
        label = str(label)
        window_index = int(row.get("window_index", index))

        if recording_id not in grouped:
            grouped[recording_id] = {
                "recording_id": recording_id,
                "label": label,
                "indices": [],
            }
        elif grouped[recording_id]["label"] != label:
            raise SplitError(
                f"Recording '{recording_id}' has multiple labels: "
                f"{grouped[recording_id]['label']} and {label}."
            )
        grouped[recording_id]["indices"].append(window_index)

    return dict(sorted(grouped.items()))


def _validate_fold_request(grouped: dict[str, dict[str, Any]], n_splits: int) -> None:
    if n_splits < 2:
        raise SplitError("n_splits must be at least 2 for cross-validation.")
    if len(grouped) < n_splits:
        raise SplitError(
            f"Need at least {n_splits} recordings for recording-level CV; found {len(grouped)}."
        )


def _fold_recording_summary(
    *,
    fold_number: int,
    test_recording_ids: list[str],
    grouped: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    test_set = set(test_recording_ids)
    train_recording_ids = [recording_id for recording_id in grouped if recording_id not in test_set]
    if not train_recording_ids or not test_recording_ids:
        raise SplitError("Each recording-level fold must contain train and test recordings.")

    train_indices = [
        index for recording_id in train_recording_ids for index in grouped[recording_id]["indices"]
    ]
    test_indices = [
        index for recording_id in test_recording_ids for index in grouped[recording_id]["indices"]
    ]
    if set(train_indices) & set(test_indices):
        raise SplitError(f"Fold {fold_number} contains overlapping train/test window indices.")

    return {
        "fold": fold_number,
        "train_indices": sorted(train_indices),
        "test_indices": sorted(test_indices),
        "train_recording_ids": train_recording_ids,
        "test_recording_ids": test_recording_ids,
    }


def build_recording_level_folds(
    metadata: Iterable[dict[str, Any]],
    *,
    n_splits: int,
    random_seed: int = 42,
    recording_key: str = "recording_id",
    label_key: str = "label",
) -> list[dict[str, Any]]:
    """Build deterministic grouped CV folds without recording leakage."""

    grouped = group_windows_by_recording(
        metadata,
        recording_key=recording_key,
        label_key=label_key,
    )
    _validate_fold_request(grouped, n_splits)

    rng = np.random.default_rng(random_seed)
    recording_ids = list(grouped)
    rng.shuffle(recording_ids)
    split_ids = [list(ids) for ids in np.array_split(recording_ids, n_splits)]

    return [
        _fold_recording_summary(
            fold_number=fold_number,
            test_recording_ids=sorted(test_recording_ids),
            grouped=grouped,
        )
        for fold_number, test_recording_ids in enumerate(split_ids)
    ]


def build_class_balanced_recording_folds(
    metadata: Iterable[dict[str, Any]],
    *,
    n_splits: int,
    random_seed: int = 42,
    recording_key: str = "recording_id",
    label_key: str = "label",
) -> list[dict[str, Any]]:
    """Build grouped CV folds with each label represented in each test fold when feasible."""

    grouped = group_windows_by_recording(
        metadata,
        recording_key=recording_key,
        label_key=label_key,
    )
    _validate_fold_request(grouped, n_splits)

    recordings_by_label: dict[str, list[str]] = defaultdict(list)
    for recording_id, record in grouped.items():
        recordings_by_label[str(record["label"])].append(recording_id)

    too_small = {
        label: len(recording_ids)
        for label, recording_ids in recordings_by_label.items()
        if len(recording_ids) < n_splits
    }
    if too_small:
        details = ", ".join(f"{label}={count}" for label, count in sorted(too_small.items()))
        raise SplitError(
            f"Class-balanced recording CV needs at least {n_splits} recordings per label; "
            f"found {details}."
        )

    rng = np.random.default_rng(random_seed)
    fold_recordings: list[list[str]] = [[] for _ in range(n_splits)]
    for label in sorted(recordings_by_label):
        recording_ids = recordings_by_label[label].copy()
        rng.shuffle(recording_ids)
        for offset, recording_id in enumerate(recording_ids):
            fold_recordings[offset % n_splits].append(recording_id)

    return [
        _fold_recording_summary(
            fold_number=fold_number,
            test_recording_ids=sorted(test_recording_ids),
            grouped=grouped,
        )
        for fold_number, test_recording_ids in enumerate(fold_recordings)
    ]
