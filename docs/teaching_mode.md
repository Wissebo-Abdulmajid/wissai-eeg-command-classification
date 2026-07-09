# Teaching Mode v2 Guide

Teaching Mode v2 turns the public WissAI dashboard into a structured ML and brain-analytics
teaching platform. It is designed for university students, lecturers, and reviewers who need to
understand the EEG analytics workflow without access to private EEG recordings or model binaries.

The teaching workflow uses `Data/sample/sample_eeg.csv`, a synthetic public CSV. It is suitable for
schema inspection, validation, windowing, feature extraction demonstrations, replay-mode simulation,
and discussion. It is not real EEG performance evidence.

## Intended Audience

- Undergraduate or postgraduate students learning applied ML evaluation.
- Brain analytics or BCI classes discussing EEG preprocessing and model limitations.
- Lecturers who need a public-safe classroom demo with clear privacy boundaries.
- Reviewers who want to understand what the repository demonstrates and what it does not claim.

## Learning Objectives

By the end of a 60-90 minute session, students should be able to:

1. Identify the required WissAI EEG CSV columns: `Timestamp`, `TP9`, `AF7`, `AF8`, and `TP10`.
2. Explain why schema validation happens before windowing or inference.
3. Describe fixed-size EEG windows and why overlapping windows are not independent data.
4. Convert the idea of a window into deterministic feature vectors.
5. Explain how random window-level splits can leak recording-specific patterns.
6. Justify recording-level or class-balanced recording-level CV for EEG evaluation.
7. Interpret accuracy, macro F1, weighted F1, precision, recall, confidence, and coverage.
8. Explain why macro F1 is the main teaching metric for multi-command classification.
9. Discuss why confidence thresholding trades coverage for accepted accuracy.
10. Trace replay-mode inference from CSV stream to event log.
11. State why real hardware streaming remains future work.
12. Explain why raw EEG and model claims require reproducibility and governance controls.

## Suggested 60-90 Minute Flow

| Time | Activity | Teaching Aim |
|---:|---|---|
| 0-10 min | Project scope and limitations | Establish that the public repo is synthetic-data only and not a medical, clinical, assistive, or live hardware claim. |
| 10-20 min | EEG CSV anatomy | Inspect the required columns and discuss what a row represents. |
| 20-30 min | Validation lab | Run the dashboard lab section and connect schema checks to reproducible ML. |
| 30-40 min | Windowing and feature extraction | Show the window count and selected feature vector shape. |
| 40-55 min | Leakage-aware evaluation | Compare random window-level split, recording-level split, and class-balanced recording-level CV. |
| 55-65 min | Metrics | Discuss macro F1, weighted F1, accuracy, precision, and recall. |
| 65-75 min | Confidence thresholds and replay mode | Review aggregate threshold tradeoffs and the replay pipeline. |
| 75-90 min | Discussion and assessment | Debate reproducibility, privacy, exploratory results, and better data collection. |

## Student Lab Sequence

Use [teaching_lab.md](teaching_lab.md) as the student-facing worksheet.

Recommended sequence:

1. Open the Streamlit dashboard.
2. Go to `Teaching Mode`.
3. Inspect the learning path.
4. Open `Synthetic Lab`.
5. Preview the first rows of `Data/sample/sample_eeg.csv`.
6. Confirm the validation result.
7. Record the window tensor shape and selected feature matrix shape.
8. Inspect the channel trace plot.
9. Compare split strategies in `Leakage & Metrics`.
10. Explain why macro F1 is preferred over accuracy alone.
11. Review the confidence-threshold table.
12. Run or inspect replay-mode inference in the dashboard.
13. Answer the reflection questions.

## Discussion Questions

- Why can random window-level splitting inflate EEG model results?
- Why does more window overlap not automatically create more independent training data?
- What does macro F1 reveal that accuracy can hide?
- When might a lower coverage threshold be acceptable, and when might it be risky?
- Why is rejection a risk-control mechanism rather than a guarantee?
- Why was the exploratory macro F1 around `0.73` not promoted as the main baseline?
- What metadata should be preserved before a model claim is promoted?
- What consent, provenance, and privacy checks are needed before releasing raw EEG?
- What extra engineering is needed before claiming live hardware streaming?

## Lecturer Notes

### Data Leakage

Windowing turns one recording into many related examples. If related windows from the same
recording appear in both train and test data, the model can benefit from session-specific patterns
that would not be available for a truly held-out recording. Use this to teach why leakage-safe
evaluation can be more important than a higher headline score.

### Reproducibility

Promoted model claims should preserve fold assignments, seeds, feature specifications, feature
order, preprocessing parity, checksums, and model-card notes. A result can be useful exploratory
evidence without being the promoted baseline.

### Privacy Of Physiological Data

Raw EEG can carry consent, provenance, licensing, and privacy obligations. The public repository
therefore includes only synthetic sample data and aggregate private research summaries. Do not ask
students to upload or publish personal EEG recordings unless there is an approved data governance
process.

### More Recordings Are Required

Small EEG datasets can produce materially unstable metrics across fold assignments and model seeds.
More recordings per command, repeated sessions, and controlled collection protocols are needed
before stronger model promotion.

## Assessment Ideas

- Short answer: explain why `Timestamp`, `TP9`, `AF7`, `AF8`, and `TP10` are required.
- Short answer: describe the difference between validation and signal-quality assessment.
- Calculation: given a row count, window size, and step size, compute expected window count.
- Conceptual: compare random window-level split with recording-level split.
- Metric interpretation: choose macro F1 or accuracy as a headline metric and justify the choice.
- Policy question: explain why private raw EEG is not included in the public repository.
- Design question: propose a better 10-command data collection protocol.
- Reproducibility question: list evidence required before promoting a model result.

## Limitations And Ethics

Teaching Mode is an educational tool. It does not provide medical, clinical, assistive
communication, production reliability, or live hardware readiness evidence. The demo predictor is
simulation only. Public sample data is synthetic. Private aggregate results are included only as
summary-level teaching context, without raw EEG, private paths, private reports, notebooks, model
binaries, arrays, or individual recording metadata.

Use the platform to teach careful ML practice: validate inputs, prevent leakage, prefer honest
metrics, preserve reproducibility evidence, protect physiological data, and keep model claims
within the evidence actually available.
