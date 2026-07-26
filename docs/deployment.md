# Deployment Guide

WissAI has three public deployment surfaces today: a FastAPI backend, a
Next.js frontend, and an optional Streamlit classroom dashboard for teaching
and research inspection. The selected zero-budget public review route is
Vercel for the frontend gateway and a Hugging Face Docker Space for the
public-safe FastAPI backend. Docker Compose, Kubernetes, and Cloud Run remain
professional advanced deployment paths.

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
- container hosting on a managed container or institutional platform.

## Next.js Frontend Deployment Purpose

The frontend service is the public platform gateway for:

- Classroom Studio, Research Workbench, replay, governance, and API docs pages;
- browser calls to same-origin `/health`, `/ready`, and `/api/v1/*` routes;
- server-side proxying from `/api/backend/*` to the FastAPI backend;
- keeping `WISSAI_API_BASE_URL` and `WISSAI_PROXY_TOKEN` server-only;
- deployment as a standalone Next.js container on port `3000`.

## Deployment Tiers

### 1. Local Developer Mode

Use this mode for day-to-day development, tests, and public-safe API or
Streamlit review. It runs locally from source and uses the bundled synthetic
sample only.

### 2. Public Classroom Container Mode

Use Docker or `docker compose` to run the public FastAPI backend and Next.js
frontend together, with the optional Streamlit teaching profile when needed.
This path is runtime-tested locally and in CI with HTTP smoke checks.

### 3. Zero-Budget Public Review Deployment

Use Vercel for the public Next.js gateway and Hugging Face Spaces for the
public-safe FastAPI backend. The browser must call the Vercel domain only:
`/health`, `/ready`, and `/api/v1/*`. Next.js rewrites those paths to its
server-side proxy and forwards to the Hugging Face backend with
`X-WissAI-Proxy-Token`.

The Hugging Face backend should leave `/health` and `/ready` public while
rejecting direct protected `/api/v1/*` calls that do not include the approved
proxy token. This is a zero-budget public review deployment with
enterprise-style boundaries; it is not a production SLA.

### 4. Managed Container Deployment

Cloud Run or an institutional container host can run separate public backend
and frontend container services without requiring Kubernetes. The frontend
service must set server-only `WISSAI_API_BASE_URL` and `WISSAI_PROXY_TOKEN`.
Cloud Run is an advanced managed path, not the selected zero-budget launch
target.

### 5. Kubernetes Deployment Blueprint

`deploy/k8s/` contains Kubernetes scaffolding for teams that need a cluster
deployment reference. The manifests are applied to a real kind cluster in CI and
smoke-tested through port-forwarded services. They are not proof of production
reliability.

The blueprint includes a namespace, non-secret ConfigMap, FastAPI Deployment
and Service, Next.js Deployment and Service, provider-specific Ingress
placeholder, and optional HPA example. It intentionally does not mount private
data, private models, raw EEG, or secrets.

### 6. Private Research Deployment Later

Private research deployment may include approved private EEG data or model
artefacts only after separate approval, provenance review, security design, and
institutional controls. This public repository does not include those artefacts.

### 7. Future Live BCI Deployment Later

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
- `frontend/` as the Next.js public platform interface.
- `frontend/Dockerfile` and `frontend/.dockerignore` for the frontend image.
- `scripts/smoke_platform_contract.py` for full platform contract checks.
- `scripts/smoke_compose_runtime.py` for Docker Compose HTTP runtime checks.
- `scripts/smoke_k8s_runtime.py` and `scripts/run_kind_smoke.py` for Kubernetes runtime checks.
- `Dockerfile`, `docker-compose.yml`, and `.dockerignore` for container builds.
- `deploy/k8s/` as optional Kubernetes deployment scaffolding for the public platform.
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

## Local Development Commands

Run the backend:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8080
```

Run the frontend:

```bash
cd frontend
npm ci
export WISSAI_API_BASE_URL="http://localhost:8080"
npm run dev
```

The frontend opens at `http://localhost:3000`. Browser code calls same-origin
`/health`, `/ready`, and `/api/v1/*`; Next.js rewrites those requests to
`/api/backend/*` and forwards them server-side. `WISSAI_PROXY_TOKEN` is
optional in local development and required when `NODE_ENV=production`.

Run the optional Streamlit teaching interface:

```bash
python -m streamlit run app/streamlit_app.py
```

Run public smoke checks:

