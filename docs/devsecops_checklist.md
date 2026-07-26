# DevSecOps Checklist

This checklist is a release gate, not a claim that every control is complete.

## Repository And Artefacts

- [ ] Run secret scanning before public release.
- [ ] Confirm no `.env`, keys, tokens, or `.streamlit/secrets.toml` are tracked.
- [ ] Confirm no raw EEG files are tracked beyond `Data/sample/sample_eeg.csv`.
- [ ] Confirm no notebooks are tracked.
- [ ] Confirm no `.keras`, `.npy`, `.joblib`, `.pkl`, `.h5`, or `.onnx` files are tracked.
- [ ] Confirm no `private_models/` directory is tracked.
- [ ] Confirm generated reports and runtime logs remain ignored.

## Dependency And Container Controls

- [x] Run frontend high-severity npm dependency audit in CI.
- [ ] Run broader dependency scanning in repository security tooling.
- [ ] Pin or constrain runtime dependencies.
- [x] Build backend and frontend container images in CI without pushing by default.
- [x] Run the API container as a non-root user.
- [x] Run the frontend container as a non-root user.
- [x] Validate Docker Compose configuration in CI.
- [x] Run Docker Compose backend/frontend runtime smoke checks in CI.
- [x] Apply Kubernetes manifests to kind and run service smoke checks in CI.
- [ ] Keep TensorFlow out of the public image unless a reviewed artefact release requires it.
- [ ] Use least-privilege service accounts for future hosted deployments.
- [ ] Use manual-only hosted deployment workflows with environment protection.
- [ ] Confirm Cloud Run and Artifact Registry resources are created only after explicit approval.
- [ ] Run hosted smoke validation after every managed deployment.

## API Controls

- [x] Validate required CSV schema before windowing or replay.
- [x] Enforce a configurable public row limit with `MAX_UPLOAD_ROWS`.
- [x] Return no raw EEG rows from replay responses.
- [x] Keep public API mode free of private model artefact loading.
- [x] Route browser API calls through same-origin Next.js routes.
- [x] Require `X-WissAI-Proxy-Token` for protected backend `/api/v1/*` calls in hosted mode.
- [x] Keep backend URL and proxy token out of `NEXT_PUBLIC_` variables.
- [x] Add request size limits at the Next.js proxy with `WISSAI_PROXY_MAX_BODY_BYTES`.
- [ ] Add rate limiting before multi-user public deployment.
- [ ] Add authentication and authorisation before private research mode.

## Logging And Privacy

- [ ] Log request metadata without raw EEG payloads.
- [ ] Avoid logging secrets, local paths, or uploaded CSV content.
- [ ] Define retention policy for future request logs.
- [ ] Add audit logging for future private artefact access.

## OWASP ASVS-Inspired API Review

- [ ] Validate and bound all inputs.
- [ ] Use explicit error handling without stack traces in responses.
- [ ] Separate public classroom mode from future private research mode.
- [ ] Document authentication boundaries before adding private endpoints.
- [ ] Document deployment network boundaries and allowed origins.
- [ ] Add dependency, container, and secret scans as release gates.

## Managed Hosting Controls

- [ ] Configure Vercel with server-only `WISSAI_API_BASE_URL`, `WISSAI_PROXY_TOKEN`,
  `WISSAI_PROXY_MAX_BODY_BYTES`, and `NEXT_TELEMETRY_DISABLED`.
- [ ] Configure Hugging Face with `WISSAI_REQUIRE_PROXY_TOKEN=true`,
  `WISSAI_ENABLE_DOCS=false`, explicit `WISSAI_ALLOWED_ORIGINS`,
  explicit `WISSAI_ALLOWED_HOSTS`, and the same `WISSAI_PROXY_TOKEN`.
- [ ] Confirm direct protected Hugging Face `/api/v1/*` calls without the proxy token return 403.
- [ ] Confirm frontend `/health`, `/api/v1/metadata`, and `/api/v1/replay` work through Vercel.
- [ ] Keep Supabase service-role credentials, OpenAI keys, and database URLs backend-only.
- [ ] Confirm `gcloud` is installed and authenticated before any Cloud Run deployment.
- [ ] Confirm the target project, region, Artifact Registry repository, and service names.
- [ ] Confirm Artifact Registry image names are explicit and commit/release tagged.
- [ ] Confirm deployment scripts do not enable APIs or create paid resources automatically.
- [ ] Confirm frontend server-only `WISSAI_API_BASE_URL` points to the deployed backend URL.
- [ ] Confirm Cloud Run deployments set the same `WISSAI_PROXY_TOKEN` on both services.
- [ ] Confirm hosted smoke tests pass for backend health, readiness, metadata, frontend root,
  frontend backend proxy, and replay.
- [ ] Keep GKE/Kubernetes as an advanced path; do not create a cluster without explicit approval.
- [ ] Do not claim production reliability until monitoring, alerting, SLOs, and incident response
  are designed and exercised.

## Release Gate

- [ ] `python -m compileall src app backend tests scripts`
- [ ] `python -m ruff check src app backend tests scripts`
- [ ] `python -m ruff format --check src app backend tests scripts`
- [ ] `python -m pytest -q`
- [ ] `python scripts/smoke_deployment.py`
- [ ] `python scripts/smoke_backend.py`
- [ ] `python scripts/smoke_platform_contract.py`
- [ ] `python scripts/validate_k8s_manifests.py`
- [ ] `python scripts/smoke_hosted_platform.py --backend-url "<backend-url>" --frontend-url
  "<frontend-url>"` after hosted deployment; this should verify direct protected backend calls are
  rejected and frontend proxy calls succeed.
- [ ] `docker build -t wissai-platform-api:ci .`
- [ ] `docker build -f frontend/Dockerfile -t wissai-platform-frontend:ci frontend`
- [ ] `docker compose config`
- [ ] `docker compose up --build -d wissai-api wissai-frontend`
- [ ] `python scripts/smoke_compose_runtime.py`
- [ ] `docker compose down`
- [ ] `python scripts/run_kind_smoke.py` when Docker, `kubectl`, and `kind` are available.
- [ ] `cd frontend && npm ci`
- [ ] `cd frontend && npm run lint`
- [ ] `cd frontend && npm run typecheck`
- [ ] `cd frontend && npm run build`
- [ ] `cd frontend && npm audit --audit-level=high`
- [ ] `git diff --check`
- [ ] Privacy and artefact scan repeated immediately before release.
