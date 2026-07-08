"""Streamlit app for the productionised WissAI inference demo."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.config import DEFAULT_STEP, DEFAULT_WINDOW_SIZE, KNOWN_DATASET_LABELS  # noqa: E402
from wissai.data_schema import validate_eeg_dataframe  # noqa: E402
from wissai.evaluation import (  # noqa: E402
    classification_report_dataframe,
    confusion_matrix_dataframe,
)
from wissai.inference import predict_windows  # noqa: E402
from wissai.model_loader import (  # noqa: E402
    ArtifactBundle,
    ArtifactError,
    find_default_artifacts,
    load_keras_model,
    load_labels,
    load_optional_array,
)
from wissai.preprocessing import create_windows  # noqa: E402


def _relative(path: Path | None) -> str:
    if path is None:
        return "Not found"
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


@st.cache_data(show_spinner=False)
def _discover_artifacts() -> ArtifactBundle:
    return find_default_artifacts()


@st.cache_resource(show_spinner="Loading Keras model...")
def _load_model(model_path: str):
    return load_keras_model(Path(model_path))


@st.cache_data(show_spinner=False)
def _load_labels(labels_path: str) -> list[str]:
    return load_labels(Path(labels_path))


@st.cache_data(show_spinner=False)
def _load_array(path: str | None) -> np.ndarray | None:
    return load_optional_array(Path(path)) if path else None


def _model_expected_window_shape(model) -> tuple[int, int] | None:
    input_shape = getattr(model, "input_shape", None)
    if isinstance(input_shape, list):
        input_shape = input_shape[0]
    if not input_shape or len(input_shape) < 3:
        return None
    trailing_shape = input_shape[-2:]
    if None in trailing_shape:
        return None
    return int(trailing_shape[0]), int(trailing_shape[1])


def _prediction_table(predictions: list[dict[str, object]]) -> pd.DataFrame:
    rows = []
    for index, prediction in enumerate(predictions):
        rows.append(
            {
                "window": index,
                "predicted_label": prediction["predicted_label"],
                "confidence": prediction["confidence"],
            }
        )
    return pd.DataFrame(rows)


def _probability_dataframe(prediction: dict[str, object]) -> pd.DataFrame:
    probabilities = prediction["probabilities"]
    if not isinstance(probabilities, dict):
        return pd.DataFrame()
    rows = [
        {"label": label, "probability": probability} for label, probability in probabilities.items()
    ]
    return pd.DataFrame(rows).sort_values("probability", ascending=False).reset_index(drop=True)


def _render_header() -> None:
    st.title("WissAI: EEG Command Classification Demo")
    st.caption("Research prototype with productionised inference workflow")
    st.info(
        "This is not a medical device and does not currently perform real-time EEG streaming. "
        "The current app works with saved demo artefacts and uploaded EEG CSV files."
    )


def _render_overview() -> None:
    st.header("Project Overview")
    st.write(
        "WissAI explores classification of EEG command patterns captured from channels such as "
        "TP9, AF7, AF8, and TP10. The project includes research notebooks, a local historical "
        "10-command CSV dataset where release-approved, and a saved four-class inference artefact "
        "for `go`, `no`, `stop`, and `yes`."
    )
    st.write(
        "The production target for this portfolio version is an honest offline "
        "CSV/sample inference workflow plus a research evaluation dashboard. "
        "Real-time Muse-style streaming is future work."
    )


def _render_artifact_error(error: ArtifactError) -> None:
    st.header("Model Artefact Status")
    st.error(str(error))
    st.warning(
        "Model artefacts are intentionally ignored by Git unless explicitly promoted. "
        "Add documented artefacts or an external download step before expecting "
        "a fresh clone to run."
    )


def _load_runtime_artifacts():
    artifacts = _discover_artifacts()
    labels = _load_labels(str(artifacts.labels_path))
    model = _load_model(str(artifacts.model_path))
    x_test = _load_array(str(artifacts.x_test_path) if artifacts.x_test_path else None)
    y_test = _load_array(str(artifacts.y_test_path) if artifacts.y_test_path else None)
    expected_shape = _model_expected_window_shape(model)
    return artifacts, labels, model, x_test, y_test, expected_shape


def _render_artifact_status(
    artifacts: ArtifactBundle,
    labels: list[str],
    expected_shape: tuple[int, int] | None,
) -> None:
    st.header("Model Artefact Status")
    artefact_rows = [
        {"artefact": "model", "path": _relative(artifacts.model_path)},
        {"artefact": "labels", "path": _relative(artifacts.labels_path)},
        {"artefact": "saved X test", "path": _relative(artifacts.x_test_path)},
        {"artefact": "saved y test", "path": _relative(artifacts.y_test_path)},
    ]
    st.dataframe(pd.DataFrame(artefact_rows), hide_index=True, use_container_width=True)

    for warning in artifacts.warnings:
        st.warning(warning)

    cols = st.columns(3)
    cols[0].metric("Model labels", len(labels))
    cols[1].metric("Known dataset labels", len(KNOWN_DATASET_LABELS))
    cols[2].metric(
        "Expected window shape",
        "Unknown" if expected_shape is None else f"{expected_shape[0]} x {expected_shape[1]}",
    )

    if set(labels) != set(KNOWN_DATASET_LABELS):
        st.warning(
            "The loaded model labels do not cover the full 10-command dataset. "
            f"Loaded labels: {', '.join(labels)}."
        )


def _render_demo_inference(model, x_test: np.ndarray | None, labels: list[str]) -> None:
    st.header("Demo Inference")
    if x_test is None:
        st.warning("Saved demo input array was not found, so sample inference is unavailable.")
        return

    sample_index = st.slider("Saved demo sample", 0, int(len(x_test) - 1), 0)
    predictions = predict_windows(model, x_test[[sample_index]], labels)
    if not predictions:
        return

    prediction = predictions[0]
    left, right = st.columns([1, 2])
    left.metric("Predicted command", str(prediction["predicted_label"]))
    left.metric("Confidence", f"{float(prediction['confidence']):.2%}")
    right.dataframe(_probability_dataframe(prediction), hide_index=True, use_container_width=True)


def _render_csv_upload(
    model,
    labels: list[str],
    expected_shape: tuple[int, int] | None,
) -> None:
    st.header("CSV Upload Inference")
    st.write(
        "Upload a CSV with columns `Timestamp`, `TP9`, `AF7`, `AF8`, and `TP10`. "
        "The current CSV path uses minimal inference-time windowing only; "
        "it may not fully reproduce "
        "the original notebook training preprocessing until the methodology is formalised."
    )
    uploaded_file = st.file_uploader("Upload EEG CSV", type=["csv"])

    if uploaded_file is None:
        return

    try:
        uploaded_df = pd.read_csv(uploaded_file)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not read CSV: {exc}")
        return

    is_valid, errors = validate_eeg_dataframe(uploaded_df)
    if not is_valid:
        for error in errors:
            st.error(error)
        return

    windows = create_windows(uploaded_df, window_size=DEFAULT_WINDOW_SIZE, step=DEFAULT_STEP)
    st.metric("Created windows", len(windows))

    if len(windows) == 0:
        st.warning(
            f"The uploaded CSV has fewer than {DEFAULT_WINDOW_SIZE} usable rows, "
            "so no inference windows could be created."
        )
        return

    if expected_shape is not None and tuple(windows.shape[1:]) != expected_shape:
        st.error(
            "The created CSV windows do not match the model input shape: "
            f"created {tuple(windows.shape[1:])}, expected {expected_shape}."
        )
        return

    try:
        uploaded_predictions = predict_windows(model, windows, labels)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not run inference: {exc}")
        return

    prediction_df = _prediction_table(uploaded_predictions)
    distribution = (
        prediction_df["predicted_label"]
        .value_counts()
        .rename_axis("predicted_label")
        .reset_index(name="windows")
    )
    st.subheader("Predicted Command Distribution")
    st.dataframe(distribution, hide_index=True, use_container_width=True)
    st.subheader("Confidence Summary")
    st.dataframe(
        prediction_df["confidence"].describe().to_frame("confidence"),
        use_container_width=True,
    )
    st.subheader("First Predictions")
    st.dataframe(prediction_df.head(10), hide_index=True, use_container_width=True)


def _render_evaluation(
    model,
    x_test: np.ndarray | None,
    y_test: np.ndarray | None,
    labels: list[str],
) -> None:
    st.header("Evaluation Dashboard")
    if x_test is None or y_test is None:
        st.warning(
            "Saved evaluation arrays were not found, so the evaluation dashboard is unavailable."
        )
        return

    st.write(
        "These metrics are computed from saved demo/evaluation arrays bundled with the local "
        "artefacts. They are not live production benchmarks."
    )
    y_pred_probs = np.asarray(model.predict(x_test, verbose=0))
    y_pred = np.argmax(y_pred_probs, axis=1)
    cm_df = confusion_matrix_dataframe(y_test, y_pred, labels)
    report_df = classification_report_dataframe(y_test, y_pred, labels)

    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(cm_df, annot=True, fmt="d", cmap="Blues", ax=ax)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    st.pyplot(fig)
    st.dataframe(report_df.style.format(precision=3), use_container_width=True)


def _render_limitations_and_roadmap() -> None:
    st.header("Limitations")
    st.markdown(
        """
