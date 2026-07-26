"""Validate the public WissAI platform deployment contract without running servers."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi.routing import APIRoute

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.main import app  # noqa: E402
from backend.schemas import ReplayResponse  # noqa: E402
from wissai.data_schema import validate_eeg_dataframe  # noqa: E402

FRONTEND_PACKAGE_PATH = PROJECT_ROOT / "frontend" / "package.json"
FRONTEND_NEXT_CONFIG_PATH = PROJECT_ROOT / "frontend" / "next.config.mjs"
FRONTEND_PROXY_ROUTE_PATH = (
    PROJECT_ROOT / "frontend" / "src" / "app" / "api" / "backend" / "[...path]" / "route.ts"
)
FRONTEND_API_CLIENT_PATH = PROJECT_ROOT / "frontend" / "src" / "lib" / "api.ts"
SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"

REQUIRED_FRONTEND_SCRIPTS = ("dev", "build", "start", "lint", "typecheck")
EXPECTED_FRONTEND_BACKEND_ROUTES = {
    ("GET", "/health"),
    ("GET", "/ready"),
    ("GET", "/api/v1/metadata"),
    ("GET", "/api/v1/teaching/lessons"),
    ("POST", "/api/v1/replay"),
}


@dataclass(frozen=True)
class ContractResult:
    name: str
    detail: str


def _assert_ok(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _api_routes() -> dict[tuple[str, str], APIRoute]:
    routes: dict[tuple[str, str], APIRoute] = {}
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        for method in route.methods or set():
            if method in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"}:
                routes[(method, route.path)] = route
    return routes


def check_backend_routes() -> ContractResult:
    """Confirm FastAPI imports and exposes the routes used by the frontend."""

    routes = _api_routes()
    missing_routes = sorted(EXPECTED_FRONTEND_BACKEND_ROUTES - set(routes))
    _assert_ok(not missing_routes, f"Backend is missing frontend routes: {missing_routes}")
    return ContractResult(
        "backend routes",
        f"{len(EXPECTED_FRONTEND_BACKEND_ROUTES)} frontend-facing routes available",
    )


def check_replay_contract() -> ContractResult:
    """Confirm the replay endpoint contract is still declared on the FastAPI app."""

    replay_route = _api_routes().get(("POST", "/api/v1/replay"))
    _assert_ok(replay_route is not None, "POST /api/v1/replay is missing")
    _assert_ok(
        replay_route.response_model is ReplayResponse,
        "POST /api/v1/replay response_model must be ReplayResponse",
    )
    return ContractResult("replay contract", "POST /api/v1/replay returns ReplayResponse")


def check_frontend_package_scripts(package_path: Path = FRONTEND_PACKAGE_PATH) -> ContractResult:
    """Confirm the Next.js package exposes the scripts used by CI and deployment."""

    _assert_ok(package_path.is_file(), f"Frontend package file is missing: {package_path}")
    package = json.loads(package_path.read_text(encoding="utf-8"))
    scripts: dict[str, Any] = package.get("scripts", {})
    missing_scripts = [script for script in REQUIRED_FRONTEND_SCRIPTS if script not in scripts]
    _assert_ok(not missing_scripts, f"Frontend package scripts missing: {missing_scripts}")
    return ContractResult("frontend scripts", ", ".join(REQUIRED_FRONTEND_SCRIPTS))


def check_frontend_proxy_route(route_path: Path = FRONTEND_PROXY_ROUTE_PATH) -> ContractResult:
    """Confirm the frontend has a backend proxy route wired to the API base URL."""

    _assert_ok(route_path.is_file(), f"Frontend backend proxy route is missing: {route_path}")
    route_source = route_path.read_text(encoding="utf-8")
    expected_markers = (
        'runtime = "nodejs"',
        'dynamic = "force-dynamic"',
        "WISSAI_API_BASE_URL",
        "WISSAI_PROXY_TOKEN",
        "X-WissAI-Proxy-Token",
        "X-WissAI-Proxy-Version",
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
        'cache: "no-store"',
    )
    missing_markers = [marker for marker in expected_markers if marker not in route_source]
    _assert_ok(not missing_markers, f"Frontend proxy route missing markers: {missing_markers}")
    return ContractResult("frontend proxy", "Next.js /api/backend catch-all route is present")


def check_frontend_rewrites(config_path: Path = FRONTEND_NEXT_CONFIG_PATH) -> ContractResult:
    """Confirm public same-origin routes rewrite to the server-side backend proxy."""

    _assert_ok(config_path.is_file(), f"Next.js config is missing: {config_path}")
    config_source = config_path.read_text(encoding="utf-8")
    expected_markers = (
        "reactStrictMode: true",
        "poweredByHeader: false",
        "/api/v1/:path*",
        "/api/backend/api/v1/:path*",
        "/health",
        "/api/backend/health",
        "/ready",
        "/api/backend/ready",
    )
    missing_markers = [marker for marker in expected_markers if marker not in config_source]
    _assert_ok(not missing_markers, f"Next.js config missing markers: {missing_markers}")
    return ContractResult("frontend rewrites", "same-origin API routes rewrite through proxy")


def check_browser_api_client(api_client_path: Path = FRONTEND_API_CLIENT_PATH) -> ContractResult:
    """Confirm browser code calls same-origin API routes instead of backend URLs."""

    _assert_ok(api_client_path.is_file(), f"Frontend API client is missing: {api_client_path}")
    api_source = api_client_path.read_text(encoding="utf-8")
    forbidden_markers = ("NEXT_PUBLIC_WISSAI_API_BASE_URL", "NEXT_PUBLIC_WISSAI_BACKEND")
    present_forbidden = [marker for marker in forbidden_markers if marker in api_source]
    _assert_ok(
        not present_forbidden,
        f"Frontend API client exposes backend config markers: {present_forbidden}",
    )
    _assert_ok("fetch(path" in api_source, "Frontend API client must call same-origin paths")
    return ContractResult("browser API client", "browser calls same-origin API routes")


def check_public_sample(sample_path: Path = SAMPLE_CSV_PATH) -> ContractResult:
    """Confirm the public synthetic sample is present and schema-valid."""

    _assert_ok(sample_path.is_file(), f"Public sample CSV is missing: {sample_path}")
    frame = pd.read_csv(sample_path)
    valid, errors = validate_eeg_dataframe(frame)
    _assert_ok(valid, f"Public sample CSV failed validation: {'; '.join(errors)}")
    return ContractResult("public sample", f"{len(frame)} synthetic rows validate")


def run_contract_checks() -> list[ContractResult]:
    """Run all platform contract checks."""

    return [
        check_backend_routes(),
        check_replay_contract(),
        check_frontend_package_scripts(),
        check_frontend_proxy_route(),
        check_frontend_rewrites(),
        check_browser_api_client(),
        check_public_sample(),
    ]


def main() -> int:
    try:
        results = run_contract_checks()
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] platform contract smoke check failed: {exc}", file=sys.stderr)
        return 1

    for result in results:
        print(f"[OK] {result.name}: {result.detail}")
    print("[OK] public platform contract smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
