"""Runtime settings for the WissAI public API service."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _int_from_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer.") from exc
    if parsed <= 0:
        raise ValueError(f"{name} must be positive.")
    return parsed


def _bool_from_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Non-secret public deployment settings."""

    app_env: str = os.getenv("APP_ENV", "local")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    wissai_mode: str = os.getenv("WISSAI_MODE", "public_classroom")
    max_upload_rows: int = _int_from_env("MAX_UPLOAD_ROWS", 5000)
    demo_max_windows: int = _int_from_env("DEMO_MAX_WINDOWS", 25)
    enable_docs: bool = _bool_from_env("WISSAI_ENABLE_DOCS", False)
    service_name: str = "wissai-api"
    version: str = "0.1.0"


def get_settings() -> Settings:
    """Return settings from environment variables."""

    return Settings()
