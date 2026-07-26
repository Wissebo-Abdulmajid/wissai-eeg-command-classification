"""FastAPI application for the WissAI public platform foundation."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from backend.schemas import (
    CSVTextRequest,
    CSVValidationResponse,
    HealthResponse,
    MetadataResponse,
    ReadinessResponse,
    ReplayRequest,
    ReplayResponse,
    TeachingLessonsResponse,
    WindowRequest,
    WindowResponse,
)
from backend.security import configure_security
from backend.services import (
    create_window_summary,
    metadata_response,
    readiness_response,
    run_public_replay,
    teaching_lessons_response,
    validate_csv_text,
)
from backend.settings import get_settings

settings = get_settings()

app = FastAPI(
    title="WissAI API",
    version=settings.version,
    description=(
        "Public classroom API for WissAI EEG CSV validation, replay simulation, "
        "and teaching content. No private EEG data or model artefacts are loaded."
    ),
    docs_url="/docs" if settings.enable_docs else None,
    redoc_url="/redoc" if settings.enable_docs else None,
)
configure_security(app)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return a lightweight service health response."""

    return HealthResponse(
        status="ok",
        service=settings.service_name,
        version=settings.version,
        mode=settings.wissai_mode,
    )


@app.get("/ready", response_model=ReadinessResponse)
def ready() -> ReadinessResponse:
    """Return readiness checks for public-safe runtime dependencies."""

    return readiness_response(settings)


@app.get("/api/v1/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    """Return supported public API metadata."""

    return metadata_response()


@app.post("/api/v1/validate-csv", response_model=CSVValidationResponse)
def validate_csv(request: CSVTextRequest) -> CSVValidationResponse:
    """Validate CSV text against the public EEG schema."""

    return validate_csv_text(request.csv_text, settings)


@app.post("/api/v1/window", response_model=WindowResponse)
def window(request: WindowRequest) -> WindowResponse:
    """Create a windowing summary without returning raw EEG rows."""

    validation, window_count = create_window_summary(
        request.csv_text,
        window_size=request.window_size,
        step_size=request.step_size,
        settings=settings,
    )
    return WindowResponse(
        validation=validation,
        window_size=request.window_size,
        step_size=request.step_size,
        window_count=window_count,
    )


@app.post("/api/v1/replay", response_model=ReplayResponse)
def replay(request: ReplayRequest) -> ReplayResponse:
    """Run public-safe CSV replay with demo predictor or dry-run mode."""

    try:
        return run_public_replay(
            csv_text=request.csv_text,
            confidence_threshold=request.confidence_threshold,
            window_size=request.window_size,
            step_size=request.step_size,
            max_windows=request.max_windows,
            dry_run=request.dry_run,
            feature_set=request.feature_set,
            settings=settings,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/teaching/lessons", response_model=TeachingLessonsResponse)
def teaching_lessons() -> dict[str, object]:
    """Return public teaching lesson metadata."""

    return teaching_lessons_response()
