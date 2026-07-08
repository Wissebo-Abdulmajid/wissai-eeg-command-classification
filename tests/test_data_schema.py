from __future__ import annotations

import numpy as np
import pandas as pd

from wissai.data_schema import validate_eeg_dataframe


def test_valid_eeg_dataframe_passes(valid_eeg_dataframe: pd.DataFrame) -> None:
    is_valid, errors = validate_eeg_dataframe(valid_eeg_dataframe)

    assert is_valid is True
    assert errors == []


def test_empty_dataframe_fails() -> None:
    is_valid, errors = validate_eeg_dataframe(pd.DataFrame())

    assert is_valid is False
    assert isinstance(errors, list)
    assert any("empty" in error.lower() for error in errors)


def test_missing_required_eeg_channel_fails(valid_eeg_dataframe: pd.DataFrame) -> None:
    df = valid_eeg_dataframe.drop(columns=["TP9"])

    is_valid, errors = validate_eeg_dataframe(df)

    assert is_valid is False
    assert any("TP9" in error for error in errors)


def test_missing_timestamp_fails(valid_eeg_dataframe: pd.DataFrame) -> None:
    df = valid_eeg_dataframe.drop(columns=["Timestamp"])

    is_valid, errors = validate_eeg_dataframe(df)

    assert is_valid is False
    assert any("Timestamp" in error for error in errors)


def test_non_numeric_eeg_channel_fails(valid_eeg_dataframe: pd.DataFrame) -> None:
    df = valid_eeg_dataframe.copy()
    df["AF7"] = df["AF7"].astype(object)
    df.loc[0, "AF7"] = "not-a-number"

    is_valid, errors = validate_eeg_dataframe(df)

    assert is_valid is False
    assert any("AF7" in error for error in errors)


def test_nan_values_fail(valid_eeg_dataframe: pd.DataFrame) -> None:
    df = valid_eeg_dataframe.copy()
    df.loc[0, "AF8"] = np.nan

    is_valid, errors = validate_eeg_dataframe(df)

    assert is_valid is False
    assert any("AF8" in error or "missing" in error.lower() for error in errors)


def test_extra_columns_do_not_fail(valid_eeg_dataframe: pd.DataFrame) -> None:
    df = valid_eeg_dataframe.copy()
    df["Extra"] = "metadata"

    is_valid, errors = validate_eeg_dataframe(df)

    assert is_valid is True
    assert errors == []


def test_validate_returns_bool_and_error_list(valid_eeg_dataframe: pd.DataFrame) -> None:
    result = validate_eeg_dataframe(valid_eeg_dataframe)

    assert isinstance(result, tuple)
    assert isinstance(result[0], bool)
    assert isinstance(result[1], list)
