"""Smoke check for the WissAI public FastAPI backend."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.main import app  # noqa: E402

SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _hosted_default() -> bool:
    app_env = os.getenv("APP_ENV", "local").strip().lower() or "local"
    return app_env not in {"local", "development", "dev", "test", "testing"}


def _requires_proxy_token() -> bool:
    return _bool_env("WISSAI_REQUIRE_PROXY_TOKEN", default=_hosted_default())


def _protected_headers() -> dict[str, str]:
    if not _requires_proxy_token():
        return {}

    token = os.getenv("WISSAI_PROXY_TOKEN", "").strip()
    if not token:
        raise RuntimeError("WISSAI_PROXY_TOKEN must be set when WISSAI_REQUIRE_PROXY_TOKEN=true")
    return {"X-WissAI-Proxy-Token": token}


def _assert_ok(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def run_smoke_checks() -> list[str]:
    """Run public API checks without starting an external server."""

    client = TestClient(app)
    results: list[str] = []
    protected_headers = _protected_headers()

    health = client.get("/health")
    _assert_ok(health.status_code == 200, f"/health failed: {health.text}")
    _assert_ok(health.json()["mode"] == "public_classroom", "/health mode mismatch")
    results.append("/health")

    ready = client.get("/ready")
    _assert_ok(ready.status_code == 200, f"/ready failed: {ready.text}")
    _assert_ok(ready.json()["ready"] is True, f"/ready not ready: {ready.text}")
    results.append("/ready")

    if _requires_proxy_token():
        rejected_metadata = client.get("/api/v1/metadata")
        _assert_ok(
            rejected_metadata.status_code == 403,
            f"/api/v1/metadata without proxy token should fail: {rejected_metadata.text}",
        )
        results.append("/api/v1/metadata rejects missing proxy token")

    metadata = client.get("/api/v1/metadata", headers=protected_headers)
    _assert_ok(metadata.status_code == 200, f"/api/v1/metadata failed: {metadata.text}")
    _assert_ok("TP9" in metadata.json()["supported_eeg_columns"], "metadata missing EEG columns")
    results.append("/api/v1/metadata")

    lessons = client.get("/api/v1/teaching/lessons", headers=protected_headers)
    _assert_ok(lessons.status_code == 200, f"/api/v1/teaching/lessons failed: {lessons.text}")
    _assert_ok(lessons.json()["lessons"], "teaching lessons response is empty")
    results.append("/api/v1/teaching/lessons")

    sample_text = SAMPLE_CSV_PATH.read_text(encoding="utf-8")
    replay = client.post(
        "/api/v1/replay",
        headers=protected_headers,
        json={"csv_text": sample_text, "max_windows": 2, "confidence_threshold": 0.4},
    )
    _assert_ok(replay.status_code == 200, f"/api/v1/replay failed: {replay.text}")
    replay_payload = replay.json()
    _assert_ok(replay_payload["is_demo_predictor"] is True, "replay did not use demo predictor")
    _assert_ok(replay_payload["summary"]["total_predictions"] > 0, "replay produced no predictions")
    _assert_ok("TP9" not in str(replay_payload["events"]), "replay response leaked raw EEG data")
    results.append("/api/v1/replay")

    return results


def main() -> int:
    """CLI entrypoint."""

    try:
        results = run_smoke_checks()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] backend smoke check failed: {exc}", file=sys.stderr)
        return 1

    for endpoint in results:
        print(f"[OK] {endpoint}")
    print("[OK] public FastAPI backend smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
