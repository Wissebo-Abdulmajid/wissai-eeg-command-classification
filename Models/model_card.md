# Model Card: WissAI EEG Command Classifier Demo Artefact

## Model Name

WissAI EEG command classifier demo artefact.

## Model Type

The current app loads a Keras/TensorFlow neural-network artefact named
`best_cnn_lstm_model.keras` when it is available locally. The repository does not yet contain a
formal, reproducible model provenance record, so this document avoids claiming a final production
architecture beyond the evidenced Keras artefact.

## Task

EEG command classification from fixed-size windows of EEG channel data.

## Current Supported Labels

The current local label artefacts inspected during productionisation contain:

- `go`
- `no`
- `stop`
- `yes`

## Dataset Label Coverage

The local historical CSV data observed during productionisation appears to include 10 command labels:

- `call`
- `cancel`
- `go`
- `help`
- `left`
- `no`
- `right`
- `select`
- `stop`
- `yes`

## Important Mismatch

The current demo model labels and the broader dataset labels do not fully align. The historical
research goal included 10 commands, while the productionised demo artefact currently appears to be a
four-label classifier. A full 10-command production claim requires a documented training pipeline,
evaluation split, model artefact, and model card update.

The public `Data/sample/` CSV is synthetic and is not training or evaluation data.

## Input Format

Expected uploaded CSV columns:

- `Timestamp`
- `TP9`
- `AF7`
- `AF8`
- `TP10`

The current inference workflow validates these columns and creates windows with shape similar to
`(40, 4)` before passing batches to the model.

## Intended Use

- Portfolio/research demonstration.
- Offline EEG CSV/sample inference.
- Educational exploration of EEG command classification.
- Local evaluation dashboard when saved artefacts are available.

## Out-Of-Scope Use

- Medical diagnosis.
- Clinical or assistive communication use.
- Emergency communication.
- Safety-critical control.
- Unsupported live EEG streaming.
- Claims of generalised user-independent performance.

## Evaluation

The Streamlit app can compute confusion matrix and classification-report views from local saved
artefacts when `X_test_real.npy`, `y_test_real.npy`, and `label_classes.npy` are available.

Formal benchmark documentation is pending. This model card intentionally does not publish accuracy,
F1, or similar metrics until model provenance, split methodology, and evaluation assumptions are
documented.

## Limitations

- Small research dataset.
- Subject/session/device variability.
- Potential mismatch between current demo model labels and the broader 10-command dataset.
- Training/inference preprocessing parity is not fully formalised.
- Artefact provenance is incomplete.
- No live EEG acquisition or online calibration is implemented.

## Governance

Before public model release, artefacts should include:

- SHA-256 checksums;
- provenance notes;
- label set and expected input shape;
- evaluation split details;
- promotion criteria for replacing a model;
- storage/download instructions if binaries are hosted externally.
