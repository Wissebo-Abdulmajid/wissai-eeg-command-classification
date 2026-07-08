from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd


def _load_cli_module():
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "run_replay_session.py"
    spec = importlib.util.spec_from_file_location("run_replay_session_under_test", script_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_stream_csv(path: Path) -> None:
    frame = pd.DataFrame(
        {
            "Timestamp": np.arange(60),
            "TP9": np.linspace(0.0, 1.0, 60),
            "AF7": np.linspace(1.0, 2.0, 60),
            "AF8": np.linspace(2.0, 1.0, 60),
            "TP10": np.sin(np.linspace(0.0, np.pi, 60)),
        }
    )
    frame.to_csv(path, index=False)


def test_replay_cli_import_is_safe() -> None:
    module = _load_cli_module()

    assert hasattr(module, "main")
    assert hasattr(module, "build_parser")


def test_replay_cli_helper_writes_json(tmp_path: Path) -> None:
    module = _load_cli_module()
    csv_path = tmp_path / "stream.csv"
    output_path = tmp_path / "reports" / "session.json"
    _write_stream_csv(csv_path)
    args = module.build_parser().parse_args(
        [
            "--csv",
            str(csv_path),
            "--demo-predictor",
            "--max-windows",
            "1",
            "--out",
            str(output_path),
        ]
    )

    payload = module.run_from_args(args)

    assert output_path.exists()
    assert payload["summary"]["total_predictions"] == 1
