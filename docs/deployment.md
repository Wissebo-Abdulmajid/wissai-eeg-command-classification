# Deployment Guide

WissAI's first public deployment target is a Streamlit Community Cloud classroom demo. The hosted
app is intended for students and lecturers who need to inspect the dashboard, Teaching Mode,
synthetic EEG lab, replay-mode simulation, and public-safe research summaries without cloning the
repository.

This deployment is educational. It is not a medical, clinical, assistive, emergency, live hardware,
or production reliability claim.

## Public Streamlit Deployment Purpose

The public Streamlit deployment should demonstrate:

- EEG-style CSV schema validation;
- fixed-size windowing from a synthetic sample;
- Teaching Mode v2 lessons and lecturer prompts;
- replay-mode simulation using `DemoPredictor`;
- public-safe aggregate research summaries and governance docs;
- clear missing-artefact handling when private model files are absent.

## Included

- `app/streamlit_app.py` as the Streamlit entrypoint.
- `Data/sample/sample_eeg.csv` as the only public CSV sample.
- `src/wissai` package modules for validation, preprocessing, feature extraction, replay sessions,
  demo prediction, evaluation helpers, and artefact discovery.
- Public documentation under `docs/`, including aggregate private research summaries.
- `requirements.txt` for public demo deployment dependencies.
- `.streamlit/config.toml` for safe public theme/config settings.
- `scripts/smoke_deployment.py` for local and CI deployment smoke checks.

## Intentionally Excluded

- Raw EEG recordings.
- Private model binaries and generated arrays.
- Notebooks.
- `.keras`, `.npy`, `.joblib`, `.pkl`, `.h5`, and `.onnx` artefacts.
- `.streamlit/secrets.toml` or any credentials.
- TensorFlow in the public deployment dependency set.
- Local Windows paths or private filesystem assumptions.

## Required Files

Minimum files required for the Streamlit Community Cloud classroom demo:

- `app/streamlit_app.py`
- `requirements.txt`
- `.streamlit/config.toml`
- `Data/sample/sample_eeg.csv`
- `src/wissai/**`
- `docs/**`

## Local Deployment Command

Install the public demo dependencies, then run:

```bash
python -m streamlit run app/streamlit_app.py
```

For an editable development install with tests:

```bash
python -m pip install -e ".[dev]"
python scripts/smoke_deployment.py
```

For optional local Keras model loading:

```bash
python -m pip install -e ".[keras]"
```

TensorFlow is imported lazily only when `load_keras_model` is called. Teaching Mode, replay mode,
the synthetic sample lab, CSV validation, and the demo predictor do not require TensorFlow.

## Streamlit Cloud Setup Checklist

- Repository: public WissAI GitHub repository.
- Branch: `main`.
- Main file path: `app/streamlit_app.py`.
- Python version: 3.12.
- Requirements file: `requirements.txt`.
- Secrets: none required.
- TensorFlow: do not add for the public classroom demo unless approved model artefacts are also
  added through a documented, public-safe process.

## Post-Deployment Verification

After Streamlit Cloud builds the app:

- Confirm the dashboard opens without a model artefact error blocking the page.
- Open Teaching Mode and verify lessons render.
- Open Replay Session and run the demo predictor with the bundled synthetic sample.
- Confirm `Data/sample/sample_eeg.csv` is the visible sample data source.
- Confirm no private data, local paths, notebooks, or model artefacts are visible.
- Confirm the app clearly labels demo prediction as simulation only.
- Run `python scripts/smoke_deployment.py` locally against the same branch before sharing the URL.

Screenshots should be added only after hosted deployment verification. Screenshots must not show
private data, local filesystem paths, secret values, or unreviewed model outputs.

## Troubleshooting

Dependency install failure:

- Confirm Streamlit Cloud is using Python 3.12.
- Confirm `requirements.txt` does not include TensorFlow for the public classroom demo.
- If dependency resolution still fails, compare package constraints with `pyproject.toml`.

Missing sample CSV:

- Confirm `Data/sample/sample_eeg.csv` is tracked in Git.
- Run `python scripts/smoke_deployment.py`; it fails fast if the sample is missing or invalid.

TensorFlow/Keras note:

- TensorFlow is optional and only needed for local `.keras` artefact loading.
- If a local model is requested without TensorFlow installed, `load_keras_model` raises an
  `ArtifactError` with installation guidance.
- Do not add TensorFlow to public Streamlit deployment unless the model artefact release process is
  approved and documented.

Streamlit cache issues:

- Use Streamlit Cloud's app reboot or cache clear controls after changing dependencies.
- Confirm no private cached files or secrets are added to the repository.

## Future Deployment Targets

Hugging Face Spaces:

- Use the same public dependency profile first.
- Keep the synthetic sample and demo predictor as the default public path.
- Add model artefacts only through an approved public-safe artefact policy.

Render:

- Add a minimal web service start command for Streamlit.
- Reuse `requirements.txt` unless a container image is introduced.

Docker:

- Add a Dockerfile only after validating the image locally.
- Keep TensorFlow out of the public image unless approved artefacts require it.

Institutional/private deployment:

- May include approved private EEG data or real model artefacts only under institutional controls.
- Requires documented provenance, access control, checksums, and a private deployment runbook.
- Must keep public claims aligned with validated evidence.
