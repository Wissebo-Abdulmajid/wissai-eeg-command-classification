"""HTTP smoke checks for the Docker Compose WissAI platform runtime."""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"

BACKEND_BASE_URL = "http://localhost:8080"
FRONTEND_BASE_URL = "http://localhost:3000"
PROXY_TOKEN = os.getenv("WISSAI_PROXY_TOKEN", "local-compose-proxy-token")
TIMEOUT_SECONDS = 5
WAIT_SECONDS = 90


@dataclass(frozen=True)
class SmokeResult:
    name: str
    detail: str


def _request_json(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request_headers = dict(headers or {})
    if body is not None:
        request_headers.setdefault("Content-Type", "application/json")
    request = Request(
        url,
        data=body,
        method=method,
        headers=request_headers,
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
        return json.loads(response.read().decode("utf-8"))


def _request_text(url: str) -> str:
    with urlopen(url, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
        return response.read().decode("utf-8", errors="replace")


def _wait_for_json(url: str) -> dict[str, Any]:
    deadline = time.monotonic() + WAIT_SECONDS
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            return _request_json(url)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {url}: {last_error}")


def _request_status(url: str, *, headers: dict[str, str] | None = None) -> tuple[int, str]:
    request = Request(url, method="GET", headers=headers or {})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
            return response.status, response.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def _wait_for_text(url: str) -> str:
    deadline = time.monotonic() + WAIT_SECONDS
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            return _request_text(url)
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {url}: {last_error}")


def check_backend_health() -> SmokeResult:
    payload = _wait_for_json(f"{BACKEND_BASE_URL}/health")
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected backend health payload: {payload}")
    return SmokeResult("backend health", "/health returned ok")


def check_backend_ready() -> SmokeResult:
    payload = _wait_for_json(f"{BACKEND_BASE_URL}/ready")
    if payload.get("ready") is not True:
        raise RuntimeError(f"Unexpected backend readiness payload: {payload}")
    return SmokeResult("backend readiness", "/ready returned ready=true")


def check_backend_metadata() -> SmokeResult:
    rejected_status, rejected_body = _request_status(f"{BACKEND_BASE_URL}/api/v1/metadata")
    if rejected_status != 403:
        raise RuntimeError(
            "Backend metadata without proxy token should be rejected, "
            f"got {rejected_status}: {rejected_body}"
        )

    payload = _request_json(
        f"{BACKEND_BASE_URL}/api/v1/metadata",
        headers={"X-WissAI-Proxy-Token": PROXY_TOKEN},
    )
    columns = payload.get("supported_eeg_columns", [])
    if "TP9" not in columns:
        raise RuntimeError("Backend metadata missing expected public EEG columns")
    return SmokeResult(
        "backend metadata",
        f"direct no-token rejected; {len(columns)} EEG columns reported with proxy token",
    )


def check_frontend() -> SmokeResult:
    html = _wait_for_text(FRONTEND_BASE_URL)
    if "WissAI" not in html:
        raise RuntimeError("Frontend root did not return the WissAI application HTML")
    return SmokeResult("frontend", "root page returned application HTML")


def check_frontend_proxy() -> SmokeResult:
    payload = _wait_for_json(f"{FRONTEND_BASE_URL}/health")
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected frontend proxy health payload: {payload}")
    metadata = _wait_for_json(f"{FRONTEND_BASE_URL}/api/v1/metadata")
    if "TP9" not in metadata.get("supported_eeg_columns", []):
        raise RuntimeError("Frontend proxy metadata missing expected public EEG columns")
    return SmokeResult("frontend proxy", "/health and /api/v1/metadata reached backend")


def check_replay_endpoint() -> SmokeResult:
    if not SAMPLE_CSV_PATH.is_file():
        raise RuntimeError(f"Synthetic sample CSV is missing: {SAMPLE_CSV_PATH}")
    sample_text = SAMPLE_CSV_PATH.read_text(encoding="utf-8")
    payload = _request_json(
        f"{FRONTEND_BASE_URL}/api/v1/replay",
        method="POST",
        payload={
            "csv_text": sample_text,
            "max_windows": 2,
            "confidence_threshold": 0.4,
        },
    )
    if payload.get("is_demo_predictor") is not True:
        raise RuntimeError(f"Replay did not use demo predictor: {payload}")
    events = payload.get("events", [])
    if not events:
        raise RuntimeError("Replay returned no event summaries")
    if "TP9" in json.dumps(events):
        raise RuntimeError("Replay response leaked raw EEG channel data")
    return SmokeResult("replay", f"{len(events)} public-safe event summaries returned")


def run_smoke_checks() -> list[SmokeResult]:
    return [
        check_backend_health(),
        check_backend_ready(),
        check_backend_metadata(),
        check_frontend(),
        check_frontend_proxy(),
        check_replay_endpoint(),
    ]


def main() -> int:
    try:
        results = run_smoke_checks()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] Docker Compose runtime smoke check failed: {exc}", file=sys.stderr)
        return 1

    for result in results:
        print(f"[OK] {result.name}: {result.detail}")
    print("[OK] Docker Compose runtime smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
