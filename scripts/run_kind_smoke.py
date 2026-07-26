"""Run WissAI Kubernetes runtime smoke checks against a local kind cluster."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CLUSTER_NAME = "wissai-runtime-smoke"
API_IMAGE = "wissai-platform:latest"
FRONTEND_IMAGE = "wissai-frontend:latest"
MANIFESTS = (
    "namespace.yaml",
    "configmap.yaml",
    "deployment-api.yaml",
    "service-api.yaml",
    "deployment-frontend.yaml",
    "service-frontend.yaml",
)


def _run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(command)}", flush=True)
    return subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=check,
        text=True,
        stdout=sys.stdout,
        stderr=sys.stderr,
    )


def _capture(command: list[str]) -> str:
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True,
        text=True,
        capture_output=True,
    )
    return completed.stdout


def _require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise RuntimeError(f"{name} is required for kind runtime validation")


def _cluster_exists(name: str) -> bool:
    clusters = _capture(["kind", "get", "clusters"]).splitlines()
    return name in clusters


def _kubectl(cluster_name: str, *args: str) -> list[str]:
    return ["kubectl", "--context", f"kind-{cluster_name}", *args]


def _start_port_forward(cluster_name: str, service: str, mapping: str) -> subprocess.Popen[str]:
    command = _kubectl(cluster_name, "port-forward", f"service/{service}", mapping, "-n", "wissai")
    print(f"$ {' '.join(command)}", flush=True)
    return subprocess.Popen(
        command,
        cwd=PROJECT_ROOT,
        text=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )


def _stop_process(process: subprocess.Popen[str]) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)


def _apply_manifests(cluster_name: str) -> None:
    for filename in MANIFESTS:
        _run(_kubectl(cluster_name, "apply", "-f", str(Path("deploy") / "k8s" / filename)))


def _build_images() -> None:
    _run(["docker", "build", "-t", API_IMAGE, "."])
    _run(["docker", "build", "-f", "frontend/Dockerfile", "-t", FRONTEND_IMAGE, "frontend"])


def _print_rollout_diagnostics(cluster_name: str, deployment_name: str) -> None:
    selector = f"app.kubernetes.io/name={deployment_name}"
    print(f"[INFO] Diagnostics for failed Deployment/{deployment_name} rollout", flush=True)
    commands = (
        _kubectl(cluster_name, "get", "pods", "-n", "wissai", "-o", "wide"),
        _kubectl(cluster_name, "describe", "deployment", deployment_name, "-n", "wissai"),
        _kubectl(cluster_name, "describe", "pods", "-n", "wissai", "-l", selector),
        _kubectl(
            cluster_name,
            "logs",
            "-n",
            "wissai",
            "-l",
            selector,
            "--tail=200",
            "--all-containers=true",
        ),
        _kubectl(
            cluster_name,
            "get",
            "events",
            "-n",
            "wissai",
            "--sort-by=.lastTimestamp",
        ),
    )
    for command in commands:
        _run(command, check=False)


def _wait_for_rollout(cluster_name: str, deployment_name: str) -> None:
    try:
        _run(
            _kubectl(
                cluster_name,
                "rollout",
                "status",
                f"deployment/{deployment_name}",
                "-n",
                "wissai",
                "--timeout=180s",
            )
        )
    except subprocess.CalledProcessError:
        _print_rollout_diagnostics(cluster_name, deployment_name)
        raise


def run_kind_smoke(cluster_name: str, *, skip_build: bool, keep_cluster: bool) -> None:
    _require_tool("docker")
    _require_tool("kind")
    _require_tool("kubectl")

    created_cluster = False
    if _cluster_exists(cluster_name):
        print(f"[OK] Reusing kind cluster {cluster_name}")
    else:
        _run(["kind", "create", "cluster", "--name", cluster_name, "--wait", "120s"])
        created_cluster = True

    try:
        if not skip_build:
            _build_images()

        _run(["kind", "load", "docker-image", API_IMAGE, "--name", cluster_name])
        _run(["kind", "load", "docker-image", FRONTEND_IMAGE, "--name", cluster_name])
        _apply_manifests(cluster_name)
        _wait_for_rollout(cluster_name, "wissai-api")
        _wait_for_rollout(cluster_name, "wissai-frontend")

        api_forward = _start_port_forward(cluster_name, "wissai-api", "18080:8080")
        frontend_forward = _start_port_forward(cluster_name, "wissai-frontend", "13000:3000")
        time.sleep(3)
        try:
            _run([sys.executable, "scripts/smoke_k8s_runtime.py"])
        finally:
            _stop_process(api_forward)
            _stop_process(frontend_forward)
    finally:
        if created_cluster and not keep_cluster:
            _run(["kind", "delete", "cluster", "--name", cluster_name], check=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cluster-name", default=DEFAULT_CLUSTER_NAME)
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--keep-cluster", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        run_kind_smoke(
            cluster_name=args.cluster_name,
            skip_build=args.skip_build,
            keep_cluster=args.keep_cluster,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] kind runtime smoke failed: {exc}", file=sys.stderr)
        return 1
    print("[OK] kind Kubernetes runtime smoke check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
