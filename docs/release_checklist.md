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
- Run `python scripts/smoke_hosted_platform.py --backend-url "<backend-url>" --frontend-url
  "<frontend-url>"` after a real hosted deployment exists; direct protected backend calls should
  be rejected and frontend proxy calls should pass.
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
- Confirm protected `/api/v1/*` calls require `X-WissAI-Proxy-Token` when
  `WISSAI_REQUIRE_PROXY_TOKEN=true`.
- Confirm replay responses contain event summaries only, not raw EEG rows.
- Confirm the Docker image starts as the FastAPI backend by default.
- Confirm `docker compose up --build -d wissai-api wissai-frontend` exposes the API on port
  `8080` and the frontend on port `3000`.
- Confirm `python scripts/smoke_compose_runtime.py` passes against the running Compose stack.
- Confirm the frontend container sets server-only `WISSAI_API_BASE_URL` to the backend service URL.
- Confirm the frontend and backend share the same local/CI proxy token in Compose and kind smoke
  paths.
- Confirm the optional Streamlit compose profile is teaching-only.

## Frontend Release Checklist

- Confirm `cd frontend && npm ci` succeeds.
- Confirm `cd frontend && npm run lint` succeeds.
- Confirm `cd frontend && npm run typecheck` succeeds.
- Confirm `cd frontend && npm run build` succeeds.
- Confirm `cd frontend && npm audit --audit-level=high` succeeds.
- Confirm `docker build -f frontend/Dockerfile -t wissai-platform-frontend:ci frontend` succeeds
  when Docker is available.

## Vercel And Hugging Face Review Checklist

- Confirm Vercel has server-only `WISSAI_API_BASE_URL`, `WISSAI_PROXY_TOKEN`,
  `WISSAI_PROXY_MAX_BODY_BYTES`, and `NEXT_TELEMETRY_DISABLED`.
- Confirm Hugging Face has `APP_ENV=production`, explicit allowed origins/hosts,
  `WISSAI_REQUIRE_PROXY_TOKEN=true`, `WISSAI_ENABLE_DOCS=false`, and the same
  `WISSAI_PROXY_TOKEN`.
- Confirm browser code calls same-origin `/health`, `/ready`, and `/api/v1/*` only.
- Confirm direct Hugging Face `/api/v1/metadata` without token returns 403.
- Confirm Vercel `/health`, `/api/v1/metadata`, and `/api/v1/replay` pass hosted smoke checks.
- Confirm Supabase service-role keys, OpenAI keys, and database URLs are not configured in the
  frontend unless a future server-side route deliberately requires them.
- Confirm this is described as a zero-budget public review deployment, not a production SLA.

## Cloud Run Launch Checklist

- Confirm `gcloud --version` succeeds.
- Confirm `gcloud auth list` shows the intended active account.
- Confirm `gcloud config get-value project` matches the intended project.
- Confirm `gcloud config get-value run/region` matches the intended region.
- Confirm Cloud Run and Artifact Registry APIs are enabled only after explicit approval.
- Confirm the Artifact Registry Docker repository exists before running deployment scripts.
- Confirm `GCP_PROJECT_ID`, `GCP_REGION`, `ARTIFACT_REPOSITORY`, `BACKEND_SERVICE_NAME`,
  `FRONTEND_SERVICE_NAME`, `IMAGE_TAG`, `APP_ENV`, `WISSAI_MODE`, `LOG_LEVEL`,
  `MAX_UPLOAD_ROWS`, `DEMO_MAX_WINDOWS`, and `WISSAI_PROXY_TOKEN` are explicit.
- Confirm `CONFIRM_CLOUD_RUN_DEPLOY=YES` is set only after cost/resource approval.
- Confirm image names follow
  `<region>-docker.pkg.dev/<project>/<repository>/<service>:<image-tag>`.
- Run `scripts/deploy_cloud_run.sh` or `scripts/deploy_cloud_run.ps1`.
- Run `python scripts/smoke_hosted_platform.py --backend-url "<backend-url>" --frontend-url
  "<frontend-url>"`.
- Fill a deployment record from `docs/deployment_record_template.md` using only real URLs.
- Confirm rollback revisions are known for backend and frontend.
- Do not claim production reliability until monitoring, alerting, SLOs, and incident response
  are implemented and exercised.

## Kubernetes Blueprint Checklist

- Confirm `python scripts/validate_k8s_manifests.py` passes.
- Confirm `deploy/k8s/deployment-frontend.yaml` and `service-frontend.yaml` are present.
- Confirm `python scripts/run_kind_smoke.py` passes when Docker, `kubectl`, and `kind` are
  available.
- Confirm public ingress routes `/`, `/api/v1`, `/health`, and `/ready` to the frontend gateway.
- Confirm real clusters provide `WISSAI_PROXY_TOKEN` from deployment secrets rather than the
  checked-in local/kind fake token.
- Confirm the manifests do not include `Secret`, `hostPath`, private data paths, or model paths.
- Confirm production registry image names are substituted before using these manifests outside
  kind/local testing.
- Confirm no GKE or external cluster is created without explicit cluster-cost approval.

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
