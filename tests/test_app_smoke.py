from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd


def test_streamlit_app_import_does_not_load_artifacts() -> None:
    app_path = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"
    spec = importlib.util.spec_from_file_location("streamlit_app_under_test", app_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    assert hasattr(module, "main")
    assert module._relative(None) == "Not found"


def test_probability_dataframe_sorts_probabilities() -> None:
    app_path = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"
    spec = importlib.util.spec_from_file_location("streamlit_app_helpers_under_test", app_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    frame = module._probability_dataframe(
        {
            "probabilities": {
                "go": 0.1,
                "no": 0.7,
                "stop": 0.2,
            }
        }
    )

    assert isinstance(frame, pd.DataFrame)
    assert frame.iloc[0]["label"] == "no"