```bash
python scripts/smoke_deployment.py
python scripts/smoke_backend.py
python scripts/smoke_platform_contract.py
```

For an editable development install with tests:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Docker Deployment Commands

Build the backend and frontend images:

```bash
docker build -t wissai-platform-api:local .
docker build -f frontend/Dockerfile -t wissai-platform-frontend:local frontend
```

Run the integrated stack:

```bash
docker compose up --build -d wissai-api wissai-frontend
```

The API listens on `http://localhost:8080`; the frontend listens on
`http://localhost:3000`; the frontend container receives
`WISSAI_API_BASE_URL=http://wissai-api:8080`. Compose also sets
`WISSAI_REQUIRE_PROXY_TOKEN=true` and a clearly fake local proxy token shared
between the backend and frontend for runtime smoke validation.

Run the Compose runtime smoke check:

```bash
python scripts/smoke_compose_runtime.py
```

Stop and clean up Compose services:

```bash
docker compose down
```

Run the optional Streamlit teaching profile:

```bash
docker compose --profile teaching up --build wissai-streamlit
```

Validate Compose without starting services:

```bash
docker compose config
```

For optional local Keras model loading:

```bash
python -m pip install -e ".[keras]"
```

TensorFlow is imported lazily only when `load_keras_model` is called. Teaching Mode, replay mode,
the synthetic sample lab, CSV validation, and the demo predictor do not require TensorFlow.

## Kubernetes Blueprint Commands

Validate the Kubernetes blueprint without connecting to a cluster:

```bash
python scripts/validate_k8s_manifests.py
```

Run the kind runtime smoke path when Docker, `kubectl`, and `kind` are
available:

```bash
python scripts/run_kind_smoke.py
```

The kind smoke script builds `wissai-platform:latest` and
`wissai-frontend:latest`, loads both images into kind, applies the namespace,
ConfigMap, deployments, and services, waits for both rollouts, port-forwards the
API to `127.0.0.1:18080` and frontend to `127.0.0.1:13000`, and runs
`python scripts/smoke_k8s_runtime.py`.

The checked-in Kubernetes ConfigMap uses the clearly fake
`local-k8s-proxy-token` only for local kind/CI runtime validation. Real
clusters should provide `WISSAI_PROXY_TOKEN` from the deployment platform's
secret manager or a Kubernetes Secret created outside the public repository.

Keep the test cluster for debugging:

```bash
python scripts/run_kind_smoke.py --keep-cluster
```

Manual cleanup:

```bash
kind delete cluster --name wissai-runtime-smoke
```

For a real cluster, replace image names with an approved registry path, define
image pull policy, ingress class, host, TLS, and provider annotations first,
then apply:

```bash
kubectl apply -f deploy/k8s/namespace.yaml
kubectl apply -f deploy/k8s/configmap.yaml
kubectl apply -f deploy/k8s/deployment-api.yaml
kubectl apply -f deploy/k8s/service-api.yaml
kubectl apply -f deploy/k8s/deployment-frontend.yaml
kubectl apply -f deploy/k8s/service-frontend.yaml
kubectl apply -f deploy/k8s/ingress-example.yaml
```

The example ingress routes `/` to the frontend and `/api/v1`, `/health`, and
`/ready` to the frontend gateway for public traffic unless a platform owner
deliberately exposes direct backend health checks. The frontend's internal
`/api/backend/*` proxy remains handled by Next.js.

## Vercel And Hugging Face Public Review Deployment

Use this path for the current zero-budget public review deployment.

Vercel frontend server-side variables:

```bash
WISSAI_API_BASE_URL="https://your-hugging-face-space.hf.space"
WISSAI_PROXY_TOKEN="<same-random-token-as-backend>"
WISSAI_PROXY_MAX_BODY_BYTES="1000000"
NEXT_TELEMETRY_DISABLED="1"
```

Hugging Face backend variables:

```bash
APP_ENV="production"
LOG_LEVEL="INFO"
WISSAI_MODE="public_classroom"
WISSAI_PROJECT_ROOT="/home/user/app"
MAX_UPLOAD_ROWS="5000"
DEMO_MAX_WINDOWS="100"
WISSAI_REQUIRE_PROXY_TOKEN="true"
WISSAI_ENABLE_DOCS="false"
WISSAI_ALLOWED_ORIGINS="https://your-vercel-domain.vercel.app"
WISSAI_ALLOWED_HOSTS="localhost,127.0.0.1,*.hf.space,your-space-name.hf.space"
WISSAI_PROXY_TOKEN="<same-random-token-as-frontend>"
```

