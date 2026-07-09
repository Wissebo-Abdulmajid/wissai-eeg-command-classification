# Private 10-Command Baseline Improvement Summary

This is a public-safe aggregate research update from a private EEG improvement phase. Raw EEG
recordings remain private. The results below are not a production claim, clinical claim, medical
claim, assistive-readiness claim, or evidence of real-time hardware support.

**M7 reproducibility notice:** The macro F1 around `0.73` documented here is now treated as an
exploratory grouped-CV result, not the locked promoted private baseline. A later reconciliation
identified material fold/model-seed sensitivity on the small private dataset. The current promoted
self-contained replay-compatible private registry baseline reaches macro F1 around `0.67`. See
[Private 10-Command Reproducibility Note](private_10_command_reproducibility_note.md).

## Scope

- Documents aggregate metrics only.
- Does not release raw EEG rows, private CSV names, private file paths, private JSON reports,
  notebooks, arrays, model binaries, or individual recording metadata.
- Uses the public repository only for synthetic sample data, evaluation code, templates, and
  aggregate research reporting.
- Treats the result as exploratory evidence under a controlled offline evaluation protocol.

## Dataset Summary

| Item | Value |
|---|---:|
| Private EEG recordings | 50 |
| Command labels | 10 |
| Recordings per command | 5 |
| Total rows | 3,448 |

Commands evaluated: `call`, `cancel`, `go`, `help`, `left`, `no`, `right`, `select`, `stop`,
`yes`.

## Evaluation Protocol

The evaluation used 5-fold class-balanced recording-level cross-validation. Complete recordings
were assigned to folds, so windows from the same recording were not split across train and test.

This prevents a common EEG leakage pattern: overlapping windows from one recording can share
adjacent samples, recording noise, device placement, and session context. If related windows appear
in both training and test sets, the metric can overstate generalisation. Recording-level grouping is
a stricter test of performance on held-out recordings.

Macro F1 is the primary metric because every command matters. Accuracy and weighted F1 can look
reasonable while hiding poor behaviour on smaller or harder labels. Macro F1 gives each command
equal weight and keeps weak labels visible.

## Experiment Progression

### Previous Baseline

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|
| Random Forest | 0.634 | 0.572 | 0.590 |

### Improved Exploratory Result

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|
| ExtraTreesClassifier | 0.753 | 0.726 | 0.730 |

This run is retained as useful exploratory improvement evidence. It is not the promoted
replay-compatible baseline because the exact fold IDs, feature implementation/order, and model seed
were not fully preserved.

### Improvement Delta

| Metric | Delta |
|---|---:|
| Accuracy | +0.119 |
| Macro F1 | +0.154 |
| Weighted F1 | +0.140 |

## Exploratory Configuration

| Component | Setting |
|---|---|
| Preprocessing | `clip_p01_p99` |
| Windowing | `window_size=30`, `step_size=15` |
| Features | `extended_stats` |
| Model | `ExtraTreesClassifier` |
| Parameters | `n_estimators=300`, `min_samples_leaf=4`, `class_weight=balanced` |

This configuration improved the grouped-CV baseline while staying within classical machine
learning. It remains useful research evidence, but it should not be advertised as the current
promoted baseline.

## Per-Class Behaviour

Strongest labels:

| Label | F1 |
|---|---:|
| select | 1.000 |
| yes | 0.943 |
| cancel | 0.833 |
| call | 0.812 |
| right | 0.769 |

Weakest labels:

| Label | F1 |
|---|---:|
| no | 0.300 |
| help | 0.545 |
| left | 0.632 |
| go | 0.667 |
| stop | 0.762 |

Main confusion patterns:

- actual `go` predicted as `stop`;
- actual `no` predicted as `go`;
- actual `no` predicted as `left`;
- actual `help` predicted as `stop`;
- actual `right` predicted as `left`.

The result is not uniform across commands. Several labels show strong separation, while `no`,
`help`, and some direction/action labels need more data and targeted error analysis.

## Confidence/Rejection Analysis

| Threshold | Coverage | Accepted Accuracy |
|---|---:|---:|
| 0.3 | 0.747 | 0.788 |
| 0.4 | 0.468 | 0.851 |
| 0.5 | 0.304 | 0.875 |
| 0.7 | 0.146 | 0.870 |

Confidence thresholding can reduce risk by rejecting lower-confidence predictions, but the trade-off
is sharp. At threshold `0.5`, accepted accuracy rises to `0.875`, while coverage falls to `0.304`.
That means most windows are rejected. This is useful research evidence for a future rejection
policy, not proof of production reliability.

## Interpretation

The private grouped-CV result shows useful signal in the 10-command EEG dataset. Moving from macro
F1 `0.572` to `0.726` is a meaningful exploratory improvement under a stricter recording-level
evaluation protocol, but M7 reconciliation showed that metrics vary materially across fold
assignment and model-seed choices on this small dataset.

The current promoted self-contained replay-compatible private registry model reaches macro F1
around `0.67`, with accuracy around `0.70` and weighted F1 around `0.67`. The higher exploratory
result should remain visible as research evidence, not promoted as the main locked baseline.

The result is still not production-grade. The dataset remains small, per-class estimates are based
on few recordings, weak labels need targeted improvement, and confidence thresholding reduces
coverage substantially. This is not evidence for medical use, assistive communication readiness,
clinical reliability, real-time hardware support, or deployed production reliability.

Deep learning should not be the main claim yet. With only 50 recordings, classical baselines remain
the scientific benchmark. Deep models can be tested later as comparisons after the dataset grows and
the preprocessing, split, registry, and rejection policies are more mature.

## Next Research Actions

- Collect more recordings, with a minimum target of 20-30 recordings per command across multiple
  sessions and a consistent protocol.
- Improve weak labels, especially `no`, `help`, `left`, `go`, and related confusion pairs.
- Lock fold assignments, model seeds, feature implementation, and feature order for every promoted
  baseline.
- Validate preprocessing parity between training, evaluation, replay, and inference paths.
- Add model registry metadata, checksums, provenance, and promotion criteria.
- Define a confidence/rejection policy before any user-facing reliability claim.
- Use replay-mode inference to test runtime behaviour before real hardware integration.
- Only then consider deep learning as a comparison against strong classical baselines.
