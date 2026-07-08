from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from wissai.data_inventory import (
    build_dataset_inventory,
    export_inventory_report,
    infer_label_from_filename,
    scan_eeg_csv_folder,
    summarise_csv_file,
)


def test_infer_label_from_filename() -> None:
    assert infer_label_from_filename("subject_01_go_trial.csv") == "go"
    assert infer_label_from_filename("sample_eeg.csv") is None


def test_public_sample_inventory() -> None:
    inventory = build_dataset_inventory(Path("Data") / "sample")

    assert inventory["total_files"] == 1
    assert inventory["total_rows"] == 60
    assert inventory["files"][0]["validation_status"] == "valid"


def test_scan_single_csv_file() -> None:
    files = scan_eeg_csv_folder(Path("Data") / "sample" / "sample_eeg.csv")

    assert len(files) == 1
    assert files[0].name == "sample_eeg.csv"


def test_summarise_invalid_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "bad.csv"
    pd.DataFrame({"x": [1]}).to_csv(csv_path, index=False)

    summary = summarise_csv_file(csv_path)

    assert summary["validation_status"] == "invalid"
    assert summary["errors"]


def test_export_inventory_report(tmp_path: Path) -> None:
    inventory = build_dataset_inventory(Path("Data") / "sample")
    output_path = tmp_path / "inventory.json"

    export_inventory_report(inventory, output_path)

    loaded = json.loads(output_path.read_text(encoding="utf-8"))
    assert loaded["total_files"] == 1
