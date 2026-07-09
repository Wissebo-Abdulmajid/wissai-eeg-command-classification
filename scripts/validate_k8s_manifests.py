"""Validate public-safe Kubernetes deployment manifests for WissAI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

EXPECTED_NAMESPACE = "wissai"
EXPECTED_API_PORT = 8080
MANIFEST_DIR = Path("deploy") / "k8s"
REQUIRED_FILES = {
    "namespace.yaml",
    "configmap.yaml",
    "deployment-api.yaml",
    "service-api.yaml",
    "ingress-example.yaml",
    "hpa-example.yaml",
}
FORBIDDEN_PATH_MARKERS = (
    "private_models",
    "data/private",
    "data\\private",
    "data/raw",
    "data\\raw",
    "Data/private",
    "Data\\private",
)
FORBIDDEN_ARTEFACT_SUFFIXES = (
    ".keras",
    ".npy",
    ".joblib",
    ".pkl",
    ".h5",
    ".onnx",
)


def _load_yaml_documents(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        documents = [document for document in yaml.safe_load_all(handle) if document]
    return documents


def _walk_values(value: Any) -> list[Any]:
    values = [value]
    if isinstance(value, dict):
        for child in value.values():
            values.extend(_walk_values(child))
    elif isinstance(value, list):
        for child in value:
            values.extend(_walk_values(child))
    return values


def _find_named_kind(
    documents: list[dict[str, Any]], kind: str, name: str
) -> dict[str, Any] | None:
    for document in documents:
        metadata = document.get("metadata", {})
        if document.get("kind") == kind and metadata.get("name") == name:
            return document
    return None


def _validate_required_files(manifest_dir: Path) -> list[str]:
    errors: list[str] = []
    missing = sorted(REQUIRED_FILES - {path.name for path in manifest_dir.glob("*.yaml")})
    for filename in missing:
        errors.append(f"Missing required manifest: {filename}")
    return errors


def _validate_no_forbidden_objects(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for document in documents:
        kind = document.get("kind")
        name = document.get("metadata", {}).get("name", "<unnamed>")
        if kind == "Secret":
            errors.append(f"Secret objects are not allowed: {name}")
        for value in _walk_values(document):
            if isinstance(value, dict) and "hostPath" in value:
                errors.append(f"hostPath volumes are not allowed: {kind}/{name}")
            if isinstance(value, str):
                normalized = value.replace("\\", "/")
                if any(
                    marker.replace("\\", "/") in normalized for marker in FORBIDDEN_PATH_MARKERS
                ):
                    errors.append(
                        f"Private data/model path is not allowed in {kind}/{name}: {value}"
                    )
                if normalized.endswith(FORBIDDEN_ARTEFACT_SUFFIXES):
                    errors.append(
                        f"Private model artefact path is not allowed in {kind}/{name}: {value}"
                    )
    return errors


def _validate_namespace(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    namespace = _find_named_kind(documents, "Namespace", EXPECTED_NAMESPACE)
    if namespace is None:
        errors.append(f"Namespace manifest must define Namespace/{EXPECTED_NAMESPACE}")

    for document in documents:
        kind = document.get("kind")
        name = document.get("metadata", {}).get("name", "<unnamed>")
        namespace_value = document.get("metadata", {}).get("namespace")
        if kind not in {"Namespace", None} and namespace_value != EXPECTED_NAMESPACE:
            errors.append(
                f"{kind}/{name} must use namespace {EXPECTED_NAMESPACE!r}, "
                f"found {namespace_value!r}"
            )
    return errors


def _validate_configmap(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    configmap = _find_named_kind(documents, "ConfigMap", "wissai-api-config")
    if configmap is None:
        return ["ConfigMap/wissai-api-config is required"]

    expected_values = {
        "APP_ENV": "production",
        "WISSAI_MODE": "public_classroom",
        "LOG_LEVEL": "INFO",
    }
    data = configmap.get("data", {})
    for key, expected in expected_values.items():
        if data.get(key) != expected:
            errors.append(f"ConfigMap/wissai-api-config must set {key}={expected}")
    return errors


def _validate_deployment(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    deployment = _find_named_kind(documents, "Deployment", "wissai-api")
    if deployment is None:
        return ["Deployment/wissai-api is required"]

    pod_spec = deployment.get("spec", {}).get("template", {}).get("spec", {})
    containers = pod_spec.get("containers", [])
    api_container = next(
        (container for container in containers if container.get("name") == "wissai-api"),
        None,
    )
    if api_container is None:
        return ["Deployment/wissai-api must include a container named wissai-api"]

    ports = api_container.get("ports", [])
    if not any(port.get("containerPort") == EXPECTED_API_PORT for port in ports):
        errors.append(f"Deployment/wissai-api must expose containerPort {EXPECTED_API_PORT}")

    readiness_probe = api_container.get("readinessProbe", {})
    liveness_probe = api_container.get("livenessProbe", {})
    if readiness_probe.get("httpGet", {}).get("path") != "/ready":
        errors.append("Deployment/wissai-api must define readinessProbe httpGet path /ready")
    if liveness_probe.get("httpGet", {}).get("path") != "/health":
        errors.append("Deployment/wissai-api must define livenessProbe httpGet path /health")

    security_context = api_container.get("securityContext", {})
    if security_context.get("allowPrivilegeEscalation") is not False:
        errors.append("Deployment/wissai-api container must disable privilege escalation")

    pod_security_context = pod_spec.get("securityContext", {})
    if pod_security_context.get("runAsNonRoot") is not True:
        errors.append("Deployment/wissai-api pod must set runAsNonRoot: true")

    resources = api_container.get("resources", {})
    if not resources.get("requests") or not resources.get("limits"):
        errors.append("Deployment/wissai-api container must define resource requests and limits")

    return errors


def validate_manifest_dir(manifest_dir: Path = MANIFEST_DIR) -> list[str]:
    """Return validation errors for the Kubernetes manifest directory."""

    errors = _validate_required_files(manifest_dir)
    documents: list[dict[str, Any]] = []

    for path in sorted(manifest_dir.glob("*.yaml")):
        try:
            documents.extend(_load_yaml_documents(path))
        except yaml.YAMLError as exc:
            errors.append(f"Invalid YAML in {path}: {exc}")

    errors.extend(_validate_no_forbidden_objects(documents))
    errors.extend(_validate_namespace(documents))
    errors.extend(_validate_configmap(documents))
    errors.extend(_validate_deployment(documents))
    return errors


def main() -> int:
    errors = validate_manifest_dir()
    if errors:
        print("Kubernetes manifest validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Kubernetes manifest validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
