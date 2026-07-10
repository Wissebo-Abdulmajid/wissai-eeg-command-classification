from __future__ import annotations

from wissai.config import _resolve_project_root


def test_project_root_can_be_overridden_for_container_runtime(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WISSAI_PROJECT_ROOT", str(tmp_path))

    assert _resolve_project_root() == tmp_path.resolve()
