"""Dataset inventory helpers for public-safe EEG CSV folders."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

from wissai.config import KNOWN_DATASET_LABELS
from wissai.data_schema import validate_eeg_dataframe


def infer_label_from_filename(path: str | Path) -> str | None:
    """Infer a known command label from a CSV filename when possible."""

    stem = Path(path).stem.lower()
    tokens = set(re.split(r"[^a-z0-9]+", stem))
    for label in KNOWN_DATASET_LABELS:
        if label in tokens:
            return label
    return None


def scan_eeg_csv_folder(path: str | Path) -> list[Path]:
    """Return CSV files under a folder in deterministic order."""

    folder = Path(path)
    if not folder.exists():
        raise FileNotFoundError(f"Dataset folder does not exist: {folder}")
    if folder.is_file():
        return [folder] if folder.suffix.lower() == ".csv" else []
    return sorted(file for file in folder.rglob("*.csv") if file.is_file())


def summarise_csv_file(path: str | Path) -> dict[str, Any]:
    """Summarise schema, row count, validation status, and inferred label for one CSV."""

    csv_path = Path(path)
    summary: dict[str, Any] = {
        "path": str(csv_path),
        "row_count": 0,
        "columns": [],
        "validation_status": "invalid",
        "inferred_label": infer_label_from_filename(csv_path),
        "errors": [],
    }
    try:
        df = pd.read_csv(csv_path)
    except Exception as exc:  # noqa: BLE001
        summary["errors"] = [f"Could not read CSV: {exc}"]
        return summary

    summary["row_count"] = int(len(df))
    summary["columns"] = [str(column) for column in df.columns]
    is_valid, errors = validate_eeg_dataframe(df)
    summary["validation_status"] = "valid" if is_valid else "invalid"
    summary["errors"] = errors
    return summary


def build_dataset_inventory(path: str | Path) -> dict[str, Any]:
    """Build an inventory report for a folder or single CSV file."""

    files = scan_eeg_csv_folder(path)
    file_summaries = [summarise_csv_file(file) for file in files]
    labels = sorted(
        {
            str(summary["inferred_label"])
            for summary in file_summaries
            if summary["inferred_label"] is not None
        }
    )
    return {
        "dataset_path": str(Path(path)),
        "total_files": len(file_summaries),
        "total_rows": int(sum(int(summary["row_count"]) for summary in file_summaries)),
        "labels_detected": labels,
        "files": file_summaries,
    }


def export_inventory_report(inventory: dict[str, Any], output_path: str | Path) -> None:
    """Write a dataset inventory report as formatted JSON."""

    report_path = Path(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as handle:
        json.dump(inventory, handle, indent=2)
        handle.write("\n")
