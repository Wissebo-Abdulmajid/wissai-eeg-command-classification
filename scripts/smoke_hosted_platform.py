"""HTTP smoke checks for a hosted WissAI backend and frontend deployment."""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"
RAW_EEG_MARKERS = ("TP9", "AF7", "AF8", "TP10")


@dataclass(frozen=True)
class SmokeResult:
    name: str
    detail: str


def _normalise_base_url(url: str) -> str:
    stripped = url.strip()
    if not stripped:
        raise ValueError("URL cannot be empty.")
    if not stripped.startswith(("http://", "https://")):
        raise ValueError(f"URL must start with http:// or https://: {url}")
    return stripped.rstrip("/") + "/"


def _request_json(
    base_url: str,
    path: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    timeout_seconds: int,
) -> dict[str, Any]:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(
        urljoin(base_url, path.lstrip("/")),
        data=body,
        method=method,
        headers={"Content-Type": "application/json"} if body is not None else {},
    )
    with urlopen(request, timeout=timeout_seconds) as response:  # noqa: S310
        return json.loads(response.read().decode("utf-8"))


def _request_text(base_url: str, path: str, *, timeout_seconds: int) -> str:
    with urlopen(urljoin(base_url, path.lstrip("/")), timeout=timeout_seconds) as response:  # noqa: S310
        return response.read().decode("utf-8", errors="replace")


