from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from scripts.validate_k8s_manifests import (
    EXPECTED_API_PORT,
    EXPECTED_FRONTEND_API_BASE_URL,
    EXPECTED_FRONTEND_PORT,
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
    assert container["readinessProbe"]["httpGet"]["path"] == "/"
    assert container["livenessProbe"]["httpGet"]["path"] == "/"
    assert env["WISSAI_API_BASE_URL"] == EXPECTED_FRONTEND_API_BASE_URL
    assert value_from_env["WISSAI_PROXY_TOKEN"]["configMapKeyRef"] == {
        "name": "wissai-api-config",
        "key": "WISSAI_PROXY_TOKEN",
    }


def test_backend_service_port_matches_frontend_cluster_url() -> None:
    documents = _documents()
    service = _find(documents, "Service", "wissai-api")

    assert service["spec"]["ports"][0]["port"] == EXPECTED_API_PORT
