# ML Pipeline Foundation

WissAI now includes a reproducible baseline pipeline scaffold for EEG-style CSV data. The public
configuration uses only synthetic/sample data and is designed to fail gracefully when the sample is
not sufficient for supervised learning.

## Configuration

Pipeline configuration lives under `configs/`:

- `configs/default.yaml`: shared EEG schema, windowing defaults, output paths, random seed, and
  model registry path.
- `configs/experiments/baseline_synthetic.yaml`: public-safe baseline experiment pointed at
  `Data/sample`.
- `configs/experiments/full_10_command_private_template.yaml`: local/institutional template for
  user-supplied private EEG data.
- `configs/experiments/private_10_command_recording_cv_template.yaml`: local-only template for a
  10-command baseline using 40-sample windows, 28 channel-stat features, and class-balanced
  recording-level cross-validation.

The private template is not a data release mechanism. Do not commit private EEG recordings,
derived raw arrays, notebooks with outputs, or trained model binaries to the public repository.

## Inventory

Use the inventory script to inspect CSV folders:

```bash
python scripts/inventory_data.py --data Data/sample --out reports/inventory_public.json
```

The generated JSON reports file paths, row counts, columns, validation status, inferred labels,
total files, total rows, and detected labels. The `reports/` directory is ignored because these
outputs are generated.

## Baseline Training

Use the baseline script:

```bash
python scripts/train_baseline.py --config configs/experiments/baseline_synthetic.yaml
```

The baseline pipeline validates CSVs, creates fixed-size windows, extracts labels, performs a
train/test split, fits a lightweight scikit-learn classifier, and writes a metrics JSON report when
there is enough labelled data.

The bundled public sample has no real class label and is not a training dataset. In that case the
script writes a skipped report explaining what is missing instead of inventing results.

## Recording-Level Evaluation

EEG CSV recordings can produce multiple overlapping windows. A random window-level split can leak
information because windows from the same recording may share adjacent samples, signal drift,
session noise, device placement, and subject/session context. If related windows appear in both
training and test sets, the metric can look stronger than the model's true ability to generalise.

The pipeline now supports opt-in grouped evaluation:

- `split_strategy: recording_level_cv`
- `split_strategy: class_balanced_recording_cv`
- `n_splits`
- `random_seed`

The class-balanced strategy is intended for datasets where each label has enough complete
recordings to place one or more recordings from each class in every test fold. If there are not
enough recordings per label, the pipeline writes a skipped report with a clear reason.

Macro F1 should be tracked alongside accuracy and weighted F1 for multi-class EEG classification.
Accuracy can hide labels that fail badly, and weighted F1 can be dominated by labels with more
windows. Macro F1 gives each command equal weight and makes weak labels visible.

## Private 10-Command Baseline

A private aggregate baseline has been evaluated with 50 private recordings, 10 labels, 101 windows,
28 channel-stat features, and 5-fold class-balanced recording-level CV. The best lightweight model
was Random Forest with accuracy `0.634`, macro F1 `0.572`, and weighted F1 `0.590`.

This is a serious historical baseline result, not a production claim. Small EEG datasets need
careful interpretation because per-label estimates can move substantially when only a few
recordings are available per class. See
[docs/experiments/private_10_command_baseline_summary.md](experiments/private_10_command_baseline_summary.md).

A later private improvement phase used aggregate reporting only and showed that macro F1 could
reach around `0.73` with an ExtraTreesClassifier, clipped preprocessing, shorter overlapping
windows, and extended statistical features. M7 reconciliation found that the small private EEG
dataset is materially sensitive to fold assignment and model seed. The current promoted
self-contained replay-compatible private registry baseline reaches macro F1 around `0.67`. See
[docs/experiments/private_10_command_improvement_summary.md](experiments/private_10_command_improvement_summary.md)
and
[docs/experiments/private_10_command_reproducibility_note.md](experiments/private_10_command_reproducibility_note.md).

Promoted baselines require locked fold assignments, saved model seeds/configuration, complete
feature specifications, checksums, and preprocessing/feature parity across training, replay, and
inference. Without those details, a result can be useful exploratory evidence without being a
promoted replay-compatible baseline.

## Systematic Ablation Discipline

EEG model results should move through controlled ablations rather than isolated one-off runs. The
main search axes are preprocessing, window size and step, feature family, classifier family, and
model parameters. Changing these systematically makes it possible to identify which part of the
pipeline actually improved macro F1 and which labels remain unstable.

Classical baselines remain the main scientific benchmark for the current data scale. They are
easier to audit, easier to evaluate under grouped splits, and less likely to hide overfitting on a
small number of recordings. Deep learning can be tested later as a comparison, but it should not be
the central claim until there are substantially more recordings per command, multiple sessions, and
documented preprocessing parity across training, replay, and inference.

## Current Boundaries

- No raw/private EEG data is shipped.
- No `.keras`, `.npy`, or model binary is saved by default.
- Public results should not be treated as real EEG performance evidence.
- Full research use still requires approved data, documented splits, preprocessing parity, model
  provenance, and review before artefact release.
- Private aggregate results can be documented publicly only when they exclude raw EEG, private
  paths, private inventories, arrays, notebooks, model binaries, and individual recording metadata.