def _wait_for_json(
    base_url: str,
    path: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> dict[str, Any]:
    deadline = time.monotonic() + wait_seconds
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            return _request_json(base_url, path, timeout_seconds=timeout_seconds)
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {urljoin(base_url, path.lstrip('/'))}: {last_error}")


def _wait_for_text(
    base_url: str,
    path: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> str:
    deadline = time.monotonic() + wait_seconds
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            return _request_text(base_url, path, timeout_seconds=timeout_seconds)
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {urljoin(base_url, path.lstrip('/'))}: {last_error}")


def _post_json(
    base_url: str,
    path: str,
    payload: dict[str, Any],
    *,
    timeout_seconds: int,
) -> dict[str, Any]:
    return _request_json(
        base_url,
        path,
        method="POST",
        payload=payload,
        timeout_seconds=timeout_seconds,
    )


def _assert_no_raw_eeg(payload: dict[str, Any]) -> None:
    serialised = json.dumps(payload, sort_keys=True)
    leaked_markers = [marker for marker in RAW_EEG_MARKERS if marker in serialised]
    if leaked_markers:
        raise RuntimeError(f"Replay response included raw EEG channel markers: {leaked_markers}")


def check_backend_health(
    backend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> SmokeResult:
    payload = _wait_for_json(
        backend_url,
        "/health",
        timeout_seconds=timeout_seconds,
        wait_seconds=wait_seconds,
    )
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected backend health payload: {payload}")
    return SmokeResult("backend /health", "status=ok")


def check_backend_ready(
    backend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> SmokeResult:
    payload = _wait_for_json(
        backend_url,
        "/ready",
        timeout_seconds=timeout_seconds,
        wait_seconds=wait_seconds,
    )
    if payload.get("ready") is not True:
        raise RuntimeError(f"Unexpected backend readiness payload: {payload}")
    return SmokeResult("backend /ready", "ready=true")


def check_backend_metadata(
    backend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> SmokeResult:
    payload = _wait_for_json(
        backend_url,
        "/api/v1/metadata",
        timeout_seconds=timeout_seconds,
        wait_seconds=wait_seconds,
    )
    columns = payload.get("supported_eeg_columns", [])
    missing_columns = [column for column in RAW_EEG_MARKERS if column not in columns]
    if missing_columns:
        raise RuntimeError(f"Backend metadata missing EEG columns: {missing_columns}")
    return SmokeResult("backend /api/v1/metadata", f"{len(columns)} EEG columns reported")


def check_frontend_root(
    frontend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> SmokeResult:
    html = _wait_for_text(
        frontend_url,
        "/",
        timeout_seconds=timeout_seconds,
        wait_seconds=wait_seconds,
    )
    if "WissAI" not in html:
        raise RuntimeError("Frontend root did not return the WissAI application HTML")
    return SmokeResult("frontend /", "application HTML returned")


def check_frontend_proxy(
    frontend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> SmokeResult:
    payload = _wait_for_json(
        frontend_url,
        "/api/backend/health",
        timeout_seconds=timeout_seconds,
        wait_seconds=wait_seconds,
    )
    if payload.get("status") != "ok":
        raise RuntimeError(f"Unexpected frontend proxy health payload: {payload}")
    return SmokeResult("frontend /api/backend/health", "proxy reached backend")


def check_replay(
    backend_url: str,
    frontend_url: str,
    *,
    timeout_seconds: int,
) -> SmokeResult:
    if not SAMPLE_CSV_PATH.is_file():
        raise RuntimeError(f"Synthetic sample CSV is missing: {SAMPLE_CSV_PATH}")
    sample_text = SAMPLE_CSV_PATH.read_text(encoding="utf-8")
    replay_payload = {
        "csv_text": sample_text,
        "max_windows": 2,
        "confidence_threshold": 0.4,
    }

    backend_payload = _post_json(
        backend_url,
        "/api/v1/replay",
        replay_payload,
        timeout_seconds=timeout_seconds,
    )
    if backend_payload.get("is_demo_predictor") is not True:
        raise RuntimeError(f"Backend replay did not use demo predictor: {backend_payload}")
    if not backend_payload.get("events"):
        raise RuntimeError("Backend replay returned no event summaries")
    _assert_no_raw_eeg(backend_payload)

    frontend_payload = _post_json(
        frontend_url,
        "/api/backend/api/v1/replay",
        replay_payload,
        timeout_seconds=timeout_seconds,
    )
    if frontend_payload.get("is_demo_predictor") is not True:
        raise RuntimeError(f"Frontend proxy replay did not use demo predictor: {frontend_payload}")
    if not frontend_payload.get("events"):
        raise RuntimeError("Frontend proxy replay returned no event summaries")
    _assert_no_raw_eeg(frontend_payload)

    event_count = len(frontend_payload["events"])
    return SmokeResult("replay", f"{event_count} public-safe event summaries returned")


def run_smoke_checks(
    backend_url: str,
    frontend_url: str,
    *,
    timeout_seconds: int,
    wait_seconds: int,
) -> list[SmokeResult]:
    backend_base_url = _normalise_base_url(backend_url)
    frontend_base_url = _normalise_base_url(frontend_url)
    return [
        check_backend_health(
            backend_base_url,
            timeout_seconds=timeout_seconds,
            wait_seconds=wait_seconds,
        ),
        check_backend_ready(
            backend_base_url,
            timeout_seconds=timeout_seconds,
            wait_seconds=wait_seconds,
        ),
        check_backend_metadata(
            backend_base_url,
            timeout_seconds=timeout_seconds,
            wait_seconds=wait_seconds,
        ),
        check_frontend_root(
            frontend_base_url,
            timeout_seconds=timeout_seconds,
            wait_seconds=wait_seconds,
        ),
        check_frontend_proxy(
            frontend_base_url,
            timeout_seconds=timeout_seconds,
            wait_seconds=wait_seconds,
        ),
        check_replay(
            backend_base_url,
            frontend_base_url,
            timeout_seconds=timeout_seconds,
        ),
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run hosted WissAI backend/frontend smoke checks.",
    )
    parser.add_argument("--backend-url", required=True, help="Hosted FastAPI backend base URL.")
    parser.add_argument("--frontend-url", required=True, help="Hosted Next.js frontend base URL.")
    parser.add_argument("--timeout-seconds", type=int, default=10)
    parser.add_argument("--wait-seconds", type=int, default=120)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        results = run_smoke_checks(
            backend_url=args.backend_url,
            frontend_url=args.frontend_url,
            timeout_seconds=args.timeout_seconds,
            wait_seconds=args.wait_seconds,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] hosted platform smoke check failed: {exc}", file=sys.stderr)
        return 1

    for result in results:
        print(f"[OK] {result.name}: {result.detail}")
    print("[OK] hosted WissAI platform smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
