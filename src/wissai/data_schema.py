"""Validation helpers for EEG CSV inputs."""

from __future__ import annotations

import pandas as pd

from wissai.config import EEG_CHANNELS, EXPECTED_EEG_COLUMNS


def validate_eeg_dataframe(df: pd.DataFrame) -> tuple[bool, list[str]]:
    """Validate the minimal EEG CSV schema used by the current inference demo.

    Returns a boolean and a list of human-readable errors so UI callers can show
    useful feedback without exposing stack traces.
    """

    errors: list[str] = []

    if df is None:
        return False, ["No dataframe was provided."]

    if df.empty:
        errors.append("The uploaded CSV is empty.")

    missing_columns = [column for column in EXPECTED_EEG_COLUMNS if column not in df.columns]
    if missing_columns:
        errors.append(f"Missing required column(s): {', '.join(missing_columns)}.")

    if errors:
        return False, errors

    for column in EEG_CHANNELS:
        values = pd.to_numeric(df[column], errors="coerce")
        if values.isna().any():
            errors.append(f"Column {column} must contain only numeric values with no missing data.")

    if df[list(EEG_CHANNELS)].isna().any().any():
        errors.append("EEG channel columns must not contain missing values.")

    return len(errors) == 0, errors
