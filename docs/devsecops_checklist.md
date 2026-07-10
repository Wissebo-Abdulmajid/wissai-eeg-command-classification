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

## API Controls

- [x] Validate required CSV schema before windowing or replay.
- [x] Enforce a configurable public row limit with `MAX_UPLOAD_ROWS`.
- [x] Return no raw EEG rows from replay responses.
- [x] Keep public API mode free of private model artefact loading.
- [ ] Add request size limits at the proxy/container platform.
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

## Release Gate

- [ ] `python -m compileall src app backend tests scripts`
- [ ] `python -m ruff check src app backend tests scripts`
- [ ] `python -m ruff format --check src app backend tests scripts`
- [ ] `python -m pytest -q`
- [ ] `python scripts/smoke_deployment.py`
- [ ] `python scripts/smoke_backend.py`
- [ ] `python scripts/smoke_platform_contract.py`
- [ ] `python scripts/validate_k8s_manifests.py`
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
