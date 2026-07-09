"""Streamlit dashboard for the public WissAI inference demo."""

from __future__ import annotations

import sys
from html import escape
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.config import (  # noqa: E402
    DEFAULT_STEP,
    DEFAULT_WINDOW_SIZE,
    EEG_CHANNELS,
    EXPECTED_EEG_COLUMNS,
    KNOWN_DATASET_LABELS,
)
from wissai.data_schema import validate_eeg_dataframe  # noqa: E402
from wissai.evaluation import (  # noqa: E402
    classification_report_dataframe,
    confusion_matrix_dataframe,
)
from wissai.features import extract_features_for_windows  # noqa: E402
from wissai.inference import predict_windows  # noqa: E402
from wissai.model_loader import (  # noqa: E402
    ArtifactBundle,
    ArtifactError,
    find_default_artifacts,
    load_keras_model,
    load_labels,
    load_optional_array,
)
from wissai.predictors import DemoPredictor  # noqa: E402
from wissai.preprocessing import create_windows  # noqa: E402
from wissai.realtime import ReplaySessionConfig, run_replay_session  # noqa: E402
from wissai.teaching import (  # noqa: E402
    confidence_threshold_tradeoff_table,
    explain_metric,
    get_teaching_lessons,
    learning_path,
    split_strategy_comparison,
)

SAMPLE_CSV_PATH = PROJECT_ROOT / "Data" / "sample" / "sample_eeg.csv"
IMPROVEMENT_SUMMARY_PATH = (
    PROJECT_ROOT / "docs" / "experiments" / "private_10_command_improvement_summary.md"
)
REPRODUCIBILITY_NOTE_PATH = (
    PROJECT_ROOT / "docs" / "experiments" / "private_10_command_reproducibility_note.md"
)


def _relative(path: Path | None) -> str:
    if path is None:
        return "Not found"
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def _chip(label: str, tone: str = "neutral") -> str:
    tones = {
        "neutral": ("#334155", "#f8fafc", "#cbd5e1"),
        "success": ("#166534", "#f0fdf4", "#bbf7d0"),
        "warning": ("#92400e", "#fffbeb", "#fde68a"),
        "info": ("#075985", "#f0f9ff", "#bae6fd"),
    }
    colour, background, border = tones.get(tone, tones["neutral"])
    return (
        f'<span class="status-chip" style="color:{colour};background:{background};'
        f'border-color:{border};">{escape(label)}</span>'
    )


