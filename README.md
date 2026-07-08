# WissAI: EEG Command Classification Demo

Research prototype for EEG-based command classification with a productionised Streamlit
inference dashboard.

WissAI explores classification of mental/imagined command patterns from EEG-style CSV data
containing channels such as `TP9`, `AF7`, `AF8`, and `TP10`. The current productionised scope is
an offline demo workflow: validate EEG CSV files, create fixed-size windows, load local model
artefacts when present, run sample or uploaded-file inference, and show saved evaluation outputs.

## What This Project Is Not

WissAI is not a medical device, not clinical-grade, not a guaranteed assistive communication
product, and not a mind-reading system. The current repository does not implement live EEG device
streaming. Real-time Muse-style integration is future work.

## Current Scope

Implemented scope:

- offline EEG CSV/sample inference;
- research/evaluation dashboard in Streamlit;
- model and label artefact discovery from local folders;
- schema validation for EEG CSV uploads;
- fixed-size sliding-window preprocessing;
- reusable Python package under `src/wissai`;
- pytest, ruff, and GitHub Actions CI.

Future scope:

- reproducible model-training pipeline;
- documented 10-command model alignment;
- hosted demo with documented artefact download/checksum process;
- optional real-time EEG stream ingestion after the offline workflow is stable.

## Key Features

- Polished Streamlit dashboard with Overview, Try the Demo, Upload CSV, Evaluation, Methodology,
  and Limitations sections: [app/streamlit_app.py](app/streamlit_app.py)
- EEG CSV schema validation: [src/wissai/data_schema.py](src/wissai/data_schema.py)
- Sliding-window preprocessing: [src/wissai/preprocessing.py](src/wissai/preprocessing.py)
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
  data_schema.py            # User-facing CSV validation
  preprocessing.py          # Minimal inference-time windowing
  model_loader.py           # Local artefact discovery/loading
  inference.py              # Model prediction wrapper
  evaluation.py             # Confusion matrix/report helpers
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

## Run Tests And Checks

```bash
python -m compileall src app tests
python -m ruff check src app tests
python -m ruff format --check src app tests
python -m pytest -q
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

Historical notebooks contain broader experimentation, but that training workflow has not yet been
converted into a reproducible production pipeline. See [docs/methodology.md](docs/methodology.md).

## Results

The Streamlit dashboard can compute an evaluation view when saved local arrays such as
`X_test_real.npy`, `y_test_real.npy`, and `label_classes.npy` are available. This README does not
publish benchmark metrics yet because the model provenance, evaluation split, and training pipeline
still need formal documentation.

## Demo Media

No screenshot is committed yet. Add one after running the app with approved demo artefacts and
verifying that no private EEG data, local paths, or sensitive notebook output is visible.

## Limitations

Important limitations are documented in [docs/limitations.md](docs/limitations.md). In short:

- not live streaming;
- not medical or clinical-grade;
- current demo artefact appears four-class;
- EEG performance can vary across subject, session, device placement, and noise;
- training/inference preprocessing parity is still being formalised.

## Roadmap

- Align model artefacts with the full 10-command dataset where supported.
- Convert notebook experiments into a reproducible training pipeline.
- Add model registry metadata, checksums, and promotion criteria.
- Produce a formal evaluation report.
- Add public demo deployment instructions and artefact hosting.
- Add deployment hardening, monitoring, and operational runbooks.
- Explore future real-time Muse/EEG streaming only after offline reliability is established.

## Author

WISSEBO ABDULMAJID

Data Science & Computational Intelligence
