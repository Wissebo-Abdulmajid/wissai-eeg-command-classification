"""Deployment smoke check for the public WissAI classroom demo."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.config import DEFAULT_STEP, DEFAULT_WINDOW_SIZE  # noqa: E402
from wissai.data_schema import validate_eeg_dataframe  # noqa: E402
from wissai.predictors import DemoPredictor  # noqa: E402
from wissai.preprocessing import create_windows  # noqa: E402
from wissai.realtime import ReplaySessionConfig, run_replay_session  # noqa: E402

APP_PATH = PROJECT_ROOT / "app" / "streamlit_app.py"
SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"


@dataclass(frozen=True)
class SmokeResult:
    """One smoke-check outcome."""

    name: str
    detail: str


def import_streamlit_app(app_path: Path = APP_PATH) -> SmokeResult:
    """Import the Streamlit app module without executing the Streamlit server."""

    spec = importlib.util.spec_from_file_location("wissai_streamlit_smoke", app_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not create import spec for {app_path}.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "main"):
        raise RuntimeError("Streamlit app does not expose a main() function.")
    return SmokeResult("app import", "app/streamlit_app.py imports successfully")


def validate_sample_csv(sample_path: Path = SAMPLE_CSV_PATH) -> tuple[pd.DataFrame, SmokeResult]:
    """Load and validate the public synthetic sample CSV."""

    if not sample_path.is_file():
        raise RuntimeError(f"Synthetic sample CSV is missing: {sample_path}")
    frame = pd.read_csv(sample_path)
    is_valid, errors = validate_eeg_dataframe(frame)
    if not is_valid:
        raise RuntimeError(f"Synthetic sample CSV failed validation: {'; '.join(errors)}")
    return frame, SmokeResult("sample CSV", f"{len(frame)} rows validate")


def create_sample_windows(frame: pd.DataFrame) -> tuple[int, SmokeResult]:
    """Create replay-compatible windows from the synthetic sample."""

    windows = create_windows(frame, window_size=DEFAULT_WINDOW_SIZE, step=DEFAULT_STEP)
    if len(windows) == 0:
        raise RuntimeError("Synthetic sample does not create any EEG windows.")
    return len(windows), SmokeResult("windowing", f"{len(windows)} windows created")


def run_demo_replay(sample_path: Path = SAMPLE_CSV_PATH) -> SmokeResult:
    """Run replay mode with the deterministic public demo predictor."""

    summary, events = run_replay_session(
        sample_path,
        predictor=DemoPredictor(),
        config=ReplaySessionConfig(max_windows=2, predictor_name="DemoPredictor"),
    )
    if summary.total_predictions == 0:
        raise RuntimeError("Demo replay produced no predictions.")
    if not events:
        raise RuntimeError("Demo replay produced no events.")
    return SmokeResult(
        "demo replay",
        f"{summary.total_predictions} predictions from {summary.total_windows} windows",
    )


def run_smoke_checks() -> list[SmokeResult]:
    """Run public deployment checks that need no private artefacts."""

    results = [import_streamlit_app()]
    frame, sample_result = validate_sample_csv()
    results.append(sample_result)
    _, window_result = create_sample_windows(frame)
    results.append(window_result)
    results.append(run_demo_replay())
    results.append(SmokeResult("artefacts", "no private model artefacts required"))
    return results


def main() -> int:
    """CLI entrypoint."""

    try:
        results = run_smoke_checks()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] deployment smoke check failed: {exc}", file=sys.stderr)
        return 1

    for result in results:
        print(f"[OK] {result.name}: {result.detail}")
    print("[OK] public classroom deployment smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