Do not use `NEXT_PUBLIC_` for the backend URL, proxy token, Supabase privileged
keys, OpenAI keys, or database credentials. Supabase service-role credentials
and `DATABASE_URL` are backend-only. Supabase anon/publishable keys may be
frontend-visible only after Row Level Security is designed, enabled, and
reviewed. OpenAI keys must remain backend-only unless a future server-side
Next.js route is deliberately introduced and reviewed.

Hosted smoke validation for this path should confirm:

- backend `/health` direct returns 200;
- backend `/ready` direct returns 200;
- backend `/api/v1/metadata` direct without token returns 403;
- frontend `/health` returns 200 through the Vercel proxy;
- frontend `/api/v1/metadata` returns 200 through the Vercel proxy;
- frontend `/api/v1/replay` works and returns no raw EEG rows.

```bash
python scripts/smoke_hosted_platform.py --backend-url "<real-backend-url>" --frontend-url "<real-frontend-url>"
```

Do not document a hosted URL until it exists and passes the hosted smoke check.

## Advanced Managed Container Deployment

Use two services:

- Backend service: build from root `Dockerfile`, expose port `8080`.
- Frontend service: build from `frontend/Dockerfile`, expose port `3000`, set
  server-only `WISSAI_API_BASE_URL` to the backend service URL, and set the
  same `WISSAI_PROXY_TOKEN` on both services.
- Replace local Kubernetes image names (`wissai-platform:latest` and
  `wissai-frontend:latest`) with real registry image references before applying
  manifests to an external cluster.

Safe public variables are listed in `.env.example`. Do not place secrets,
private model paths, raw EEG paths, real deployment tokens, or credentials in
tracked files.
No hosted production URL is documented until a deployment is actually created
and verified.

### Google Cloud Run Launch Path

Cloud Run remains the advanced managed container launch path. The current
zero-budget public review path is Vercel plus Hugging Face, but the Cloud Run
package still supports:

- one public backend Cloud Run service;
- one public frontend Cloud Run service;
- Artifact Registry Docker images;
- the hosted smoke test in `scripts/smoke_hosted_platform.py`;
- a deployment record based on `docs/deployment_record_template.md`.

Actual deployment must not start until the project owner confirms cloud costs
and resource creation. The deployment scripts do not enable APIs, create a
project, create service accounts, or create the Artifact Registry repository.

Install and authenticate Google Cloud CLI before deployment:

```bash
gcloud --version
gcloud auth login
gcloud config set project <gcp-project-id>
gcloud config set run/region <region>
gcloud auth list
gcloud config get-value project
gcloud config get-value run/region
```

Enable APIs only after explicit approval:

```bash
gcloud services enable run.googleapis.com artifactregistry.googleapis.com --project <gcp-project-id>
```

Create the Artifact Registry repository only after explicit approval:

```bash
gcloud artifacts repositories create <artifact-repository> \
  --repository-format=docker \
  --location=<region> \
  --project=<gcp-project-id>
```

Required deployment variables:

```bash
export GCP_PROJECT_ID="<gcp-project-id>"
export GCP_REGION="<region>"
export ARTIFACT_REPOSITORY="<artifact-repository>"
export BACKEND_SERVICE_NAME="<backend-service-name>"
export FRONTEND_SERVICE_NAME="<frontend-service-name>"
export IMAGE_TAG="<git-commit-or-release-tag>"
export APP_ENV="production"
export WISSAI_MODE="public_classroom"
export LOG_LEVEL="INFO"
export MAX_UPLOAD_ROWS="5000"
export DEMO_MAX_WINDOWS="25"
export WISSAI_PROXY_TOKEN="<shared-random-proxy-token>"
export CONFIRM_CLOUD_RUN_DEPLOY="YES"
```

PowerShell uses the same variable names through `$env:<name>`.

Artifact Registry image naming convention:

```text
<region>-docker.pkg.dev/<project>/<repository>/<backend-service>:<image-tag>
<region>-docker.pkg.dev/<project>/<repository>/<frontend-service>:<image-tag>
```

Run the Bash deployment script:

```bash
bash scripts/deploy_cloud_run.sh
```

Run the PowerShell deployment script:

```powershell
.\scripts\deploy_cloud_run.ps1
```

