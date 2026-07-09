# WissAI: EEG Command Classification Demo

Research prototype for EEG-based command classification with a productionised Streamlit inference
dashboard, Teaching Mode v2, and an emerging ML/BCI platform foundation.

WissAI explores classification of mental/imagined command patterns from EEG-style CSV data
containing channels such as `TP9`, `AF7`, `AF8`, and `TP10`. The current productionised scope is
an offline demo workflow: validate EEG CSV files, create fixed-size windows, load local model
artefacts when present, run sample or uploaded-file inference, replay CSV sessions through a
live-like simulation pipeline, and show saved evaluation outputs.

## What This Project Is Not

WissAI is not a medical device, not clinical-grade, not a guaranteed assistive communication
product, and not a mind-reading system. The current repository does not implement live EEG device
streaming. Real-time Muse-style integration is future work.

## Current Scope

Implemented scope:

- offline EEG CSV/sample inference;
- Teaching Mode v2 for public synthetic data, student labs, and lecturer-guided ML evaluation;
- config-driven dataset inventory and baseline training scaffolding;
- recording-level cross-validation support for leakage-aware EEG evaluation;
- replay/simulation runtime scaffolding for CSV streams;
- replay-mode inference sessions with feature extraction, predictor interfaces, confidence
  thresholding, accepted/rejected command events, and JSON logs;
- research/evaluation dashboard in Streamlit;
- model and label artefact discovery from local folders;
- schema validation for EEG CSV uploads;
- fixed-size sliding-window preprocessing;
- reusable Python package under `src/wissai`;
- pytest, ruff, and GitHub Actions CI.

Future scope:

- full reproducible model-training pipeline on approved data;
- documented 10-command model alignment;
- hosted demo with documented artefact download/checksum process;
- optional real hardware EEG stream ingestion after offline and replay workflows are stable.

## Key Features

- Polished Streamlit dashboard with Overview, Try the Demo, Upload CSV, Replay Session,
  Evaluation, Methodology, Teaching Mode, and Limitations sections:
  [app/streamlit_app.py](app/streamlit_app.py)
- Teaching Mode v2 lecturer guide: [docs/teaching_mode.md](docs/teaching_mode.md)
- Student teaching lab: [docs/teaching_lab.md](docs/teaching_lab.md)
- Config-driven ML pipeline foundation: [configs](configs)
- Dataset inventory CLI: [scripts/inventory_data.py](scripts/inventory_data.py)
- Baseline training CLI: [scripts/train_baseline.py](scripts/train_baseline.py)
- Recording-level split helpers: [src/wissai/splitting.py](src/wissai/splitting.py)
- EEG CSV schema validation: [src/wissai/data_schema.py](src/wissai/data_schema.py)
- Sliding-window preprocessing: [src/wissai/preprocessing.py](src/wissai/preprocessing.py)
- Replay/simulation runtime scaffold: [src/wissai/realtime](src/wissai/realtime)
- Feature extraction utilities: [src/wissai/features.py](src/wissai/features.py)
- Predictor interfaces and demo predictor: [src/wissai/predictors.py](src/wissai/predictors.py)
- Replay session CLI: [scripts/run_replay_session.py](scripts/run_replay_session.py)
- Model artefact discovery/loading: [src/wissai/model_loader.py](src/wissai/model_loader.py)
- Structured inference output: [src/wissai/inference.py](src/wissai/inference.py)
- Evaluation helpers: [src/wissai/evaluation.py](src/wissai/evaluation.py)
- Unit tests: [tests](tests)
- CI: [.github/workflows/ci.yml](.github/workflows/ci.yml)

## Repository Structure

