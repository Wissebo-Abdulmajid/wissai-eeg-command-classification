from __future__ import annotations

from pathlib import Path

from scripts.validate_k8s_manifests import validate_manifest_dir


def test_k8s_manifests_are_public_safe() -> None:
    assert validate_manifest_dir(Path("deploy") / "k8s") == []
