# Release Checklist

Use this checklist before publishing a classroom deployment URL, GitHub release, or version tag.

## Pre-Release Checks

- Confirm `git status --short` contains only intentional release changes.
- Run `python -m compileall src app backend tests scripts`.
- Run `python -m ruff check src app backend tests scripts`.
- Run `python -m ruff format --check src app backend tests scripts`.
- Run `python -m pytest -q`.
- Run `python scripts/smoke_deployment.py`.
- Run `python scripts/smoke_backend.py`.
- Run `python scripts/smoke_platform_contract.py`.
- Run `python scripts/validate_k8s_manifests.py`.
- Run `docker build -t wissai-platform-api:ci .` when Docker is available.
- Run `docker build -f frontend/Dockerfile -t wissai-platform-frontend:ci frontend` when Docker is
  available.
- Run `docker compose config` when Docker Compose is available.
- Run `docker compose up --build -d wissai-api wissai-frontend` when Docker is available.
- Run `python scripts/smoke_compose_runtime.py` when Compose services are running.
- Run `docker compose down` after Compose validation.
- Run `python scripts/run_kind_smoke.py` when Docker, `kubectl`, and `kind` are available.
- Run `git diff --check`.

## CI Status

- Confirm GitHub Actions passes on `main` or the release branch.
- Confirm CI includes the deployment smoke check.
- Confirm CI includes the backend smoke check, platform contract smoke check, Kubernetes manifest
  validation, backend container build, frontend container build, frontend checks, Compose runtime
  smoke, and kind runtime smoke.
- Confirm CI does not require private data, model binaries, notebooks, or TensorFlow.

## Data And Privacy Check

- Confirm the only public CSV under `Data/` is `Data/sample/sample_eeg.csv`.
- Confirm raw EEG recordings are not tracked.
- Confirm documentation does not expose participant details, private paths, or sensitive metadata.
- Confirm screenshots, if added, show only synthetic data or reviewed public-safe outputs.

## Artefact Scan

- Confirm no `.keras`, `.npy`, `.joblib`, `.pkl`, `.h5`, or `.onnx` files are tracked.
- Confirm no `private_models/` directory is tracked.
- Confirm no `.streamlit/secrets.toml`, `.env`, keys, tokens, or credentials are tracked.
- Confirm generated reports and runtime logs remain ignored.

## README Claim Check

- Confirm README language stays educational and evidence-bounded.
- Confirm the project does not claim medical, clinical, assistive, emergency, live hardware, or
  production reliability readiness.
- Confirm demo predictor language is clearly labelled as simulation only.
- Confirm hosted URLs are not invented before actual deployment verification.

## Streamlit Deployment Smoke Check

- Confirm `requirements.txt` excludes TensorFlow for the public classroom demo.
- Confirm `.streamlit/config.toml` contains no secrets.
- Confirm `python scripts/smoke_deployment.py` passes.
- Confirm app startup succeeds without model artefacts.
- Confirm Teaching Mode and Replay Session work with the synthetic sample.

## API And Container Checklist

- Confirm `uvicorn backend.main:app --host 0.0.0.0 --port 8080` starts locally.
- Confirm `/health`, `/ready`, `/api/v1/metadata`, and `/api/v1/replay` work.
- Confirm replay responses contain event summaries only, not raw EEG rows.
- Confirm the Docker image starts as the FastAPI backend by default.
- Confirm `docker compose up --build -d wissai-api wissai-frontend` exposes the API on port
  `8080` and the frontend on port `3000`.
- Confirm `python scripts/smoke_compose_runtime.py` passes against the running Compose stack.
- Confirm the frontend container sets `WISSAI_API_BASE_URL` to the backend service URL.
- Confirm the optional Streamlit compose profile is teaching-only.

## Frontend Release Checklist

- Confirm `cd frontend && npm ci` succeeds.
- Confirm `cd frontend && npm run lint` succeeds.
- Confirm `cd frontend && npm run typecheck` succeeds.
- Confirm `cd frontend && npm run build` succeeds.
- Confirm `cd frontend && npm audit --audit-level=high` succeeds.
- Confirm `docker build -f frontend/Dockerfile -t wissai-platform-frontend:ci frontend` succeeds
  when Docker is available.

## Kubernetes Blueprint Checklist

- Confirm `python scripts/validate_k8s_manifests.py` passes.
- Confirm `deploy/k8s/deployment-frontend.yaml` and `service-frontend.yaml` are present.
- Confirm `python scripts/run_kind_smoke.py` passes when Docker, `kubectl`, and `kind` are
  available.
- Confirm ingress routes `/` to the frontend and `/api/v1`, `/health`, and `/ready` to the API.
- Confirm the manifests do not include `Secret`, `hostPath`, private data paths, or model paths.
- Confirm production registry image names are substituted before using these manifests outside
  kind/local testing.

## Post-Deployment Classroom Checklist

- Open the hosted dashboard URL.
- Verify Overview, Teaching Mode, and Replay Session tabs render.
- Run replay mode with `DemoPredictor`.
- Confirm the app shows public synthetic sample data only.
- Confirm no private artefact error blocks the app.
- Confirm no local filesystem paths or secrets are visible.
- Add screenshots only after this verification, and only if they remain public-safe.

## GitHub Release Checklist

- Summarise classroom deployment scope.
- Note that the release uses synthetic sample data and demo predictor only.
- Link `docs/deployment.md` and `docs/release_checklist.md`.
- Include verified hosted URLs only after actual deployment verification.
- Do not attach private model binaries, raw EEG data, notebooks, or generated private reports.

## Version Tag Checklist

- Confirm the version number or tag name matches the intended release.
- Confirm CI passes for the tagged commit.
- Confirm the deployment smoke check passes on the tagged commit.
- Confirm the artefact/privacy scan has been repeated immediately before tagging.
