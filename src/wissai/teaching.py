"""Public-safe teaching content for the WissAI education workflow."""

from __future__ import annotations

from typing import Any


def get_teaching_lessons() -> list[dict[str, Any]]:
    """Return structured lesson metadata for brain analytics teaching mode."""

    return [
        {
            "lesson_id": "eeg_csv_anatomy",
            "title": "EEG CSV Anatomy",
            "objective": "Identify the required timestamp and channel columns in a WissAI CSV.",
            "key_points": [
                "The public schema expects Timestamp, TP9, AF7, AF8, and TP10.",
                "Channel values must be numeric and complete before windowing.",
                "The bundled public CSV is synthetic and exists for workflow teaching only.",
            ],
            "student_prompt": (
                "Find the required columns in the sample CSV and describe what each row represents."
            ),
            "lecturer_note": "Use this to separate file structure from model performance claims.",
            "related_docs": ["docs/data_governance.md", "docs/teaching_lab.md"],
        },
        {
            "lesson_id": "validation",
            "title": "Validation And Schema Checking",
            "objective": "Explain why EEG files are validated before preprocessing or inference.",
            "key_points": [
                "Validation catches missing channels, empty files, non-numeric values, "
                "and missing channel data.",
                "Schema checks make failures explicit instead of silently creating "
                "invalid windows.",
                "Validation does not prove that the signal is clean or physiologically meaningful.",
            ],
            "student_prompt": (
                "Predict what would happen if AF7 were missing or contained text values."
            ),
            "lecturer_note": (
                "Connect schema validation to reproducibility and defensive ML engineering."
            ),
            "related_docs": ["docs/ml_pipeline.md", "src/wissai/data_schema.py"],
        },
        {
            "lesson_id": "windowing",
            "title": "Windowing",
            "objective": "Understand how continuous rows become fixed-size model examples.",
            "key_points": [
                "WissAI defaults to 40-sample windows over four EEG channels.",
                "The step size controls overlap and the number of derived windows.",
                "Overlapping windows from one recording are related, not independent subjects.",
            ],
            "student_prompt": (
                "Change the step size conceptually and explain how it changes window count "
                "and dependence."
            ),
            "lecturer_note": (
                "Emphasise that more windows do not automatically mean more independent data."
            ),
            "related_docs": ["docs/methodology.md", "src/wissai/preprocessing.py"],
        },
        {
            "lesson_id": "feature_extraction",
            "title": "Feature Extraction",
            "objective": "Describe how each EEG window becomes a numeric feature vector.",
            "key_points": [
                "The replay baseline can use deterministic channel statistics such as mean, "
                "standard deviation, and quartiles.",
                "A 40 x 4 window can become a 28-value channel-stat vector.",
                "Training, replay, and inference must use the same feature order.",
            ],
            "student_prompt": (
                "Explain why changing feature order after training can break a predictor."
            ),
            "lecturer_note": (
                "Use this lesson to discuss preprocessing parity and model registry metadata."
            ),
            "related_docs": ["docs/replay_inference.md", "src/wissai/features.py"],
        },
        {
            "lesson_id": "leakage_aware_evaluation",
            "title": "Leakage-Aware Evaluation",
            "objective": "Compare random window-level splits with recording-level evaluation.",
            "key_points": [
                "Random window-level splits can put related windows from one recording in "
                "both train and test sets.",
                "Recording-level splits keep every window from a held-out recording in the "
                "held-out fold.",
                "Class-balanced recording CV is stronger when each command has enough recordings.",
            ],
            "student_prompt": (
                "Explain why overlapping windows can inflate a metric under a random split."
            ),
            "lecturer_note": (
                "Ask students to distinguish leakage-safe evaluation from high-scoring evaluation."
            ),
            "related_docs": ["docs/ml_pipeline.md", "src/wissai/splitting.py"],
        },
        {
            "lesson_id": "macro_f1",
            "title": "Macro F1 For Command Classification",
            "objective": "Justify macro F1 as a primary metric for multi-command EEG tasks.",
            "key_points": [
                "Accuracy can hide weak labels when classes or window counts are uneven.",
                "Weighted F1 gives larger classes more influence.",
                "Macro F1 gives each command equal weight and makes difficult labels visible.",
            ],
            "student_prompt": (
                "Describe a case where accuracy looks acceptable but one command fails badly."
            ),
            "lecturer_note": (
                "Tie metric choice to user-facing command reliability and class imbalance."
            ),
            "related_docs": [
                "docs/ml_pipeline.md",
                "docs/experiments/private_10_command_reproducibility_note.md",
            ],
        },
        {
            "lesson_id": "confidence_thresholds",
            "title": "Confidence Thresholds",
            "objective": "Explain the coverage versus accepted-accuracy tradeoff in replay mode.",
            "key_points": [
                "A threshold rejects lower-confidence predictions instead of accepting "
                "every command.",
                "Accepted accuracy can rise while coverage falls.",
                "Rejection is a risk-control mechanism, not a correctness guarantee.",
            ],
            "student_prompt": (
                "Choose a threshold and defend the coverage tradeoff for a classroom replay demo."
            ),
            "lecturer_note": (
                "Keep this framed as aggregate private replay findings, not public live "
                "predictions."
            ),
            "related_docs": ["docs/replay_inference.md", "docs/teaching_lab.md"],
        },
        {
            "lesson_id": "replay_mode_inference",
            "title": "Replay-Mode Inference",
            "objective": "Trace how a CSV replay session simulates a future BCI runtime loop.",
            "key_points": [
                "Replay mode streams rows, fills a buffer, extracts features, calls a predictor, "
                "and logs events.",
                "Session logs include prediction metadata and acceptance status, not raw EEG rows.",
                "Real hardware streaming remains future work and needs device, latency, "
                "and quality checks.",
            ],
            "student_prompt": (
                "Draw the replay pipeline and identify where a future hardware adapter "
                "would connect."
            ),
            "lecturer_note": (
                "Use replay mode to teach architecture without overstating hardware readiness."
            ),
            "related_docs": ["docs/replay_inference.md", "src/wissai/realtime"],
        },
        {
            "lesson_id": "reproducibility_governance",
            "title": "Reproducibility And Governance",
            "objective": "State why raw EEG, artefacts, and model claims need release controls.",
            "key_points": [
                "Raw EEG can carry consent, privacy, licensing, and provenance obligations.",
                "Promoted model claims need locked splits, seeds, feature specifications, "
                "and checksums.",
                "Exploratory results should remain labelled when the exact reproduction path "
                "is incomplete.",
            ],
            "student_prompt": (
                "Explain why the exploratory 0.73 macro F1 result was not promoted as the "
                "main baseline."
            ),
            "lecturer_note": (
                "Connect physiological data privacy to scientific reporting discipline."
            ),
            "related_docs": [
                "docs/data_governance.md",
                "docs/artifact_policy.md",
                "docs/experiments/private_10_command_reproducibility_note.md",
            ],
        },
    ]


