from __future__ import annotations

import subprocess

import pytest

from scripts import run_kind_smoke


@pytest.mark.parametrize("deployment_name", ["wissai-api", "wissai-frontend"])
def test_rollout_failure_prints_diagnostics_and_preserves_error(
    monkeypatch: pytest.MonkeyPatch,
    deployment_name: str,
) -> None:
    commands: list[tuple[list[str], bool]] = []
    rollout_error = subprocess.CalledProcessError(1, ["kubectl", "rollout", "status"])

    def fake_run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
        commands.append((command, check))
        if len(commands) == 1:
            raise rollout_error
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(run_kind_smoke, "_run", fake_run)

    with pytest.raises(subprocess.CalledProcessError) as raised:
        run_kind_smoke._wait_for_rollout("test-cluster", deployment_name)

    assert raised.value is rollout_error
    assert commands[0] == (
        [
            "kubectl",
            "--context",
            "kind-test-cluster",
            "rollout",
            "status",
            f"deployment/{deployment_name}",
            "-n",
            "wissai",
            "--timeout=180s",
        ],
        True,
    )
    assert commands[1:] == [
        (
            [
                "kubectl",
                "--context",
                "kind-test-cluster",
                "get",
                "pods",
                "-n",
                "wissai",
                "-o",
                "wide",
            ],
            False,
        ),
        (
            [
                "kubectl",
                "--context",
                "kind-test-cluster",
                "describe",
                "deployment",
                deployment_name,
                "-n",
                "wissai",
            ],
            False,
        ),
        (
            [
                "kubectl",
                "--context",
                "kind-test-cluster",
                "describe",
                "pods",
                "-n",
                "wissai",
                "-l",
                f"app.kubernetes.io/name={deployment_name}",
            ],
            False,
        ),
        (
            [
                "kubectl",
                "--context",
                "kind-test-cluster",
                "logs",
                "-n",
                "wissai",
                "-l",
                f"app.kubernetes.io/name={deployment_name}",
                "--tail=200",
                "--all-containers=true",
            ],
            False,
        ),
        (
            [
                "kubectl",
                "--context",
                "kind-test-cluster",
                "get",
                "events",
                "-n",
                "wissai",
                "--sort-by=.lastTimestamp",
            ],
            False,
        ),
    ]