The scripts build both images, push them, deploy the backend with
`WISSAI_REQUIRE_PROXY_TOKEN=true`, capture the backend URL, deploy the frontend
with server-only `WISSAI_API_BASE_URL` and `WISSAI_PROXY_TOKEN`, and print both
hosted URLs. The backend image copies only `Data/sample/` from the public data
tree. Do not commit the proxy token or place it in documentation.

Run hosted smoke validation:

```bash
python scripts/smoke_hosted_platform.py --backend-url "<backend-url>" --frontend-url "<frontend-url>"
```

The hosted smoke test checks:

- backend `/health`;
- backend `/ready`;
- backend `/api/v1/metadata` direct without a proxy token returns 403;
- frontend `/`;
- frontend `/health`;
- frontend `/api/v1/metadata`;
- replay through the frontend proxy using synthetic sample CSV;
- replay response does not return raw EEG channel rows.

Record the real deployment in a new file based on
`docs/deployment_record_template.md`. Do not fill placeholder or fake URLs.

### Cloud Run Rollback

List revisions:

```bash
gcloud run revisions list --service <service-name> --region <region> --project <gcp-project-id>
```

Route all traffic to a previous ready revision:

```bash
gcloud run services update-traffic <service-name> \
  --region <region> \
  --project <gcp-project-id> \
  --to-revisions <previous-revision>=100
```

Rollback should be followed by the hosted smoke test and a deployment record
update.

### GitHub Actions Deployment

`.github/workflows/deploy-cloud-run.yml` is manual-only through
`workflow_dispatch`. It does not run on push or pull request. It expects a
GitHub environment named `cloud-run`, repository or environment variables for
the required deployment settings, and a secret named
`GCP_SERVICE_ACCOUNT_KEY_JSON` unless the workflow is adapted to Workload
Identity Federation.

Required GitHub variables:

- `GCP_PROJECT_ID`
- `GCP_REGION`
- `ARTIFACT_REPOSITORY`
- `BACKEND_SERVICE_NAME`
- `FRONTEND_SERVICE_NAME`
- `APP_ENV`
- `WISSAI_MODE`
- `LOG_LEVEL`
- `MAX_UPLOAD_ROWS`
- `DEMO_MAX_WINDOWS`
- `WISSAI_PROXY_TOKEN` as a secret, not a repository variable

Manual inputs:

- `image_tag`
- `confirm_deploy`, which must equal `DEPLOY`

The workflow builds and deploys both services through
`scripts/deploy_cloud_run.sh`, then runs the hosted smoke test against the
returned URLs.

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

- Use the backend Docker Space behind the Vercel frontend proxy for the zero-budget review path.
- Keep the synthetic sample and demo predictor as the default public path.
- Keep `WISSAI_REQUIRE_PROXY_TOKEN=true` and docs disabled unless explicitly reviewing local docs.
- Add model artefacts only through an approved public-safe artefact policy.

Render:

- Add a minimal web service start command for Streamlit.
- Reuse `requirements.txt` unless a container image is introduced.

Docker and managed containers:

- The backend container runs FastAPI on port `8080`.
- The frontend container runs Next.js on port `3000`.
- Wire the frontend server to the backend with server-only `WISSAI_API_BASE_URL` and
  `WISSAI_PROXY_TOKEN`.
- Docker Compose is runtime-tested with backend, frontend, proxy, and replay smoke checks.
- Keep TensorFlow out of public images unless approved artefacts require it.
- Build images in CI as a readiness gate; do not push or deploy automatically until a release
  process is approved.
- Cloud Run or institutional container hosting can run the two services after normal release and
  platform verification gates pass.

Kubernetes:

- `deploy/k8s/` is applied to kind in CI for runtime validation.
- Treat `deploy/k8s/` as provider-neutral scaffolding, not a deploy-and-forget release process.
- Replace the example image, host, ingress class, TLS settings, and registry policy for a real
  cluster.
- Use GKE only after explicit cluster-creation approval, budget confirmation, IAM design, and
  operational ownership are documented.
- Add authentication, authorisation, rate limiting, audit logging, network policy, monitoring,
  alerts, and secrets management before any private or multi-user reliability claim.
- Do not add private data or model mounts to the public blueprint.

Institutional/private deployment:

- May include approved private EEG data or real model artefacts only under institutional controls.
- Requires documented provenance, access control, checksums, and a private deployment runbook.
- Must keep public claims aligned with validated evidence.