```text
app/
  streamlit_app.py          # Preferred Streamlit demo entrypoint
src/wissai/
  config.py                 # Paths, labels, EEG columns, window defaults
  config_loader.py          # YAML config loading and validation
  data_inventory.py         # CSV inventory/reporting helpers
  data_schema.py            # User-facing CSV validation
  preprocessing.py          # Minimal inference-time windowing
  training.py               # Lightweight baseline training foundation
  reporting.py              # Metrics/report JSON helpers
  features.py               # Deterministic public-safe EEG window features
  predictors.py             # Predictor interfaces and demo/sklearn wrappers
  realtime/                 # CSV replay/simulation runtime and session pipeline
  model_loader.py           # Local artefact discovery/loading
  inference.py              # Model prediction wrapper
  evaluation.py             # Confusion matrix/report helpers
configs/                    # Public and private-template pipeline configs
scripts/                    # CLI entrypoints for inventory and baseline training
tests/                      # Pytest suite using deterministic fixtures
Data/sample/                # Synthetic public sample CSV for validation/windowing
docs/                       # Methodology, limitations, governance, deployment notes
Models/                     # Existing model artefact directory plus documentation/checksums
Data/                       # Local/raw research CSVs; do not publish unless approved
eegnet_app/                 # Legacy demo preserved for comparison
```

## Installation

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run The App

```bash
python -m streamlit run app/streamlit_app.py
```

If local model artefacts are missing, the app will show a friendly artefact-status message instead
of failing with an unexplained traceback.

The public dashboard still supports CSV validation and window creation with the bundled synthetic
sample even when local model binaries are absent.

## Public Classroom Demo Deployment

WissAI is deployment-ready for a public Streamlit Community Cloud classroom demo; hosted URL to be
added after Streamlit Cloud verification.

The public deployment uses only the bundled synthetic sample data, Teaching Mode, replay-mode
simulation, and `DemoPredictor`. It does not require private EEG data, private model binaries,
notebooks, TensorFlow, or local Windows paths.

Local run command:

```bash
python -m streamlit run app/streamlit_app.py
```

Deployment details and verification steps are in [docs/deployment.md](docs/deployment.md).
Screenshots should be added only after hosted deployment verification and must not show private
data, local paths, or unreviewed model outputs.

## Run Tests And Checks

```bash
python -m compileall src app tests scripts
python -m ruff check src app tests scripts
python -m ruff format --check src app tests scripts
python -m pytest -q
python scripts/smoke_deployment.py
```

For parity with CI after the platform scaffold, include scripts:

```bash
python -m compileall src app tests scripts
python -m ruff check src app tests scripts
python -m ruff format --check src app tests scripts
python -m pytest -q
python scripts/run_replay_session.py --csv Data/sample/sample_eeg.csv --demo-predictor --out reports/replay_sample_session.json
```

The current tests are lightweight and do not require local `.keras` or `.npy` artefacts.

## Model Artefacts

Large/generated artefacts such as `.keras`, `.npy`, generated outputs, and local virtual
environments are ignored by default. The app can use local artefacts when they are present, but a
fresh clone should not be assumed to contain model binaries.

Current local artefact discovery searches locations such as `eegnet_app/models/`, `models/`,
`Models/`, and the repository root. This repository currently uses the existing `Models/`
directory for model documentation to avoid moving research artefacts. See
[docs/artifact_policy.md](docs/artifact_policy.md) and
[Models/model_card.md](Models/model_card.md).

Before a public hosted demo, the project needs one of:

- a small consent-safe demo artefact committed intentionally;
- externally hosted model artefacts with documented download and checksums;
- a clearly labelled mock/demo mode for environments without model binaries.

## Dataset

The public-safe sample data is synthetic and lives in
[Data/sample/sample_eeg.csv](Data/sample/sample_eeg.csv). It has the required CSV schema and enough
rows to exercise validation/windowing, but it is not a real EEG recording and must not be used for
training, evaluation, or performance claims.

The local historical research CSV data under `Data/`, if retained locally, appears to include 10
command labels:

`call`, `cancel`, `go`, `help`, `left`, `no`, `right`, `select`, `stop`, `yes`.

Because EEG-style recordings may be sensitive physiological data, the full `Data/*.csv` set should
not be included in a public repository unless consent, licence, provenance, and release scope are
confirmed. See [Data/README.md](Data/README.md) and
[docs/data_governance.md](docs/data_governance.md).

The current local app artefact appears to support four labels:

`go`, `no`, `stop`, `yes`.

This mismatch is intentional to document honestly: the historical research scope was broader than
the currently productionised demo artefact. Full 10-command model alignment remains future work.
See [docs/data_governance.md](docs/data_governance.md).

## Methodology Summary

Current productionised workflow:

