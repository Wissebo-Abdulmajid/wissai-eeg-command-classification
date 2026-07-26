from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from scripts.validate_k8s_manifests import (
    EXPECTED_API_IMAGE,
    EXPECTED_API_PORT,
    EXPECTED_FRONTEND_API_BASE_URL,
    EXPECTED_FRONTEND_IMAGE,
    EXPECTED_FRONTEND_PORT,
    EXPECTED_PROBE_HOST,
    validate_manifest_dir,
)

MANIFEST_DIR = Path("deploy") / "k8s"


def _documents() -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for path in sorted(MANIFEST_DIR.glob("*.yaml")):
        with path.open("r", encoding="utf-8") as handle:
            documents.extend(document for document in yaml.safe_load_all(handle) if document)
    return documents


def _find(documents: list[dict[str, Any]], kind: str, name: str) -> dict[str, Any]:
    for document in documents:
        if document.get("kind") == kind and document.get("metadata", {}).get("name") == name:
            return document
    raise AssertionError(f"{kind}/{name} not found")


def test_k8s_manifests_are_public_safe() -> None:
    assert validate_manifest_dir(MANIFEST_DIR) == []


def test_frontend_k8s_contract_is_declared() -> None:
    documents = _documents()
    deployment = _find(documents, "Deployment", "wissai-frontend")
    service = _find(documents, "Service", "wissai-frontend")

    pod_spec = deployment["spec"]["template"]["spec"]
    container = pod_spec["containers"][0]
    env = {entry["name"]: entry.get("value") for entry in container["env"] if "value" in entry}
    value_from_env = {
        entry["name"]: entry.get("valueFrom", {})
        for entry in container["env"]
        if "valueFrom" in entry
    }

    assert pod_spec["securityContext"]["runAsNonRoot"] is True
    assert any(port["containerPort"] == EXPECTED_FRONTEND_PORT for port in container["ports"])
    assert service["spec"]["ports"][0]["port"] == EXPECTED_FRONTEND_PORT
    assert container["image"] == EXPECTED_FRONTEND_IMAGE
    assert container["imagePullPolicy"] == "IfNotPresent"
    assert deployment["spec"]["selector"]["matchLabels"] == service["spec"]["selector"]
    assert container["readinessProbe"]["httpGet"]["path"] == "/"
    assert container["livenessProbe"]["httpGet"]["path"] == "/"
    assert env["WISSAI_API_BASE_URL"] == EXPECTED_FRONTEND_API_BASE_URL
    assert value_from_env["WISSAI_PROXY_TOKEN"]["configMapKeyRef"] == {
        "name": "wissai-api-config",
        "key": "WISSAI_PROXY_TOKEN",
    }


def test_api_k8s_security_and_probe_contract_is_declared() -> None:
    documents = _documents()
    configmap = _find(documents, "ConfigMap", "wissai-api-config")
    deployment = _find(documents, "Deployment", "wissai-api")
    service = _find(documents, "Service", "wissai-api")
    pod_spec = deployment["spec"]["template"]["spec"]
    container = pod_spec["containers"][0]

    def probe_headers(probe_name: str) -> dict[str, str]:
        return {
            header["name"]: header["value"]
            for header in container[probe_name]["httpGet"]["httpHeaders"]
        }

    assert pod_spec["securityContext"]["runAsNonRoot"] is True
    assert any(port["containerPort"] == EXPECTED_API_PORT for port in container["ports"])
    assert service["spec"]["ports"][0]["port"] == EXPECTED_API_PORT
    assert container["image"] == EXPECTED_API_IMAGE
    assert container["imagePullPolicy"] == "IfNotPresent"
    assert deployment["spec"]["selector"]["matchLabels"] == service["spec"]["selector"]
    assert container["readinessProbe"]["httpGet"]["path"] == "/ready"
    assert container["livenessProbe"]["httpGet"]["path"] == "/health"
    assert probe_headers("readinessProbe")["Host"] == EXPECTED_PROBE_HOST
    assert probe_headers("livenessProbe")["Host"] == EXPECTED_PROBE_HOST
    assert set(probe_headers("readinessProbe")) == {"Host"}
    assert set(probe_headers("livenessProbe")) == {"Host"}
    assert container["envFrom"] == [{"configMapRef": {"name": "wissai-api-config"}}]
    assert configmap["data"]["WISSAI_REQUIRE_PROXY_TOKEN"] == "true"
    assert configmap["data"]["WISSAI_PROXY_TOKEN"] == "local-k8s-proxy-token"
    allowed_hosts = configmap["data"]["WISSAI_ALLOWED_HOSTS"].split(",")
    assert EXPECTED_PROBE_HOST in allowed_hosts
    assert "*" not in allowed_hosts
