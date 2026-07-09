from __future__ import annotations

import pytest

from wissai.teaching import (
    confidence_threshold_tradeoff_table,
    explain_metric,
    get_teaching_lessons,
    learning_path,
    split_strategy_comparison,
)


def test_get_teaching_lessons_returns_required_topics() -> None:
    lessons = get_teaching_lessons()
    lesson_ids = {lesson["lesson_id"] for lesson in lessons}

    assert {
        "eeg_csv_anatomy",
        "validation",
        "windowing",
        "feature_extraction",
        "leakage_aware_evaluation",
        "macro_f1",
        "confidence_thresholds",
        "replay_mode_inference",
        "reproducibility_governance",
    }.issubset(lesson_ids)
    assert all(lesson["key_points"] for lesson in lessons)
    assert all(lesson["student_prompt"] for lesson in lessons)
    assert all(lesson["lecturer_note"] for lesson in lessons)


def test_lesson_ids_are_unique() -> None:
    lesson_ids = [lesson["lesson_id"] for lesson in get_teaching_lessons()]

    assert len(lesson_ids) == len(set(lesson_ids))


@pytest.mark.parametrize(
    "metric_name, expected_text",
    [
        ("accuracy", "fraction"),
        ("macro_f1", "equally"),
        ("weighted_f1", "support"),
        ("precision", "false activations"),
        ("recall", "missed"),
        ("confidence", "not a guarantee"),
        ("coverage", "accepted"),
    ],
)
def test_explain_metric_supported_metrics(metric_name: str, expected_text: str) -> None:
    assert expected_text in explain_metric(metric_name)


def test_explain_metric_rejects_unknown_metric() -> None:
    with pytest.raises(ValueError, match="Unsupported metric"):
        explain_metric("auc")


def test_confidence_threshold_tradeoff_table_values_are_public_safe_aggregates() -> None:
    table = confidence_threshold_tradeoff_table()

    assert [row["threshold"] for row in table] == [0.3, 0.4, 0.5, 0.7]
    assert table[0]["coverage"] == pytest.approx(0.715)
    assert table[1]["accepted_accuracy"] == pytest.approx(0.884)
    assert table[2]["coverage"] == pytest.approx(0.323)
    assert table[3]["accepted_accuracy"] == pytest.approx(0.857)
    assert all("Private aggregate replay findings" in str(row["source"]) for row in table)
    assert all("not public live model predictions" in str(row["source"]) for row in table)


def test_split_strategy_comparison_includes_expected_strategies() -> None:
    comparison = split_strategy_comparison()
    strategies = [row["strategy"] for row in comparison]

    assert strategies == [
        "random_window_level_split",
        "recording_level_split",
        "class_balanced_recording_level_cv",
    ]
    assert "leak" in comparison[0]["risk"]
    assert "Held" not in comparison[0]["strength"]


def test_learning_path_ordering() -> None:
    path = learning_path()

    assert [step["order"] for step in path] == list(range(1, len(path) + 1))
    assert [step["step_id"] for step in path] == [
        "inspect_data",
        "validate_schema",
        "create_windows",
        "extract_features",
        "understand_splits",
        "evaluate_model",
        "inspect_errors",
        "run_replay_simulation",
        "discuss_limitations",
    ]
