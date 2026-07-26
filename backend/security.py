"""Security middleware for the public WissAI FastAPI backend."""

from __future__ import annotations

import os
import secrets
from collections.abc import Callable
from dataclasses import dataclass
from typing import Final
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse, Response

PUBLIC_PATHS: Final[set[str]] = {
    "/",
    "/health",
    "/ready",
    "/openapi.json",
}

DOC_PREFIXES: Final[tuple[str, ...]] = (
    "/docs",
    "/redoc",
)

PROTECTED_PREFIXES: Final[tuple[str, ...]] = ("/api/v1",)

DEFAULT_ALLOWED_METHODS: Final[list[str]] = [
    "GET",
    "POST",
    "OPTIONS",
]

DEFAULT_ALLOWED_HEADERS: Final[list[str]] = [
    "Accept",
    "Content-Type",
    "X-Requested-With",
    "X-WissAI-Client",
]

LOCAL_ALLOWED_ORIGINS: Final[list[str]] = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

DEFAULT_ALLOWED_HOSTS: Final[list[str]] = [
    "localhost",
    "127.0.0.1",
    "testserver",
    "*.localhost",
    "*.hf.space",
]

SECURITY_PERMISSIONS_POLICY: Final[str] = (
    "accelerometer=(), autoplay=(), bluetooth=(), camera=(), display-capture=(), "
    "encrypted-media=(), fullscreen=(self), geolocation=(), gyroscope=(), magnetometer=(), "
    "microphone=(), midi=(), payment=(), picture-in-picture=(), "
    "publickey-credentials-get=(), screen-wake-lock=(), serial=(), sync-xhr=(), usb=(), "
    "web-share=()"
)


@dataclass(frozen=True)
class SecuritySettings:
    """Runtime security settings loaded from environment variables."""

    app_env: str
    allowed_origins: list[str]
    allowed_hosts: list[str]
    proxy_token: str | None
    require_proxy_token: bool
    enable_docs: bool

    @property
    def is_local(self) -> bool:
        return self.app_env in {"local", "development", "dev", "test", "testing"}


def _csv_env(name: str, default: list[str] | None = None) -> list[str]:
    raw = os.getenv(name, "").strip()

    if not raw:
        return list(default or [])

    values = [item.strip() for item in raw.split(",")]
    return [item for item in values if item]


def _bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)

    if raw is None:
        return default

    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _token_env(name: str) -> str | None:
    value = os.getenv(name)

    if value is None:
        return None

    stripped = value.strip()
    return stripped or None


def _normalise_origin(origin: str) -> str:
    return origin.strip().rstrip("/")


def _hosted_mode(app_env: str) -> bool:
    return app_env not in {"local", "development", "dev", "test", "testing"}


def load_security_settings() -> SecuritySettings:
    """Load backend security settings from environment variables."""

    app_env = os.getenv("APP_ENV", "local").strip().lower() or "local"
    default_origins = LOCAL_ALLOWED_ORIGINS if not _hosted_mode(app_env) else []
    require_proxy_token = _bool_env("WISSAI_REQUIRE_PROXY_TOKEN", default=_hosted_mode(app_env))
    allowed_origins = [
        _normalise_origin(origin) for origin in _csv_env("WISSAI_ALLOWED_ORIGINS", default_origins)
    ]
    settings = SecuritySettings(
        app_env=app_env,
        allowed_origins=allowed_origins,
        allowed_hosts=_csv_env("WISSAI_ALLOWED_HOSTS", DEFAULT_ALLOWED_HOSTS),
        proxy_token=_token_env("WISSAI_PROXY_TOKEN"),
        require_proxy_token=require_proxy_token,
        enable_docs=_bool_env("WISSAI_ENABLE_DOCS", default=False),
    )
    _validate_security_settings(settings)
    return settings


def _validate_security_settings(settings: SecuritySettings) -> None:
    if _hosted_mode(settings.app_env) and "*" in settings.allowed_origins:
        raise ValueError("WISSAI_ALLOWED_ORIGINS must not contain '*' in hosted mode.")


def _path_matches(path: str, prefixes: tuple[str, ...]) -> bool:
    return any(path == prefix or path.startswith(f"{prefix}/") for prefix in prefixes)


def _path_is_docs(path: str) -> bool:
    return _path_matches(path, DOC_PREFIXES)


def _path_is_public(path: str) -> bool:
    return path in PUBLIC_PATHS


def _path_is_protected(path: str) -> bool:
    return _path_matches(path, PROTECTED_PREFIXES)


def _origin_from_request(request: Request) -> str | None:
    origin = request.headers.get("origin")

    if origin:
        return _normalise_origin(origin)

    referer = request.headers.get("referer")

    if not referer:
        return None

    parsed = urlparse(referer)

    if not parsed.scheme or not parsed.netloc:
        return None

    return f"{parsed.scheme}://{parsed.netloc}".rstrip("/")


def _security_error(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
            }
        },
    )


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach browser and API response hardening headers."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        path = request.url.path

        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", SECURITY_PERMISSIONS_POLICY)

        if _path_is_protected(path) or path in {"/health", "/ready"}:
            response.headers.setdefault("Cache-Control", "no-store")

        return response


class ProxyGateMiddleware(BaseHTTPMiddleware):
    """Require the approved frontend proxy token for protected API paths."""

    def __init__(self, app, settings: SecuritySettings) -> None:
        super().__init__(app)
        self.settings = settings
        self.allowed_origins = {origin.rstrip("/") for origin in settings.allowed_origins}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        path = request.url.path

        if _path_is_docs(path):
            if self.settings.enable_docs:
                return await call_next(request)
            return _security_error(
                status_code=404,
                code="docs_disabled",
                message="Interactive API documentation is disabled for this deployment.",
            )

        if request.method.upper() == "OPTIONS":
            return await call_next(request)

        if _path_is_public(path):
            return await call_next(request)

        if not _path_is_protected(path):
            return await call_next(request)

        if self.settings.require_proxy_token:
            expected = self.settings.proxy_token

            if not expected:
                return _security_error(
                    status_code=500,
                    code="proxy_token_not_configured",
                    message="Backend proxy token is required but not configured.",
                )

            supplied = request.headers.get("x-wissai-proxy-token", "")

            token_matches = secrets.compare_digest(
                supplied.encode("utf-8"),
                expected.encode("utf-8"),
            )

            if not token_matches:
                return _security_error(
                    status_code=403,
                    code="proxy_required",
                    message=(
                        "This API must be accessed through the approved WissAI frontend gateway."
                    ),
                )

            return await call_next(request)

        request_origin = _origin_from_request(request)

        if request_origin and request_origin in self.allowed_origins:
            return await call_next(request)

        if self.settings.is_local and not request_origin:
            return await call_next(request)

        if request_origin:
            return _security_error(
                status_code=403,
                code="origin_not_allowed",
                message="Request origin is not allowed.",
            )

        return _security_error(
            status_code=403,
            code="origin_required",
            message="Direct API requests require the approved proxy.",
        )


def configure_security(app: FastAPI) -> None:
    """Attach security middleware to the FastAPI app."""

    settings = load_security_settings()

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=False,
        allow_methods=DEFAULT_ALLOWED_METHODS,
        allow_headers=DEFAULT_ALLOWED_HEADERS,
        max_age=600,
    )
    app.add_middleware(
        ProxyGateMiddleware,
        settings=settings,
    )
    app.add_middleware(SecurityHeadersMiddleware)
