# Private 10-Command Recording-Level Baseline Summary

This page documents a private EEG baseline experiment using aggregate results only. It does not
release raw EEG rows, private file paths, private inventory JSON, file hashes, individual recording
metadata, notebooks, arrays, or model binaries.

**Historical baseline note:** A later improvement phase showed macro F1 could reach around `0.73`
under another leakage-safe grouped fold assignment. M7 reconciliation later promoted the
self-contained replay-compatible private registry model at around `0.67` macro F1 because it
preserves the reproducibility metadata needed for replay-compatible baseline status. This page
remains the historical baseline. See
[Private 10-Command Baseline Improvement Summary](private_10_command_improvement_summary.md) and
[Private 10-Command Reproducibility Note](private_10_command_reproducibility_note.md).

## Dataset Summary

The private experiment used 50 EEG CSV recordings across 10 command labels:

`call`, `cancel`, `go`, `help`, `left`, `no`, `right`, `select`, `stop`, `yes`.

Each command had 5 recordings. The recordings contained 3,448 total rows. Windowing used
`window_size=40` and `step=20`, producing 101 total windows.

## Evaluation Design

The evaluation used 5-fold class-balanced recording-level cross-validation. Each fold held out
complete recordings rather than randomly splitting individual windows.

This matters because overlapping windows from the same recording can share signal context. A
window-level random split can place near-duplicate or highly related windows from one recording in
both training and test sets, inflating performance. Recording-level CV is a stricter estimate of
whether the classifier generalises to held-out recordings.

## Features And Models

Features were 28 channel statistics:

- 4 EEG channels;
- 7 statistics per channel: mean, standard deviation, minimum, maximum, median, 25th percentile,
  and 75th percentile.

Three lightweight baseline models were evaluated.

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|
| Random Forest | 0.634 | 0.572 | 0.590 |
| RBF SVM | 0.525 | 0.495 | 0.528 |
| Logistic Regression | 0.515 | 0.474 | 0.505 |

The strongest baseline was Random Forest.

## Error Analysis

Weakest per-label F1 scores:

| Label | F1 |
|---|---:|
| no | 0.000 |
| help | 0.400 |
| cancel | 0.462 |
| right | 0.476 |
| left | 0.545 |

Strongest per-label F1 scores:

| Label | F1 |
|---|---:|
| yes | 0.941 |
| call | 0.818 |
| stop | 0.769 |
| select | 0.706 |
| go | 0.600 |

The largest observed confusions were:

- actual `no` predicted as `left`;
- actual `cancel` predicted as `call`;
- actual `cancel` predicted as `right`.

## Interpretation

The result shows that a 10-command EEG classifier is experimentally testable with this dataset and
evaluation protocol. The best baseline is above chance for a 10-class task, and several labels show
clear separability under recording-level CV.

The result is not strong enough to support production-grade accuracy claims. The dataset is small,
the weakest labels need substantially more evidence, and the current feature set is intentionally
simple. Macro F1 is especially important here because it gives every command equal weight and makes
weak labels visible even when overall accuracy looks acceptable.

## Limitations

- Only 50 private recordings were used.
- Each class had 5 recordings, which limits the stability of per-class estimates.
- The result depends on a small recording-level cross-validation setup, not a large independent
  external test set.
- No deep learning result is claimed from this experiment.
- Old notebooks remain research history only and are not trusted for public performance claims
  until rebuilt with recording-level splits.
- No medical, clinical, assistive communication, production, or real-time hardware claim follows
  from this baseline.

## Why Raw Data Is Not Public

EEG recordings are sensitive physiological data. The public repository includes code, synthetic
sample data, templates, and aggregate experiment results, but it does not publish private EEG
recordings or derived raw arrays. Any future release of real recordings would require explicit
consent, provenance, licence, and governance review.

## What Is Needed Next

- Collect more labelled recordings per command.
- Keep recording-level or subject/session-level grouping in all evaluations.
- Track macro F1, weighted F1, confusion matrices, and per-label failure modes.
- Rebuild historical notebook experiments under the same grouped split rules before citing them.
- Add independent holdout data before stronger public claims.
- Consider richer models only after the dataset size and split discipline justify them.