- The current app artefact appears to support four labels only: `go`, `no`, `stop`, and `yes`.
- The repository data contains 10 command labels, but a validated 10-command model
  is not yet evidenced.
- Real-time EEG acquisition and streaming inference are not implemented in this app.
- EEG signals vary by subject, device placement, session, and noise conditions.
- CSV upload inference uses minimal windowing and must be aligned with the final training
  pipeline before reliability claims.
- This project is not clinical-grade and is not intended for medical or assistive-device use.
"""
    )

    st.header("Roadmap")
    st.markdown(
        """
- Formalise a reproducible training pipeline.
- Train and evaluate a documented 10-command model if supported by the data.
- Add model registry metadata, checksums, and a model card.
- Add tests, linting, CI, and deployment documentation.
- Package a demo deployment for Streamlit Community Cloud or Hugging Face Spaces.
- Explore optional future real-time Muse-style streaming after the offline workflow is validated.
"""
    )


def main() -> None:
    st.set_page_config(page_title="WissAI EEG Command Classification", layout="wide")
    _render_header()
    _render_overview()

    try:
        artifacts, labels, model, x_test, y_test, expected_shape = _load_runtime_artifacts()
    except ArtifactError as exc:
        _render_artifact_error(exc)
        st.stop()

    _render_artifact_status(artifacts, labels, expected_shape)
    _render_demo_inference(model, x_test, labels)
    _render_csv_upload(model, labels, expected_shape)
    _render_evaluation(model, x_test, y_test, labels)
    _render_limitations_and_roadmap()


if __name__ == "__main__":
    main()
