"""Validate public-safe Kubernetes deployment manifests for WissAI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

EXPECTED_NAMESPACE = "wissai"
EXPECTED_API_PORT = 8080
EXPECTED_FRONTEND_PORT = 3000
EXPECTED_API_IMAGE = "wissai-platform:latest"
EXPECTED_FRONTEND_IMAGE = "wissai-frontend:latest"
EXPECTED_FRONTEND_API_BASE_URL = "http://wissai-api.wissai.svc.cluster.local:8080"
EXPECTED_PROBE_HOST = "localhost"
MANIFEST_DIR = Path("deploy") / "k8s"
REQUIRED_FILES = {
    "namespace.yaml",
    "configmap.yaml",
    "deployment-api.yaml",
    "deployment-frontend.yaml",
    "service-api.yaml",
    "service-frontend.yaml",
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
            if isinstance(value, dict) and any(
                secret_key in value
                for secret_key in ("secretRef", "secretKeyRef", "imagePullSecrets")
            ):
                errors.append(f"Secret references are not allowed: {kind}/{name}")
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
        "MAX_UPLOAD_ROWS": "5000",
        "DEMO_MAX_WINDOWS": "25",
        "WISSAI_REQUIRE_PROXY_TOKEN": "true",
        "WISSAI_ENABLE_DOCS": "false",
        "WISSAI_PROXY_TOKEN": "local-k8s-proxy-token",
    }
    data = configmap.get("data", {})
    for key, expected in expected_values.items():
        if data.get(key) != expected:
            errors.append(f"ConfigMap/wissai-api-config must set {key}={expected}")

    allowed_hosts = [host.strip() for host in data.get("WISSAI_ALLOWED_HOSTS", "").split(",")]
    if EXPECTED_PROBE_HOST not in allowed_hosts:
        errors.append(
            "ConfigMap/wissai-api-config WISSAI_ALLOWED_HOSTS must include "
            f"{EXPECTED_PROBE_HOST} for Kubernetes probes"
        )
    if "*" in allowed_hosts:
        errors.append("ConfigMap/wissai-api-config WISSAI_ALLOWED_HOSTS must not contain '*'")
    return errors


def _find_container(deployment: dict[str, Any], container_name: str) -> dict[str, Any] | None:
    pod_spec = deployment.get("spec", {}).get("template", {}).get("spec", {})
    containers = pod_spec.get("containers", [])
    return next(
        (container for container in containers if container.get("name") == container_name),
        None,
    )


def _validate_container_port(
    deployment_name: str, container: dict[str, Any], expected_port: int
) -> list[str]:
    ports = container.get("ports", [])
    if any(port.get("containerPort") == expected_port for port in ports):
        return []
    return [f"Deployment/{deployment_name} must expose containerPort {expected_port}"]


def _validate_probe(
    deployment_name: str,
    container: dict[str, Any],
    probe_name: str,
    expected_path: str,
    *,
    expected_host: str | None = None,
) -> list[str]:
    errors: list[str] = []
    http_get = container.get(probe_name, {}).get("httpGet", {})
    actual_path = http_get.get("path")
    if actual_path != expected_path:
        errors.append(
            f"Deployment/{deployment_name} must define {probe_name} httpGet path {expected_path}"
        )

    if expected_host is not None:
        headers = http_get.get("httpHeaders", [])
        actual_host = next(
            (header.get("value") for header in headers if header.get("name", "").lower() == "host"),
            None,
        )
        if actual_host != expected_host:
            errors.append(
                f"Deployment/{deployment_name} must set {probe_name} Host header to {expected_host}"
            )
    return errors


def _validate_image(
    deployment_name: str, container: dict[str, Any], expected_image: str
) -> list[str]:
    errors: list[str] = []
    if container.get("image") != expected_image:
        errors.append(f"Deployment/{deployment_name} must use image {expected_image}")
    if container.get("imagePullPolicy") != "IfNotPresent":
        errors.append(f"Deployment/{deployment_name} must set imagePullPolicy: IfNotPresent")
    return errors


def _validate_selectors(
    documents: list[dict[str, Any]], deployment_name: str, deployment: dict[str, Any]
) -> list[str]:
    errors: list[str] = []
    deployment_selector = deployment.get("spec", {}).get("selector", {}).get("matchLabels", {})
    pod_labels = (
        deployment.get("spec", {}).get("template", {}).get("metadata", {}).get("labels", {})
    )
    service = _find_named_kind(documents, "Service", deployment_name)
    service_selector = {} if service is None else service.get("spec", {}).get("selector", {})

    if not deployment_selector or any(
        pod_labels.get(key) != value for key, value in deployment_selector.items()
    ):
        errors.append(f"Deployment/{deployment_name} selector must match all pod template labels")
    if service is not None and service_selector != deployment_selector:
        errors.append(
            f"Service/{deployment_name} selector must match Deployment/{deployment_name} selector"
        )
    return errors


def _uses_configmap(container: dict[str, Any], configmap_name: str) -> bool:
    return any(
        entry.get("configMapRef", {}).get("name") == configmap_name
        for entry in container.get("envFrom", [])
    )


def _validate_deployment_security(
    deployment_name: str, deployment: dict[str, Any], container: dict[str, Any]
) -> list[str]:
    errors: list[str] = []
    pod_spec = deployment.get("spec", {}).get("template", {}).get("spec", {})
    security_context = container.get("securityContext", {})
    if security_context.get("allowPrivilegeEscalation") is not False:
        errors.append(f"Deployment/{deployment_name} container must disable privilege escalation")

    pod_security_context = pod_spec.get("securityContext", {})
    if pod_security_context.get("runAsNonRoot") is not True:
        errors.append(f"Deployment/{deployment_name} pod must set runAsNonRoot: true")
    return errors


def _validate_resources(deployment_name: str, container: dict[str, Any]) -> list[str]:
    resources = container.get("resources", {})
    if resources.get("requests") and resources.get("limits"):
        return []
    return [f"Deployment/{deployment_name} container must define resource requests and limits"]


def _validate_service_port(
    documents: list[dict[str, Any]], service_name: str, expected_port: int
) -> list[str]:
    service = _find_named_kind(documents, "Service", service_name)
    if service is None:
        return [f"Service/{service_name} is required"]

    ports = service.get("spec", {}).get("ports", [])
    if not any(port.get("port") == expected_port for port in ports):
        return [f"Service/{service_name} must expose service port {expected_port}"]
    if not any(port.get("targetPort") == "http" for port in ports):
        return [f"Service/{service_name} must target the named container port http"]
    return []


def _env_value(container: dict[str, Any], name: str) -> str | None:
    env = container.get("env", [])
    for entry in env:
        if entry.get("name") == name:
            return entry.get("value")
    return None


def _env_config_key_ref(container: dict[str, Any], name: str) -> tuple[str, str] | None:
    env = container.get("env", [])
    for entry in env:
        if entry.get("name") != name:
            continue
        ref = entry.get("valueFrom", {}).get("configMapKeyRef", {})
        ref_name = ref.get("name")
        ref_key = ref.get("key")
        if isinstance(ref_name, str) and isinstance(ref_key, str):
            return ref_name, ref_key
    return None


def _validate_api_deployment(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    deployment = _find_named_kind(documents, "Deployment", "wissai-api")
    if deployment is None:
        return ["Deployment/wissai-api is required"]

    api_container = _find_container(deployment, "wissai-api")
    if api_container is None:
        return ["Deployment/wissai-api must include a container named wissai-api"]

    errors.extend(_validate_container_port("wissai-api", api_container, EXPECTED_API_PORT))
    errors.extend(
        _validate_probe(
            "wissai-api",
            api_container,
            "readinessProbe",
            "/ready",
            expected_host=EXPECTED_PROBE_HOST,
        )
    )
    errors.extend(
        _validate_probe(
            "wissai-api",
            api_container,
            "livenessProbe",
            "/health",
            expected_host=EXPECTED_PROBE_HOST,
        )
    )
    errors.extend(_validate_image("wissai-api", api_container, EXPECTED_API_IMAGE))
    errors.extend(_validate_selectors(documents, "wissai-api", deployment))
    errors.extend(_validate_deployment_security("wissai-api", deployment, api_container))
    errors.extend(_validate_resources("wissai-api", api_container))
    if not _uses_configmap(api_container, "wissai-api-config"):
        errors.append(
            "Deployment/wissai-api must load proxy-token security settings from "
            "ConfigMap/wissai-api-config"
        )
    return errors


def _validate_frontend_deployment(documents: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    deployment = _find_named_kind(documents, "Deployment", "wissai-frontend")
    if deployment is None:
        return ["Deployment/wissai-frontend is required"]

    frontend_container = _find_container(deployment, "wissai-frontend")
    if frontend_container is None:
        return ["Deployment/wissai-frontend must include a container named wissai-frontend"]

    errors.extend(
        _validate_container_port("wissai-frontend", frontend_container, EXPECTED_FRONTEND_PORT)
    )
    errors.extend(_validate_probe("wissai-frontend", frontend_container, "readinessProbe", "/"))
    errors.extend(_validate_probe("wissai-frontend", frontend_container, "livenessProbe", "/"))
    errors.extend(_validate_image("wissai-frontend", frontend_container, EXPECTED_FRONTEND_IMAGE))
    errors.extend(_validate_selectors(documents, "wissai-frontend", deployment))
    errors.extend(_validate_deployment_security("wissai-frontend", deployment, frontend_container))
    errors.extend(_validate_resources("wissai-frontend", frontend_container))

    actual_api_base_url = _env_value(frontend_container, "WISSAI_API_BASE_URL")
    if actual_api_base_url != EXPECTED_FRONTEND_API_BASE_URL:
        errors.append(
            "Deployment/wissai-frontend must set WISSAI_API_BASE_URL to "
            f"{EXPECTED_FRONTEND_API_BASE_URL}"
        )

    token_ref = _env_config_key_ref(frontend_container, "WISSAI_PROXY_TOKEN")
    if token_ref != ("wissai-api-config", "WISSAI_PROXY_TOKEN"):
        errors.append(
            "Deployment/wissai-frontend must read WISSAI_PROXY_TOKEN from "
            "ConfigMap/wissai-api-config key WISSAI_PROXY_TOKEN for local kind validation"
        )

    max_body_bytes = _env_value(frontend_container, "WISSAI_PROXY_MAX_BODY_BYTES")
    if max_body_bytes != "1000000":
        errors.append("Deployment/wissai-frontend must set WISSAI_PROXY_MAX_BODY_BYTES=1000000")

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
    errors.extend(_validate_service_port(documents, "wissai-api", EXPECTED_API_PORT))
    errors.extend(_validate_service_port(documents, "wissai-frontend", EXPECTED_FRONTEND_PORT))
    errors.extend(_validate_api_deployment(documents))
    errors.extend(_validate_frontend_deployment(documents))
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
