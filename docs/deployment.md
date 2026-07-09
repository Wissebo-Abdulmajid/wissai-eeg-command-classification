# Deployment Guide

WissAI has two public deployment surfaces today: a FastAPI backend as the
container-ready platform foundation and a Streamlit classroom dashboard for
teaching and research inspection. The hosted Streamlit app remains useful for
students and lecturers, but it is not the final production architecture.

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

## FastAPI Backend Deployment Purpose

The API service is the serious deployment foundation for:

- health and readiness checks;
- public metadata over supported columns, feature sets, labels, modes, and limitations;
- CSV schema validation from request text;
- window-count summaries without raw EEG rows;
- replay simulation with `DemoPredictor` or dry-run mode;
- structured teaching lesson metadata;
- container hosting on Cloud Run or an institutional platform.

## Deployment Tiers

### 1. Local Developer Mode

Use this mode for day-to-day development, tests, and public-safe API or
Streamlit review. It runs locally from source and uses the bundled synthetic
sample only.

### 2. Public Classroom Container Mode

Use Docker or `docker compose` to run the public FastAPI backend, with the
optional Streamlit teaching profile when needed. This is the default container
path for classroom review and CI image build checks.

### 3. Managed Container Deployment

Cloud Run or an institutional container host can run the public API image
without requiring Kubernetes. This is the preferred simple hosted target for the
public classroom release once normal release gates pass.

### 4. Kubernetes Deployment Blueprint

`deploy/k8s/` contains Kubernetes scaffolding for teams that need a cluster
deployment reference. These manifests are a blueprint only. They are not
required for the public classroom release and are not proof of production
reliability.

The blueprint includes a namespace, non-secret ConfigMap, FastAPI Deployment,
ClusterIP Service, provider-specific Ingress placeholder, and optional HPA
example. It intentionally does not mount private data, private models, raw EEG,
or secrets.

### 5. Private Research Deployment Later

Private research deployment may include approved private EEG data or model
artefacts only after separate approval, provenance review, security design, and
institutional controls. This public repository does not include those artefacts.

### 6. Future Live BCI Deployment Later

Future live BCI or device-adapter deployment requires a separate safety,
authentication, authorisation, observability, rejection-policy, and operational
readiness design. The current public release is replay-mode and simulation only.

## Included

- `app/streamlit_app.py` as the Streamlit entrypoint.
- `Data/sample/sample_eeg.csv` as the only public CSV sample.
- `src/wissai` package modules for validation, preprocessing, feature extraction, replay sessions,
  demo prediction, evaluation helpers, and artefact discovery.
- Public documentation under `docs/`, including aggregate private research summaries.
- `requirements.txt` for public demo deployment dependencies.
- `.streamlit/config.toml` for safe public theme/config settings.
- `scripts/smoke_deployment.py` for local and CI deployment smoke checks.
- `backend/` as the FastAPI API package.
- `scripts/smoke_backend.py` for API smoke checks.
- `Dockerfile`, `docker-compose.yml`, and `.dockerignore` for container builds.
- `deploy/k8s/` as optional Kubernetes deployment scaffolding for the public API.
- `scripts/validate_k8s_manifests.py` for Kubernetes manifest validation without a cluster.

## Intentionally Excluded

- Raw EEG recordings.
- Private model binaries and generated arrays.
- Notebooks.
- `.keras`, `.npy`, `.joblib`, `.pkl`, `.h5`, and `.onnx` artefacts.
- `.streamlit/secrets.toml` or any credentials.
- TensorFlow in the public deployment dependency set.
- Local Windows paths or private filesystem assumptions.
- Secrets in images or compose files.

## Required Files

Minimum files required for the Streamlit Community Cloud classroom demo:

- `app/streamlit_app.py`
- `requirements.txt`
- `.streamlit/config.toml`
- `Data/sample/sample_eeg.csv`
- `src/wissai/**`
- `docs/**`

## Local Deployment Command

Run the API:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8080
```

Run the backend smoke check:

```bash
python scripts/smoke_backend.py
```

Build and run the backend container:

```bash
docker build -t wissai-platform:local .
docker compose up wissai-api
```

The API listens on `http://localhost:8080`.

Validate the Kubernetes blueprint without connecting to a cluster:

```bash
python scripts/validate_k8s_manifests.py
```

Run the optional Streamlit teaching interface:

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

Docker and Cloud Run:

- The default container command runs the FastAPI backend on port `8080`.
- Keep TensorFlow out of the public image unless approved artefacts require it.
- Build images in CI as a readiness gate; do not push or deploy automatically until a release
  process is approved.
- Cloud Run or institutional container hosting are the preferred serious platform targets.

Kubernetes:

- Treat `deploy/k8s/` as provider-neutral scaffolding, not a deploy-and-forget release process.
- Replace the example image, host, ingress class, TLS settings, and registry policy for a real
  cluster.
- Add authentication, authorisation, rate limiting, audit logging, network policy, monitoring,
  alerts, and secrets management before any private or multi-user reliability claim.
- Do not add private data or model mounts to the public blueprint.

Institutional/private deployment:

- May include approved private EEG data or real model artefacts only under institutional controls.
- Requires documented provenance, access control, checksums, and a private deployment runbook.
- Must keep public claims aligned with validated evidence.