def _card(title: str, body: str, chip: str | None = None, tone: str = "neutral") -> None:
    chip_markup = _chip(chip, tone) if chip else ""
    st.markdown(
        f"""
        <div class="surface-card">
            <div class="card-kicker">{chip_markup}</div>
            <h3>{escape(title)}</h3>
            <p>{escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _metric_card(title: str, value: str, detail: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">{escape(title)}</div>
            <div class="metric-value">{escape(value)}</div>
            <div class="metric-detail">{escape(detail)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _apply_page_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }
        .hero {
            border: 1px solid #dbe4ef;
            border-radius: 8px;
            padding: 28px 30px;
            background:
                linear-gradient(135deg, rgba(248,250,252,0.98), rgba(236,253,245,0.86));
            margin-bottom: 18px;
        }
        .hero h1 {
            margin: 0 0 8px 0;
            font-size: 2.35rem;
            letter-spacing: 0;
            color: #0f172a;
        }
        .hero p {
            margin: 0 0 16px 0;
            color: #475569;
            font-size: 1.04rem;
            line-height: 1.58;
            max-width: 820px;
        }
        .status-chip {
            display: inline-block;
            border: 1px solid;
            border-radius: 999px;
            padding: 4px 10px;
            margin: 0 6px 6px 0;
            font-size: 0.78rem;
            font-weight: 650;
            white-space: nowrap;
        }
        .surface-card,
        .metric-card {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            background: #ffffff;
            padding: 18px 18px 16px;
            min-height: 132px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .surface-card h3 {
            margin: 7px 0 8px 0;
            font-size: 1.02rem;
            color: #0f172a;
        }
        .surface-card p,
        .metric-detail {
            margin: 0;
            color: #64748b;
            line-height: 1.48;
            font-size: 0.94rem;
        }
        .card-kicker {
            min-height: 28px;
        }
        .metric-title {
            color: #64748b;
            font-size: 0.82rem;
            font-weight: 650;
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }
        .metric-value {
            color: #0f172a;
            font-size: 1.85rem;
            font-weight: 760;
            margin: 6px 0 4px;
            letter-spacing: 0;
        }
        .section-note {
            color: #64748b;
            font-size: 0.98rem;
            line-height: 1.55;
        }
        .footer {
            color: #64748b;
            border-top: 1px solid #e2e8f0;
            padding-top: 18px;
            margin-top: 24px;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def _discover_artifacts() -> ArtifactBundle:
    return find_default_artifacts()


@st.cache_resource(show_spinner="Loading local Keras artefact...")
def _load_model(model_path: str) -> Any:
    return load_keras_model(Path(model_path))


@st.cache_data(show_spinner=False)
def _load_labels(labels_path: str) -> list[str]:
    return load_labels(Path(labels_path))


@st.cache_data(show_spinner=False)
def _load_array(path: str | None) -> np.ndarray | None:
    return load_optional_array(Path(path)) if path else None


@st.cache_data(show_spinner=False)
def _load_sample_dataframe() -> pd.DataFrame:
    return pd.read_csv(SAMPLE_CSV_PATH)


def _model_expected_window_shape(model: Any) -> tuple[int, int] | None:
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
    return pd.DataFrame(
        [
            {
                "window": index,
                "predicted_label": prediction["predicted_label"],
                "confidence": prediction["confidence"],
            }
            for index, prediction in enumerate(predictions)
        ]
    )


def _replay_events_dataframe(events: list[Any]) -> pd.DataFrame:
    rows = []
    for event in events:
        rows.append(
            {
                "event_type": event.event_type,
                "window": event.window_index,
                "timestamp_start": event.timestamp_start,
                "timestamp_end": event.timestamp_end,
                "predicted_label": event.predicted_label,
                "confidence": event.confidence,
                "accepted": event.accepted,
                "reason": event.reason,
            }
        )
    return pd.DataFrame(rows)


def _probability_dataframe(prediction: dict[str, object]) -> pd.DataFrame:
    probabilities = prediction["probabilities"]
    if not isinstance(probabilities, dict):
        return pd.DataFrame()
    return (
        pd.DataFrame(
            [
                {"label": label, "probability": probability}
                for label, probability in probabilities.items()
            ]
        )
        .sort_values("probability", ascending=False)
        .reset_index(drop=True)
    )


def _load_runtime_artifacts():
    try:
        artifacts = _discover_artifacts()
        labels = _load_labels(str(artifacts.labels_path))
        model = _load_model(str(artifacts.model_path))
        x_test = _load_array(str(artifacts.x_test_path) if artifacts.x_test_path else None)
        y_test = _load_array(str(artifacts.y_test_path) if artifacts.y_test_path else None)
        expected_shape = _model_expected_window_shape(model)
    except ArtifactError as exc:
        return None, [], None, None, None, None, exc

    return artifacts, labels, model, x_test, y_test, expected_shape, None


def _render_sidebar(labels: list[str], artifact_error: ArtifactError | None) -> None:
    st.sidebar.title("WissAI")
    st.sidebar.caption("Offline EEG command-classification demo")
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Release posture**")
    st.sidebar.markdown(_chip("Synthetic public sample", "success"), unsafe_allow_html=True)
    st.sidebar.markdown(_chip("Raw EEG kept private", "warning"), unsafe_allow_html=True)
    st.sidebar.markdown(_chip("No live streaming", "info"), unsafe_allow_html=True)

    st.sidebar.markdown("**Local artefacts**")
    if artifact_error is None:
        st.sidebar.success(f"Model available: {len(labels)} labels")
    else:
        st.sidebar.info("Model binaries are not bundled in the public repo.")

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "This dashboard is a portfolio demo, not a medical or assistive communication product."
    )


def _render_header(artifact_error: ArtifactError | None) -> None:
    model_chip = (
        _chip("Local model available", "success")
        if artifact_error is None
        else _chip("Public checkout: no model binaries", "warning")
    )
    st.markdown(
        f"""
        <section class="hero">
            <h1>WissAI: EEG Command Classification Demo</h1>
            <p>
                A research prototype for classifying command-like EEG patterns from structured CSV
                recordings. The public release demonstrates schema validation, deterministic
                windowing, optional local model inference, and transparent limitations.
            </p>
            {_chip("Offline CSV workflow", "info")}
            {_chip("Synthetic sample data", "success")}
            {_chip("Not real-time", "warning")}
            {_chip("Not medical", "warning")}
            {model_chip}
        </section>
        """,
        unsafe_allow_html=True,
    )


def _render_overview(labels: list[str], artifact_error: ArtifactError | None) -> None:
    st.subheader("Project Snapshot")
    st.markdown(
        """
        <p class="section-note">
        WissAI keeps the public release deliberately narrow: a clean Streamlit dashboard, reusable
        Python modules, tests, CI, governance docs, and a synthetic CSV sample. Raw EEG recordings
        and model binaries are private or local unless explicitly approved for release.
        </p>
        """,
        unsafe_allow_html=True,
    )

    sample_rows = "Unavailable"
    if SAMPLE_CSV_PATH.exists():
        sample_rows = str(len(_load_sample_dataframe()))

    metrics = st.columns(4)
    with metrics[0]:
        _metric_card("Required channels", "4", "TP9, AF7, AF8, TP10")
    with metrics[1]:
        _metric_card("Window shape", f"{DEFAULT_WINDOW_SIZE} x 4", f"Step size {DEFAULT_STEP}")
    with metrics[2]:
        _metric_card("Public sample", sample_rows, "Synthetic rows")
    with metrics[3]:
        value = str(len(labels)) if artifact_error is None else "Optional"
        detail = "Loaded locally" if artifact_error is None else "Not bundled"
        _metric_card("Model labels", value, detail)

    st.divider()
    left, middle, right = st.columns(3)
    with left:
        _card(
            "What it does",
            "Validates EEG-style CSV files, creates fixed-size windows, and runs inference when "
            "compatible local artefacts are available.",
            "Implemented",
            "success",
        )
    with middle:
        _card(
            "What ships publicly",
            "Code, tests, CI, governance docs, and a synthetic sample CSV. Raw EEG and model "
            "binaries stay out of the public repository.",
            "Public-safe",
            "info",
        )
    with right:
        _card(
            "What is future work",
            "A reproducible training pipeline, approved artefact hosting, full 10-command model "
            "alignment, and live EEG streaming.",
            "Roadmap",
            "warning",
        )

    st.divider()
    _render_research_results()


def _render_research_results() -> None:
    summary_doc = _relative(IMPROVEMENT_SUMMARY_PATH)
    reproducibility_note = _relative(REPRODUCIBILITY_NOTE_PATH)
    with st.container(border=True):
        st.subheader("Research Results")
        st.markdown(
            """
            Private grouped-CV experiments show useful signal for 10-command EEG classification.
            The promoted private replay-compatible registry baseline reaches macro F1 around
            `0.67`. An earlier exploratory grouped-CV run reached around `0.73`, but metrics are
            fold-sensitive because the private dataset is small. Raw EEG remains private, and this
            is not production reliability, clinical readiness, assistive readiness, or real-time
            hardware evidence.
            """
        )
        cols = st.columns(3)
        cols[0].metric("Promoted macro F1", "~0.67", "Replay-compatible private baseline")
        cols[1].metric("Exploratory macro F1", "~0.73", "Fold-sensitive grouped CV")
        cols[2].metric("Raw EEG", "Private", "Synthetic public sample only")
        st.markdown(
            f"[Read the aggregate improvement summary]({summary_doc}) and "
            f"[reproducibility note]({reproducibility_note})."
        )


def _render_artifact_panel(
    artifacts: ArtifactBundle | None,
    labels: list[str],
    expected_shape: tuple[int, int] | None,
    artifact_error: ArtifactError | None,
) -> None:
    if artifact_error is not None:
        with st.container(border=True):
            st.subheader("Local Model Artefacts")
            st.info(
                "The public repository intentionally ships without private model binaries or NumPy "
                "evaluation arrays. That keeps the release lightweight and avoids publishing "
                "artefacts without provenance."
            )
            st.caption(f"Loader message: {artifact_error}")

            left, right = st.columns(2)
            with left:
                st.markdown("**Available in this checkout**")
                st.markdown(
                    "- CSV schema validation\n"
                    "- Synthetic sample upload flow\n"
                    "- Window creation\n"
                    "- Tests and CI\n"
                    "- Methodology and governance docs"
                )
            with right:
                st.markdown("**Requires approved local artefacts**")
                st.markdown(
                    "- Saved-sample prediction\n"
                    "- CSV inference predictions\n"
                    "- Confusion matrix\n"
                    "- Classification report"
                )
        return

    if artifacts is None:
        return

    with st.container(border=True):
        st.subheader("Model Artefact Status")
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
        cols[1].metric("Known research labels", len(KNOWN_DATASET_LABELS))
        cols[2].metric(
            "Expected window shape",
            "Unknown" if expected_shape is None else f"{expected_shape[0]} x {expected_shape[1]}",
        )

        if set(labels) != set(KNOWN_DATASET_LABELS):
            st.warning(
                "The loaded model labels do not cover the full historical 10-command dataset. "
                f"Loaded labels: {', '.join(labels)}."
            )


def _render_demo_inference(
    model: Any | None,
    x_test: np.ndarray | None,
    labels: list[str],
) -> None:
    st.subheader("Saved Sample Inference")
    if model is None:
        st.info(
            "Saved-sample prediction is disabled because the public checkout has no model "
            "binaries. "
            "Use the Upload CSV tab to validate the synthetic sample and inspect windowing."
        )
        return

    if x_test is None:
        st.warning("Saved demo input array was not found, so sample inference is unavailable.")
        return

    sample_index = st.slider("Saved demo sample", 0, int(len(x_test) - 1), 0)
    predictions = predict_windows(model, x_test[[sample_index]], labels)
    if not predictions:
        st.warning("No prediction was returned for the selected saved sample.")
        return

    prediction = predictions[0]
    left, right = st.columns([1, 2])
    left.metric("Predicted command", str(prediction["predicted_label"]))
    left.metric("Confidence", f"{float(prediction['confidence']):.2%}")

    probability_df = _probability_dataframe(prediction)
    right.dataframe(probability_df, hide_index=True, use_container_width=True)
    right.bar_chart(probability_df.set_index("label"))


def _get_upload_dataframe(source: str) -> pd.DataFrame | None:
    if source == "Synthetic sample":
        if not SAMPLE_CSV_PATH.exists():
            st.error("Synthetic sample CSV is missing from Data/sample/sample_eeg.csv.")
            return None
        st.caption(f"Loaded public sample: {_relative(SAMPLE_CSV_PATH)}")
        return _load_sample_dataframe()

    uploaded_file = st.file_uploader("Upload EEG CSV", type=["csv"])
    if uploaded_file is None:
        st.info("Upload a CSV or switch to the synthetic sample to test validation immediately.")
        return None

    try:
        return pd.read_csv(uploaded_file)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not read CSV: {exc}")
        return None


def _render_csv_upload(
    model: Any | None,
    labels: list[str],
    expected_shape: tuple[int, int] | None,
) -> None:
    st.subheader("CSV Validation And Windowing")
    st.markdown(
        """
        <p class="section-note">
        Use the bundled synthetic sample or upload a CSV with the required EEG columns. Validation
        and windowing are available without model artefacts; predictions require an approved local
        model.
        </p>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Required schema", expanded=False):
        st.dataframe(
            pd.DataFrame(
                {
                    "column": EXPECTED_EEG_COLUMNS,
                    "required": [True] * len(EXPECTED_EEG_COLUMNS),
                    "notes": [
                        "numeric or ordered sample index",
                        "numeric EEG channel",
                        "numeric EEG channel",
                        "numeric EEG channel",
                        "numeric EEG channel",
                    ],
                }
            ),
            hide_index=True,
            use_container_width=True,
        )

    source = st.radio(
        "Input source",
        ["Synthetic sample", "Upload CSV"],
        horizontal=True,
        help="The synthetic sample is public-safe and exists only for validation/windowing checks.",
    )
    uploaded_df = _get_upload_dataframe(source)
    if uploaded_df is None:
        return

    is_valid, errors = validate_eeg_dataframe(uploaded_df)
    if not is_valid:
        st.error("CSV validation failed.")
        for error in errors:
            st.write(f"- {error}")
        return

    st.success("CSV schema is valid.")
    columns = st.columns(3)
    columns[0].metric("Rows", len(uploaded_df))
    columns[1].metric("Columns", len(uploaded_df.columns))
    columns[2].metric("Required channels", 4)

    preview = uploaded_df.head(8)
    st.dataframe(preview, use_container_width=True)

    windows = create_windows(uploaded_df, window_size=DEFAULT_WINDOW_SIZE, step=DEFAULT_STEP)
    st.metric("Created windows", len(windows))

    if len(windows) == 0:
        st.warning(
            f"The CSV has fewer than {DEFAULT_WINDOW_SIZE} usable rows, so no inference windows "
            "could be created."
        )
        return

    if model is None:
        st.info(
            "Windowing succeeded. Predictions are unavailable in the public checkout because model "
            "binaries are intentionally not bundled."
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
    left, right = st.columns([1, 1])
    with left:
        st.markdown("**Predicted command distribution**")
        st.dataframe(distribution, hide_index=True, use_container_width=True)
    with right:
        st.markdown("**Confidence summary**")
        st.dataframe(
            prediction_df["confidence"].describe().to_frame("confidence"),
            use_container_width=True,
        )
    st.markdown("**First predictions**")
    st.dataframe(prediction_df.head(10), hide_index=True, use_container_width=True)


def _render_replay_session() -> None:
    st.subheader("Replay Session")
    st.markdown(
        """
        <p class="section-note">
        Replay mode streams the public synthetic CSV through the same shape of runtime pipeline
        expected for future device adapters: row stream, window buffer, feature extraction,
        predictor interface, confidence policy, and session events.
        </p>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 2])
    with left:
        st.markdown("**Input**")
        st.caption(f"Public sample: {_relative(SAMPLE_CSV_PATH)}")
        mode = st.radio(
            "Mode",
            ["Dry run", "Demo predictor"],
            horizontal=False,
            help="Dry run emits windows only. Demo predictor emits simulated predictions.",
        )
        feature_set = st.selectbox(
            "Feature set",
            ["channel_stats_28", "extended_stats", "flattened_window"],
            index=0,
        )
        window_size = st.number_input(
            "Window size",
            min_value=4,
            max_value=200,
            value=DEFAULT_WINDOW_SIZE,
            step=1,
        )
        step_size = st.number_input(
            "Step size",
            min_value=1,
            max_value=200,
            value=DEFAULT_STEP,
            step=1,
        )
        confidence_threshold = st.slider(
            "Confidence threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.5,
            step=0.05,
        )
        max_windows_input = st.number_input(
            "Max windows",
            min_value=0,
            max_value=1000,
            value=10,
            step=1,
            help="Use 0 for no explicit limit.",
        )
        run_clicked = st.button("Run replay session", type="primary")

    with right:
        status_cols = st.columns(3)
        with status_cols[0]:
            _metric_card("Runtime source", "CSV", "Replay stream, not hardware")
        with status_cols[1]:
            _metric_card("Predictor path", "Interface", "Demo or future approved model")
        with status_cols[2]:
            _metric_card("Raw EEG", "Private", "Session logs omit raw rows")

        st.info(
            "Local artefact model loading is not implemented in this replay tab yet. Private "
            "models can be integrated later through the predictor interface after provenance, "
            "feature parity, and release boundaries are documented."
        )

        if not run_clicked:
            st.caption("Configure the replay session and run it to inspect events.")
            return

        predictor = DemoPredictor() if mode == "Demo predictor" else None
        config = ReplaySessionConfig(
            window_size=int(window_size),
            step_size=int(step_size),
            feature_set=feature_set,
            confidence_threshold=float(confidence_threshold),
            max_windows=(None if int(max_windows_input) == 0 else int(max_windows_input)),
            dry_run=(mode == "Dry run"),
            predictor_name="DemoPredictor" if mode == "Demo predictor" else "none",
        )

        try:
            summary, events = run_replay_session(
                SAMPLE_CSV_PATH,
                predictor=predictor,
                config=config,
            )
        except ValueError as exc:
            st.error(str(exc))
            return

        if mode == "Demo predictor":
            st.warning("Demo predictor only; not a trained EEG model.")

        metric_cols = st.columns(5)
        metric_cols[0].metric("Windows", summary.total_windows)
        metric_cols[1].metric("Predictions", summary.total_predictions)
        metric_cols[2].metric("Accepted", summary.accepted_predictions)
        metric_cols[3].metric("Rejected", summary.rejected_predictions)
        metric_cols[4].metric("Accepted rate", f"{summary.accepted_rate:.0%}")

        confidence_text = (
            "N/A" if summary.mean_confidence is None else f"{summary.mean_confidence:.2%}"
        )
        st.metric("Mean confidence", confidence_text)

        chart_left, chart_right = st.columns(2)
        with chart_left:
            st.markdown("**Label distribution**")
            if summary.label_counts:
                st.bar_chart(pd.Series(summary.label_counts, name="windows"))
            else:
                st.caption("No predictions in dry-run mode.")
        with chart_right:
            st.markdown("**Accepted label distribution**")
            if summary.accepted_label_counts:
                st.bar_chart(pd.Series(summary.accepted_label_counts, name="accepted"))
            else:
                st.caption("No accepted predictions.")

        st.markdown("**Session events**")
        st.dataframe(
            _replay_events_dataframe(events),
            hide_index=True,
            use_container_width=True,
        )

        st.caption(
            "This replay session simulates runtime architecture only. It is not live EEG hardware, "
            "not a medical or assistive communication claim, and not production reliability "
            "evidence."
        )


def _render_evaluation(
    model: Any | None,
    x_test: np.ndarray | None,
    y_test: np.ndarray | None,
    labels: list[str],
) -> None:
    st.subheader("Evaluation Dashboard")
    if model is None:
        st.info(
            "Evaluation is disabled in the public checkout because model and evaluation arrays are "
            "not bundled. The tests still validate the evaluation helpers with deterministic data."
        )
        return

    if x_test is None or y_test is None:
        st.warning(
            "Saved evaluation arrays were not found, so the evaluation dashboard is unavailable."
        )
        return

    st.caption(
        "These metrics are computed from saved local arrays. They are not a public benchmark until "
        "the training pipeline, split, and artefact provenance are documented."
    )
    y_pred_probs = np.asarray(model.predict(x_test, verbose=0))
    y_pred = np.argmax(y_pred_probs, axis=1)
    cm_df = confusion_matrix_dataframe(y_test, y_pred, labels)
    report_df = classification_report_dataframe(y_test, y_pred, labels)

    left, right = st.columns([1, 1])
    with left:
        fig, ax = plt.subplots(figsize=(6, 4))
        image = ax.imshow(cm_df.to_numpy(), cmap="Blues")
        ax.set_xticks(np.arange(len(labels)), labels=labels, rotation=45, ha="right")
        ax.set_yticks(np.arange(len(labels)), labels=labels)
        for row_index in range(cm_df.shape[0]):
            for column_index in range(cm_df.shape[1]):
                ax.text(
                    column_index,
                    row_index,
                    str(int(cm_df.iloc[row_index, column_index])),
                    ha="center",
                    va="center",
                    color="#0f172a",
                )
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
        fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
        fig.tight_layout()
        st.pyplot(fig)
    with right:
        st.dataframe(report_df.style.format(precision=3), use_container_width=True)


def _render_methodology() -> None:
    st.subheader("Methodology")
    st.markdown(
        """
        <p class="section-note">
        The app intentionally separates productionised inference utilities from unfinished research
        work. Historical notebook experiments remain a source of context, but the public workflow is
        limited to the parts that are documented and testable.
        </p>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(4)
    steps = [
        ("1", "Validate", "Check required columns, numeric channels, empty files, and NaNs."),
        ("2", "Window", "Select TP9, AF7, AF8, TP10 and create deterministic 40 x 4 windows."),
        ("3", "Infer", "Run Keras model predictions only when approved local artefacts exist."),
        ("4", "Evaluate", "Compute confusion matrix/report from saved arrays when available."),
    ]
    for col, (number, title, body) in zip(cols, steps, strict=True):
        with col:
            _card(title, body, f"Step {number}", "info")

    st.divider()
    st.markdown("**Current engineering boundary**")
    st.markdown(
        "- Public sample data is synthetic.\n"
        "- Raw EEG recordings are private unless release-approved.\n"
        "- Real-time streaming is planned future work, not part of this release.\n"
        "- A reproducible training pipeline remains future work."
    )


def _render_teaching_mode() -> None:
    st.subheader("Teaching Mode")
    st.markdown(
        """
        <p class="section-note">
        Teaching Mode v2 is a structured ML and brain-analytics classroom view. It uses the public
        synthetic CSV to teach EEG file structure, validation, windowing, features, leakage-aware
        evaluation, replay-mode simulation, and responsible reporting. It does not use private EEG
        recordings or bundled model binaries.
        </p>
        """,
        unsafe_allow_html=True,
    )

    lessons = {lesson["lesson_id"]: lesson for lesson in get_teaching_lessons()}
    teaching_tabs = st.tabs(
        [
            "Learning Path",
            "Synthetic Lab",
            "Leakage & Metrics",
            "Confidence & Replay",
            "Student Exercises",
            "Lecturer Notes",
        ]
    )

    with teaching_tabs[0]:
        st.markdown("**Recommended class sequence**")
        path = learning_path()
        for row_start in range(0, len(path), 4):
            columns = st.columns(4)
            for column, step in zip(columns, path[row_start : row_start + 4], strict=False):
                with column:
                    _card(
                        str(step["title"]),
                        str(step["activity"]),
                        f"Step {step['order']}",
                        "info",
                    )

        st.markdown("**Lesson index**")
        lesson_frame = pd.DataFrame(
            [
                {
                    "lesson": lesson["title"],
                    "objective": lesson["objective"],
                    "student prompt": lesson["student_prompt"],
                }
                for lesson in lessons.values()
            ]
        )
        st.dataframe(lesson_frame, hide_index=True, use_container_width=True)

    with teaching_tabs[1]:
        st.markdown("**Interactive synthetic sample lab**")
        st.caption(
            "The sample CSV is synthetic. It is suitable for schema, windowing, plotting, and "
            "replay workflow teaching, not performance claims."
        )
        sample_df = _load_sample_dataframe()
        is_valid, errors = validate_eeg_dataframe(sample_df)
        windows = create_windows(sample_df, window_size=DEFAULT_WINDOW_SIZE, step=DEFAULT_STEP)

        lab_metrics = st.columns(5)
        lab_metrics[0].metric("Rows", len(sample_df))
        lab_metrics[1].metric("Columns", len(sample_df.columns))
        lab_metrics[2].metric("Required columns", len(EXPECTED_EEG_COLUMNS))
        lab_metrics[3].metric("Schema", "Valid" if is_valid else "Invalid")
        lab_metrics[4].metric("Windows", len(windows))

        left, right = st.columns([1.2, 1])
        with left:
            st.markdown("**First rows**")
            st.dataframe(sample_df.head(8), use_container_width=True)
        with right:
            st.markdown("**Required schema**")
            st.dataframe(
                pd.DataFrame(
                    {
                        "column": EXPECTED_EEG_COLUMNS,
                        "role": [
                            "sample order",
                            "EEG channel",
                            "EEG channel",
                            "EEG channel",
                            "EEG channel",
                        ],
                    }
                ),
                hide_index=True,
                use_container_width=True,
            )
            if errors:
                for error in errors:
                    st.error(error)
            else:
                st.success("Validation passed for the public synthetic sample.")

        feature_set = st.selectbox(
            "Feature set",
            ["channel_stats_28", "extended_stats", "flattened_window"],
            help="This changes only the teaching feature vector, not any public performance claim.",
        )
        feature_matrix = extract_features_for_windows(windows, feature_set=feature_set)
        feature_cols = st.columns(3)
        feature_cols[0].metric("Window tensor", str(tuple(windows.shape)))
        feature_cols[1].metric("Selected feature set", feature_set)
        feature_cols[2].metric("Feature matrix", str(tuple(feature_matrix.shape)))

        st.markdown("**Channel traces**")
        st.line_chart(sample_df.loc[:, EEG_CHANNELS])

    with teaching_tabs[2]:
        st.markdown("**Leakage lesson**")
        st.info(
            "A random window-level split can place related or overlapping windows from the same "
            "recording in both train and test sets. For EEG, this can preserve session-specific "
            "noise, device placement, subject state, and adjacent signal structure across "
            "the split."
        )
        st.dataframe(
            pd.DataFrame(split_strategy_comparison()),
            hide_index=True,
            use_container_width=True,
        )

        st.markdown("**Metrics lesson**")
        metric_columns = st.columns(3)
        metric_cards = [
            ("Accuracy", explain_metric("accuracy"), "Metric"),
            ("Macro F1", explain_metric("macro_f1"), "Primary"),
            ("Weighted F1", explain_metric("weighted_f1"), "Context"),
        ]
        for column, (title, body, chip) in zip(metric_columns, metric_cards, strict=True):
            with column:
                _card(title, body, chip, "info")

        with st.expander("Precision, recall, confidence, and coverage"):
            st.markdown(f"- **Precision:** {explain_metric('precision')}")
            st.markdown(f"- **Recall:** {explain_metric('recall')}")
            st.markdown(f"- **Confidence:** {explain_metric('confidence')}")
            st.markdown(f"- **Coverage:** {explain_metric('coverage')}")

        st.warning(
            "Macro F1 is preferred as a headline teaching metric for multi-command EEG because "
            "each command receives equal weight. Small datasets can still produce unstable "
            "metrics, even under leakage-aware recording-level folds."
        )

    with teaching_tabs[3]:
        st.markdown("**Confidence threshold lesson**")
        threshold_df = pd.DataFrame(confidence_threshold_tradeoff_table())
        st.dataframe(threshold_df, hide_index=True, use_container_width=True)
        st.caption(
            "These are private aggregate replay findings. They are not public live model "
            "predictions and do not prove deployment readiness."
        )

        chart_df = threshold_df.set_index("threshold")[["coverage", "accepted_accuracy"]]
        st.line_chart(chart_df)
        st.info(
            "Accepted accuracy can rise as coverage falls because the system rejects more "
            "low-confidence predictions. Rejection is a risk-control tool, not a guarantee that "
            "accepted predictions are correct."
        )

        st.markdown("**Replay-mode pipeline**")
        st.code(
            "CSV stream -> window buffer -> feature extraction -> predictor -> "
            "threshold policy -> event log -> future hardware adapter",
            language="text",
        )
        replay_cols = st.columns(3)
        replay_cards = [
            (
                "Stream and buffer",
                "Rows are replayed in order and converted into fixed-size windows.",
            ),
            (
                "Predictor interface",
                "A demo predictor or approved future model consumes the selected feature set.",
            ),
            (
                "Event log",
                "Session events record metadata, confidence, and accepted/rejected status "
                "without raw rows.",
            ),
        ]
        for column, (title, body) in zip(replay_cols, replay_cards, strict=True):
            with column:
                _card(title, body, "Replay", "info")

        st.warning(
            "Real hardware streaming is future work. It needs a device adapter, timing and "
            "latency checks, signal-quality monitoring, calibration, and explicit safety "
            "boundaries."
        )

    with teaching_tabs[4]:
        st.markdown("**Student exercises**")
        exercises = [
            "Identify the required EEG columns in the synthetic CSV and explain why each "
            "is needed.",
            "Explain why a random window-level split is risky for overlapping EEG windows.",
            "Choose a confidence threshold from the aggregate table and justify the "
            "coverage tradeoff.",
            "Explain why the exploratory 0.73 macro F1 result was not promoted as the "
            "main baseline.",
            "Design a better data collection protocol for a future 10-command EEG study.",
        ]
        for index, exercise in enumerate(exercises, start=1):
            with st.expander(f"Exercise {index}", expanded=index == 1):
                st.write(exercise)

        st.markdown("**Short reflection prompts**")
        st.markdown(
            "- What evidence would you require before promoting a model result?\n"
            "- Which labels might need targeted data collection and why?\n"
            "- What privacy obligations apply to physiological recordings?"
        )

    with teaching_tabs[5]:
        st.markdown("**Lecturer prompts**")
        lecturer_prompts = [
            (
                "Data leakage",
                lessons["leakage_aware_evaluation"]["lecturer_note"],
                "Ask students to compare a high random-split metric with a lower grouped-CV "
                "metric.",
            ),
            (
                "Reproducibility",
                lessons["reproducibility_governance"]["lecturer_note"],
                "Discuss seeds, locked folds, feature order, checksums, and model-card evidence.",
            ),
            (
                "Physiological privacy",
                "Raw EEG is not shipped because consent, provenance, and release scope matter.",
                "Have students list what must be reviewed before public release.",
            ),
            (
                "More recordings",
                "Small EEG datasets can produce fold-sensitive metrics and weak per-label "
                "estimates.",
                "Discuss why more recordings, sessions, and subjects improve claims.",
            ),
        ]
        for title, note, prompt in lecturer_prompts:
            with st.expander(title, expanded=title == "Data leakage"):
                st.markdown(f"**Teaching note:** {note}")
                st.markdown(f"**Discussion prompt:** {prompt}")

        st.markdown("**Suggested document handoff**")
        st.markdown(
            "- Lecturer guide: `docs/teaching_mode.md`\n"
            "- Student lab: `docs/teaching_lab.md`\n"
            "- Replay architecture: `docs/replay_inference.md`\n"
            "- Private reproducibility note: "
            "`docs/experiments/private_10_command_reproducibility_note.md`"
        )


def _render_limitations_and_roadmap() -> None:
    st.subheader("Limitations")
    left, right = st.columns(2)
    with left:
        _card(
            "Responsible scope",
            "This is not a medical device, clinical system, emergency tool, or assistive "
            "communication product.",
            "Safety",
            "warning",
        )
        _card(
            "Public data",
            "The bundled sample is synthetic and is not evidence of real EEG model performance.",
            "Data",
            "info",
        )
    with right:
        _card(
            "Model coverage",
            "The current local artefact appears four-class: go, no, stop, and yes. Full "
            "10-command alignment is not evidenced yet.",
            "Model",
            "warning",
        )
        _card(
            "Reliability",
            "EEG signals vary by subject, session, device placement, contact quality, and noise.",
            "Research",
            "neutral",
        )

    st.divider()
    st.subheader("Roadmap")
    st.markdown(
        "- Formalise a reproducible training pipeline.\n"
        "- Train and evaluate a documented 10-command model if supported by approved data.\n"
        "- Add model registry metadata, checksums, and artefact download instructions.\n"
        "- Package a hosted demo after artefact and privacy policies are finalised.\n"
        "- Explore optional future Muse-style streaming after the offline workflow is validated."
    )


def _render_footer() -> None:
    st.markdown(
        """
        <div class="footer">
        WissAI public release: offline CSV validation, optional local inference, synthetic sample
        data, and transparent limitations.
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="WissAI EEG Command Classification",
        page_icon="WA",
        layout="wide",
    )
    _apply_page_styles()

    artifacts, labels, model, x_test, y_test, expected_shape, artifact_error = (
        _load_runtime_artifacts()
    )
    _render_sidebar(labels, artifact_error)
    _render_header(artifact_error)

    tabs = st.tabs(
        [
            "Overview",
            "Try the Demo",
            "Upload CSV",
            "Replay Session",
            "Evaluation",
            "Methodology",
            "Teaching Mode",
            "Limitations",
        ]
    )

    with tabs[0]:
        _render_overview(labels, artifact_error)
        _render_artifact_panel(artifacts, labels, expected_shape, artifact_error)
    with tabs[1]:
        _render_artifact_panel(artifacts, labels, expected_shape, artifact_error)
        _render_demo_inference(model, x_test, labels)
    with tabs[2]:
        _render_csv_upload(model, labels, expected_shape)
    with tabs[3]:
        _render_replay_session()
    with tabs[4]:
        _render_evaluation(model, x_test, y_test, labels)
    with tabs[5]:
        _render_methodology()
    with tabs[6]:
        _render_teaching_mode()
    with tabs[7]:
        _render_limitations_and_roadmap()

    _render_footer()


if __name__ == "__main__":
    main()