def explain_metric(metric_name: str) -> str:
    """Return a concise teaching explanation for a supported metric."""

    explanations = {
        "accuracy": (
            "Accuracy is the fraction of predictions that are correct. It is easy to read, "
            "but it can hide poor performance on minority or harder command labels."
        ),
        "macro_f1": (
            "Macro F1 computes F1 for each class and averages classes equally. It is useful "
            "for command classification because every command remains visible in the score."
        ),
        "weighted_f1": (
            "Weighted F1 averages per-class F1 using class support. It reflects the dataset "
            "mix, but larger classes can dominate the result."
        ),
        "precision": (
            "Precision asks: when the model predicts a command, how often is that prediction "
            "correct? Low precision means many false activations for that command."
        ),
        "recall": (
            "Recall asks: among true examples of a command, how often does the model find "
            "them? Low recall means the command is often missed."
        ),
        "confidence": (
            "Confidence is the predictor's reported strength for the chosen label. It is not "
            "a guarantee of correctness and must be calibrated and evaluated."
        ),
        "coverage": (
            "Coverage is the fraction of predictions accepted after thresholding. Higher "
            "thresholds usually reduce coverage because more predictions are rejected."
        ),
    }
    key = metric_name.strip().lower()
    if key not in explanations:
        supported = ", ".join(sorted(explanations))
        raise ValueError(f"Unsupported metric '{metric_name}'. Supported metrics: {supported}.")
    return explanations[key]


