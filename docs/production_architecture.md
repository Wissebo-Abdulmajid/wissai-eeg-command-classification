# Production Architecture Foundation

WissAI is moving from a single teaching dashboard toward a containerised
command-intelligence platform. The current public deployment foundation is a
FastAPI backend exposing the existing `src/wissai` ML core, a Next.js frontend
for the platform interface, and Streamlit retained for classroom teaching and
research inspection.

The platform should be framed as four coordinated surfaces:

- Classroom Studio: teaching EEG, ML, brain analytics, leakage, metrics, and
  replay simulation.
- Research Workbench: private experiments, grouped-CV evaluation, model registry
  planning, and reproducibility controls.
- BCI Runtime Layer: replay-mode command decoding now, with future live EEG
  adapters behind a separate safety and validation design.
- Device/IoT Command Interface: future accepted-command plugin layer for
  simulation first and tightly controlled device adapters later.

## Target System

```text
Browser
        |
        v
Vercel Next.js frontend gateway
  - Classroom Studio
  - Research Workbench
  - Replay Session
  - Governance and API docs
  - same-origin /health, /ready, /api/v1/* routes
  - server-side proxy with X-WissAI-Proxy-Token
        |
        v
Hugging Face FastAPI backend
  - public health/readiness
  - protected /api/v1/* proxy-token gate
        |
        v
src/wissai ML core
  - CSV validation
  - windowing
  - feature extraction
  - replay runtime
  - demo predictor
        |
        +--> synthetic public sample data
        +--> future private model registry
        +--> future live device adapter
        +--> future accepted-command device plugins
```

## Current Services

- `wissai-api`: FastAPI service on port `8080`.
- `wissai-frontend`: Next.js service on port `3000`.
- `wissai-streamlit`: optional teaching interface on port `8501`.
- `src/wissai`: reusable ML package shared by API, scripts, tests, and
  Streamlit.

## Why Streamlit Is Not The Final Production Frontend

Streamlit is valuable for teaching, inspection, and rapid research workflows. It
is not the right final platform boundary for a polished multi-user product UI,
API-first integration, governance pages, frontend state management, or a
separate backend security layer. It remains useful as a classroom interface, but
the serious platform path needs a backend API and a dedicated frontend.

## Frontend/API Boundary

The browser consumes the platform through same-origin frontend routes:
`/health`, `/ready`, and `/api/v1/*`. Next.js rewrites those paths to its
server-side `/api/backend/*` proxy, configured by server-only
`WISSAI_API_BASE_URL` and `WISSAI_PROXY_TOKEN`. The private backend URL and
proxy token must never be exposed through `NEXT_PUBLIC_` variables.

## Backend/API Boundary

The backend accepts public CSV text, validates schema, computes window counts,
runs replay simulation, and returns teaching content. It leaves `/health` and
`/ready` public, but protected `/api/v1/*` routes require the approved
`X-WissAI-Proxy-Token` when `WISSAI_REQUIRE_PROXY_TOKEN=true`. It does not
return raw EEG rows from replay responses and does not load private artefacts in
public mode.

## Deployment Targets

- Vercel plus Hugging Face Spaces as the selected zero-budget public review
  deployment route.
- Local Docker and `docker compose` for development and review, with HTTP
  smoke checks for backend, frontend, frontend proxy, and replay.
- Google Cloud Run as an advanced managed container path for separate backend
  and frontend services once release gates, credentials, and explicit
  cloud-resource approval are in place.
- Kubernetes manifests under `deploy/k8s/`, applied to kind in CI for runtime
  validation through port-forwarded service smoke checks.
- Institutional container hosting for private deployments that need controlled
  model artefacts or approved private data.

Cloud Run deployment uses Artifact Registry image names in this form:

```text
<region>-docker.pkg.dev/<project>/<repository>/<backend-service>:<image-tag>
<region>-docker.pkg.dev/<project>/<repository>/<frontend-service>:<image-tag>
```

The frontend service is configured at runtime with server-only
`WISSAI_API_BASE_URL` and `WISSAI_PROXY_TOKEN`. Hosted verification uses
`scripts/smoke_hosted_platform.py` against the backend and frontend public URLs,
including a direct protected-backend rejection check. The public deployment
remains synthetic-sample and demo-predictor only.

## Security Boundary

Public mode has no private artefacts and only the shared proxy token required to
bind the frontend gateway to the backend. Input validation, row limits,
non-root containers, raw-data response restrictions, frontend API proxying,
Docker Compose runtime checks, Kubernetes kind runtime checks, and CI smoke
checks are the first controls. Vercel/Hugging Face or Cloud Run deployment adds
managed HTTPS service URLs, but it does not by itself provide production
reliability, private-mode safety, or multi-user governance.
Authentication, authorisation, audit logging, rate limits, private model
registry access, and network policy remain future work for private deployments.

Device-control integrations must remain behind an accepted-command policy,
allowlisted adapters, dry-run defaults, safety interlocks, manual override, and
audit logging. The public platform does not perform real device actuation.

## Observability Gaps

The foundation does not yet include structured request logs, metrics, tracing,
external uptime checks, latency SLOs, alerting, or incident runbooks. Docker and
kind runtime checks, and hosted smoke tests validate deployability, not
production reliability. These controls should be added before any production
reliability claim.
