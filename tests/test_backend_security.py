"""Security middleware tests for the public WissAI backend."""

from __future__ import annotations

import importlib
import json
import sys
from collections.abc import Mapping

import pytest
from fastapi.testclient import TestClient

PROXY_TOKEN = "unit-test-proxy-token"
ALLOWED_ORIGIN = "https://wissai-review.example"
RAW_EEG_MARKERS = ("TP9", "AF7", "AF8", "TP10", "raw_rows", "csv_text")
SECURITY_ENV_KEYS = (
    "APP_ENV",
    "WISSAI_ALLOWED_ORIGINS",
    "WISSAI_ALLOWED_HOSTS",
    "WISSAI_PROXY_TOKEN",
    "WISSAI_REQUIRE_PROXY_TOKEN",
    "WISSAI_ENABLE_DOCS",
)
RELOAD_MODULES = (
    "backend.main",
    "backend.security",
    "backend.settings",
)


def _client_for_env(
    monkeypatch: pytest.MonkeyPatch,
    env: Mapping[str, str | None],
) -> TestClient:
    for key in SECURITY_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

    for key, value in env.items():
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, value)

    for module_name in RELOAD_MODULES:
        sys.modules.pop(module_name, None)

    main = importlib.import_module("backend.main")
    return TestClient(main.app)


def _protected_client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    return _client_for_env(
        monkeypatch,
        {
            "APP_ENV": "production",
            "WISSAI_ALLOWED_ORIGINS": ALLOWED_ORIGIN,
            "WISSAI_ALLOWED_HOSTS": "testserver,localhost,127.0.0.1",
            "WISSAI_PROXY_TOKEN": PROXY_TOKEN,
            "WISSAI_REQUIRE_PROXY_TOKEN": "true",
            "WISSAI_ENABLE_DOCS": "false",
        },
    )


def _proxy_headers(token: str = PROXY_TOKEN) -> dict[str, str]:
    return {"X-WissAI-Proxy-Token": token}


def test_health_returns_200_without_proxy_token(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/health", headers={"Host": "localhost"})

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ready_returns_200_without_proxy_token(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/ready", headers={"Host": "localhost"})

    assert response.status_code == 200
    assert response.json()["ready"] is True


def test_probe_path_rejects_untrusted_pod_ip_host(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/ready", headers={"Host": "10.244.0.9"})

    assert response.status_code == 400
    assert response.text == "Invalid host header"


def test_protected_metadata_rejects_missing_proxy_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/api/v1/metadata")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "proxy_required"


def test_protected_metadata_rejects_wrong_proxy_token(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/api/v1/metadata", headers=_proxy_headers("wrong-token"))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "proxy_required"


def test_protected_metadata_accepts_correct_proxy_token(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.get("/api/v1/metadata", headers=_proxy_headers())

    assert response.status_code == 200
    assert "TP9" in response.json()["supported_eeg_columns"]


def test_replay_accepts_correct_proxy_token(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    response = client.post(
        "/api/v1/replay",
        headers=_proxy_headers(),
        json={"max_windows": 2, "confidence_threshold": 0.4},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_demo_predictor"] is True
    assert payload["summary"]["total_predictions"] == 2
    assert payload["events"]


def test_replay_response_does_not_contain_raw_eeg_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = _protected_client(monkeypatch)

    response = client.post(
        "/api/v1/replay",
        headers=_proxy_headers(),
        json={"max_windows": 1, "confidence_threshold": 0.4},
    )

    assert response.status_code == 200
    serialised = json.dumps(response.json(), sort_keys=True)
    leaked_markers = [marker for marker in RAW_EEG_MARKERS if marker in serialised]
    assert leaked_markers == []


def test_required_proxy_token_mode_without_server_token_returns_500(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = _client_for_env(
        monkeypatch,
        {
            "APP_ENV": "production",
            "WISSAI_ALLOWED_ORIGINS": ALLOWED_ORIGIN,
            "WISSAI_ALLOWED_HOSTS": "testserver,localhost,127.0.0.1",
            "WISSAI_REQUIRE_PROXY_TOKEN": "true",
            "WISSAI_ENABLE_DOCS": "false",
        },
    )

    response = client.get("/api/v1/metadata")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "proxy_token_not_configured"


def test_docs_routes_are_unavailable_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _protected_client(monkeypatch)

    docs_response = client.get("/docs")
    redoc_response = client.get("/redoc")

    assert docs_response.status_code == 404
    assert redoc_response.status_code == 404


def test_cors_is_not_wildcard_in_hosted_protected_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = _protected_client(monkeypatch)

    response = client.options(
        "/api/v1/metadata",
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ALLOWED_ORIGIN
    assert response.headers["access-control-allow-origin"] != "*"
