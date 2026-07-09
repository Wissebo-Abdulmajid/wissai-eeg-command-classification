from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.smoke_deployment import (  # noqa: E402
    create_sample_windows,
    import_streamlit_app,
    run_demo_replay,
    validate_sample_csv,
)


def test_deployment_smoke_helpers_cover_public_demo_path() -> None:
    app_result = import_streamlit_app()
    frame, sample_result = validate_sample_csv()
    window_count, window_result = create_sample_windows(frame)
    replay_result = run_demo_replay()

    assert app_result.name == "app import"
    assert sample_result.name == "sample CSV"
    assert window_count > 0
    assert window_result.name == "windowing"
    assert replay_result.name == "demo replay"
