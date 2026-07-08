# Deployment And Demo Notes

## Local Setup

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

## Artefact Requirements

The app can start without model artefacts and will show a clear missing-artefact message. Inference
requires compatible local files such as:

- `best_cnn_lstm_model.keras`
- `label_classes.npy`
- optional saved evaluation arrays such as `X_test_real.npy` and `y_test_real.npy`

These files are ignored by Git by default. A hosted demo needs a documented artefact download or
hosting process.

The public sample CSV at `Data/sample/sample_eeg.csv` is synthetic and can be used to check upload
validation/windowing in a fresh clone. It does not provide real EEG performance evidence.

## Potential Deployment Targets

- Streamlit Community Cloud.
- Hugging Face Spaces.
- Render.
- Docker-based deployment later.

## Current Deployment Status

The project is local/demo-ready only. Hosted deployment is not configured yet.

## CI Status

GitHub Actions runs compile, ruff lint, ruff format check, and pytest. CI does not require model
artefacts or private data.

## Known Deployment Caveats

- TensorFlow dependency size can make deployment slower or resource-heavy.
- Model binaries are ignored and need a hosting/download plan.
- Full raw EEG data must be reviewed against the data governance policy before public release.
- No monitoring, alerting, or production observability is configured yet.
- No Dockerfile or container release process exists yet.
- Docker was not added in the current release-preparation pass because the runtime image would need
  TensorFlow, artefact-download handling, and local daemon validation. Add Docker after the artefact
  policy is finalised.
