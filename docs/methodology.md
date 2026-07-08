# Methodology

## Objective

WissAI explores EEG command classification from CSV recordings with channels such as `TP9`, `AF7`,
`AF8`, and `TP10`.

## Data Format

The productionised validation path expects CSV files with:

- `Timestamp`
- `TP9`
- `AF7`
- `AF8`
- `TP10`

The public sample under `Data/sample/` is synthetic and exists only for validation/windowing checks.

Filenames in the local historical `Data/` folder indicate 10 command classes: `call`, `cancel`,
`go`, `help`, `left`, `no`, `right`, `select`, `stop`, and `yes`. Do not treat the full `Data/`
folder as public-release data unless consent, licence, provenance, and release scope are confirmed.

## Validation

The productionised code validates that required columns exist, EEG channels are numeric, data is not
empty, and missing values are reported with user-facing errors.

## Windowing

The current inference path selects `TP9`, `AF7`, `AF8`, and `TP10`, then creates overlapping windows.
The default window shape is `40 x 4`, matching the saved demo array shape observed during
productionisation.

## Inference Workflow

1. Discover local model and label artefacts.
2. Load labels and Keras model when available.
3. Validate uploaded CSV data.
4. Convert CSV rows into fixed-size windows.
5. Return predicted labels, confidence values, and probability distributions.

## Evaluation Workflow

When saved local arrays are available, the app computes a confusion matrix and classification report
from `X_test_real.npy`, `y_test_real.npy`, and `label_classes.npy`.

These saved arrays are useful for local demo evaluation, but they are not yet a formal benchmark
because the model provenance, train/test split, and training pipeline need consolidation.

## Productionised Versus Research-Based

Currently productionised:

- CSV schema validation;
- inference-time windowing;
- model/label artefact discovery;
- structured inference output;
- evaluation helper functions;
- Streamlit dashboard;
- tests and CI.

Still research/notebook-based:

- training pipeline;
- model selection history;
- preprocessing beyond minimal inference-time windowing;
- final benchmark report;
- full 10-command model alignment.

## Future Work

- Convert notebook experiments into scripts or pipeline steps.
- Document preprocessing parity between training and inference.
- Add deterministic train/evaluation commands.
- Add model provenance, checksums, and promotion criteria.
- Produce a formal benchmark report.
