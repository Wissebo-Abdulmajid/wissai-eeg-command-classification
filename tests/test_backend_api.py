"""FastAPI API tests for the public WissAI backend."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app

SAMPLE_CSV_PATH = Path(__file__).resolve().parents[1] / "Data" / "sample" / "sample_eeg.csv"


def _sample_csv_text() -> str:
    return SAMPLE_CSV_PATH.read_text(encoding="utf-8")


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "wissai-api"
    assert payload["mode"] == "public_classroom"


def test_ready_endpoint_checks_public_dependencies() -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    payload = response.json()
    assert payload["ready"] is True
    assert payload["checks"]["sample_csv"]["ok"] is True
    assert payload["checks"]["core_package"]["ok"] is True
    assert payload["checks"]["demo_predictor"]["ok"] is True


def test_metadata_endpoint_describes_public_boundary() -> None:
    response = client.get("/api/v1/metadata")

    assert response.status_code == 200
    payload = response.json()
    assert payload["supported_eeg_columns"] == ["Timestamp", "TP9", "AF7", "AF8", "TP10"]
    assert "channel_stats_28" in payload["supported_feature_sets"]
    assert "public_classroom" in payload["modes_available"]
    assert any("No private EEG data" in limitation for limitation in payload["limitations"])


def test_validate_csv_accepts_synthetic_sample() -> None:
    response = client.post("/api/v1/validate-csv", json={"csv_text": _sample_csv_text()})

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is True
    assert payload["errors"] == []
    assert payload["row_count"] > 0
    assert payload["columns"] == ["Timestamp", "TP9", "AF7", "AF8", "TP10"]


def test_invalid_csv_is_handled_cleanly() -> None:
    response = client.post("/api/v1/validate-csv", json={"csv_text": "Timestamp,TP9\n0,1\n"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is False
    assert "Missing required column" in payload["errors"][0]


def test_window_endpoint_returns_counts_without_raw_rows() -> None:
    response = client.post(
        "/api/v1/window",
        json={"csv_text": _sample_csv_text(), "window_size": 40, "step_size": 20},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["validation"]["valid"] is True
    assert payload["window_size"] == 40
    assert payload["step_size"] == 20
    assert payload["window_count"] > 0
    assert "rows" not in payload


def test_replay_endpoint_uses_demo_predictor_and_excludes_raw_rows() -> None:
    response = client.post(
        "/api/v1/replay",
        json={
            "csv_text": _sample_csv_text(),
            "confidence_threshold": 0.4,
            "window_size": 40,
            "step_size": 20,
            "max_windows": 2,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["is_demo_predictor"] is True
    assert payload["summary"]["total_predictions"] == 2
    assert payload["events"]
    assert all("probabilities" not in event for event in payload["events"])
    assert all("rows" not in event for event in payload["events"])
    assert all("raw" not in event for event in payload["events"])
    assert all("TP9" not in str(event) for event in payload["events"])


def test_replay_endpoint_rejects_invalid_csv() -> None:
    response = client.post(
        "/api/v1/replay",
        json={"csv_text": "Timestamp,TP9\n0,1\n", "max_windows": 1},
    )

    assert response.status_code == 400
    assert "Missing required column" in response.json()["detail"]


def test_teaching_lessons_endpoint() -> None:
    response = client.get("/api/v1/teaching/lessons")

    assert response.status_code == 200
    payload = response.json()
    lesson_ids = {lesson["lesson_id"] for lesson in payload["lessons"]}
    assert "eeg_csv_anatomy" in lesson_ids
    assert "replay_mode_inference" in lesson_ids