def confidence_threshold_tradeoff_table() -> list[dict[str, float | str]]:
    """Return aggregate private replay threshold findings for teaching only."""

    source = "Private aggregate replay findings; not public live model predictions"
    return [
        {"threshold": 0.3, "coverage": 0.715, "accepted_accuracy": 0.788, "source": source},
        {"threshold": 0.4, "coverage": 0.437, "accepted_accuracy": 0.884, "source": source},
        {"threshold": 0.5, "coverage": 0.323, "accepted_accuracy": 0.863, "source": source},
        {"threshold": 0.7, "coverage": 0.177, "accepted_accuracy": 0.857, "source": source},
    ]


def split_strategy_comparison() -> list[dict[str, str]]:
    """Compare common EEG evaluation split strategies for students."""

    return [
        {
            "strategy": "random_window_level_split",
            "display_name": "Random window-level split",
            "strength": "Simple and often useful for software smoke tests.",
            "risk": (
                "Can leak recording-specific or overlapping-window patterns into both train "
                "and test sets."
            ),
            "best_use": "Teaching why a metric can be inflated; not the preferred EEG claim split.",
        },
        {
            "strategy": "recording_level_split",
            "display_name": "Recording-level split",
            "strength": "Keeps all windows from a held-out recording out of training.",
            "risk": "Metrics can still be unstable when there are few recordings.",
            "best_use": "Baseline leakage-aware evaluation when class balance is limited.",
        },
        {
            "strategy": "class_balanced_recording_level_cv",
            "display_name": "Class-balanced recording-level CV",
            "strength": (
                "Holds out recordings while preserving command coverage across folds when feasible."
            ),
            "risk": (
                "Requires enough recordings per command and still needs repeated checks "
                "on small datasets."
            ),
            "best_use": (
                "Preferred teaching target for multi-command EEG experiments with sufficient "
                "recordings."
            ),
        },
    ]


def learning_path() -> list[dict[str, str | int]]:
    """Return the recommended student learning sequence."""

    steps = [
        (
            "inspect_data",
            "Inspect data",
            "Open the synthetic CSV and identify the timestamp and EEG channels.",
        ),
        (
            "validate_schema",
            "Validate schema",
            "Check required columns and numeric channel values.",
        ),
        ("create_windows", "Create windows", "Convert rows into fixed-size 40 x 4 examples."),
        (
            "extract_features",
            "Extract features",
            "Turn each window into deterministic numeric features.",
        ),
        (
            "understand_splits",
            "Understand splits",
            "Compare window-level and recording-level evaluation.",
        ),
        (
            "evaluate_model",
            "Evaluate model",
            "Read accuracy, macro F1, weighted F1, precision, and recall.",
        ),
        (
            "inspect_errors",
            "Inspect errors",
            "Look for weak labels and fold sensitivity before promoting claims.",
        ),
        (
            "run_replay_simulation",
            "Run replay simulation",
            "Trace stream, buffer, predictor, threshold, and events.",
        ),
        (
            "discuss_limitations",
            "Discuss limitations",
            "Explain privacy, reproducibility, hardware, and dataset limits.",
        ),
    ]
    return [
        {"order": index, "step_id": step_id, "title": title, "activity": activity}
        for index, (step_id, title, activity) in enumerate(steps, start=1)
    ]
