"""HTTP smoke checks for port-forwarded Kubernetes WissAI services."""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_BASE_URL = os.getenv("WISSAI_K8S_API_BASE_URL", "http://127.0.0.1:18080")
FRONTEND_BASE_URL = os.getenv("WISSAI_K8S_FRONTEND_BASE_URL", "http://127.0.0.1:13000")
TIMEOUT_SECONDS = 5
WAIT_SECONDS = 90


@dataclass(frozen=True)
class SmokeResult:
    name: str
    detail: str


def _request_json(url: str) -> dict[str, Any]:
    request = Request(url, method="GET")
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


def check_api_health() -> SmokeResult:
    payload = _wait_for_json(f"{API_BASE_URL}/health")
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected API health payload: {payload}")
    return SmokeResult("api health", "/health returned ok")


def check_api_ready() -> SmokeResult:
    payload = _wait_for_json(f"{API_BASE_URL}/ready")
    if payload.get("ready") is not True:
        raise RuntimeError(f"Unexpected API readiness payload: {payload}")
    return SmokeResult("api readiness", "/ready returned ready=true")


def check_api_metadata() -> SmokeResult:
    payload = _wait_for_json(f"{API_BASE_URL}/api/v1/metadata")
    if "TP9" not in payload.get("supported_eeg_columns", []):
        raise RuntimeError("API metadata missing expected public EEG columns")
    return SmokeResult("api metadata", "/api/v1/metadata returned public metadata")


def check_frontend() -> SmokeResult:
    html = _wait_for_text(FRONTEND_BASE_URL)
    if "WissAI" not in html:
        raise RuntimeError("Frontend root did not return the WissAI application HTML")
    return SmokeResult("frontend", "root page returned application HTML")


def check_frontend_proxy() -> SmokeResult:
    payload = _wait_for_json(f"{FRONTEND_BASE_URL}/api/backend/health")
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected frontend proxy health payload: {payload}")
    return SmokeResult("frontend proxy", "/api/backend/health returned backend health")


def run_smoke_checks() -> list[SmokeResult]:
    return [
        check_api_health(),
        check_api_ready(),
        check_api_metadata(),
        check_frontend(),
        check_frontend_proxy(),
    ]


def main() -> int:
    try:
        results = run_smoke_checks()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] Kubernetes runtime smoke check failed: {exc}", file=sys.stderr)
        return 1

    for result in results:
        print(f"[OK] {result.name}: {result.detail}")
    print("[OK] Kubernetes runtime smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