1. Validate uploaded CSV schema.
2. Select EEG channels `TP9`, `AF7`, `AF8`, `TP10`.
3. Create overlapping windows, currently defaulting to `40 x 4`.
4. Run model inference when compatible artefacts are available locally.
5. Show predictions and saved evaluation views.

Historical notebooks contain broader experimentation, but notebook-era metrics should not be used
as public performance claims unless rebuilt with recording-level splits. See
[docs/methodology.md](docs/methodology.md).

## ML Pipeline And Replay Runtime

The repository now includes first vertical slices for the long-term platform:

- Educational platform: Streamlit Teaching Mode v2 explains schema validation, windowing, feature
  extraction, leakage-aware evaluation, macro F1, confidence thresholds, replay simulation, and
  responsible data boundaries.
- Reproducible ML pipeline: YAML configs, dataset inventory, baseline training, and JSON reporting
  provide a testable foundation.
- Recording-level evaluation: grouped and class-balanced recording CV help prevent overlapping
  windows from the same recording appearing in both train and test splits.
- Replay-mode BCI runtime: CSV rows can be replayed through stream, window buffer, feature
  extraction, predictor interface, confidence thresholding, and session summary/log output.
- Production pathway: generated reports are kept out of git, model binaries are not saved by
  default, and private-data hooks are documented as local/institutional only.

See [docs/ml_pipeline.md](docs/ml_pipeline.md),
[docs/realtime_replay.md](docs/realtime_replay.md),
[docs/replay_inference.md](docs/replay_inference.md),
[docs/teaching_mode.md](docs/teaching_mode.md), and
[docs/teaching_lab.md](docs/teaching_lab.md).

Real hardware streaming is not implemented yet. `DemoPredictor` is deterministic simulation only,
not a trained EEG model. Replay mode is the engineering bridge for testing runtime interfaces
before any device-specific integration. Raw EEG data remains private unless a future release is
explicitly approved.

## Results

The Streamlit dashboard can compute an evaluation view when saved local arrays such as
`X_test_real.npy`, `y_test_real.npy`, and `label_classes.npy` are available. This README does not
publish those legacy artefact metrics because the model provenance, evaluation split, and training
pipeline still need formal documentation.

### Private Research Results

Private grouped-CV experiments show useful signal for 10-command EEG classification. The current
promoted replay-compatible private registry baseline reaches macro F1 around `0.67`. An earlier
exploratory grouped-CV run reached around `0.73`, but that result is not the locked promoted
baseline.

This sensitivity reinforces the need for more data, locked folds, and careful experiment tracking.

Raw EEG remains private. The public repository includes synthetic sample data, evaluation
framework code, templates, and public-safe aggregate summaries only:
[baseline summary](docs/experiments/private_10_command_baseline_summary.md) and
[improvement summary](docs/experiments/private_10_command_improvement_summary.md). See also the
[reproducibility note](docs/experiments/private_10_command_reproducibility_note.md).

These results are research evidence, not production reliability, clinical readiness, assistive
communication readiness, or real-time hardware evidence.

## Demo Media

No screenshot is committed yet. Add one after running the app with approved demo artefacts and
verifying that no private EEG data, local paths, or sensitive notebook output is visible.

## Limitations

Important limitations are documented in [docs/limitations.md](docs/limitations.md). In short:

- not live streaming;
- not medical or clinical-grade;
- current demo artefact appears four-class;
- private 10-command results are exploratory and not production-grade;
- EEG performance can vary across subject, session, device placement, and noise;
- training/inference preprocessing parity is still being formalised.

## Roadmap

- Expand the 10-command baseline with more approved recordings and recording-level evaluation.
- Align model artefacts with the full 10-command dataset where supported.
- Expand the reproducible training pipeline with approved datasets, documented preprocessing
  parity, calibration checks, and experiment tracking.
- Add model registry metadata, checksums, and promotion criteria.
- Produce a formal evaluation report.
- Verify and publish the Streamlit Community Cloud classroom demo URL.
- Add artefact hosting only after public-safe model release approval.
- Add deployment hardening, monitoring, and operational runbooks.
- Extend replay-mode runtime toward real hardware ingestion only after offline and simulation
  workflows are validated.

## Author

WISSEBO ABDULMAJID

Data Science & Computational Intelligence
