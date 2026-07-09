# Production Architecture Foundation

WissAI is moving from a single teaching dashboard toward a containerised
command-intelligence platform. The current public deployment target is a FastAPI
backend exposing the existing `src/wissai` ML core, with Streamlit retained for
classroom teaching and research inspection.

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
Browser / future Next.js frontend
        |
        v
FastAPI backend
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
- `wissai-streamlit`: optional teaching interface on port `8501`.
- `src/wissai`: reusable ML package shared by API, scripts, tests, and
  Streamlit.

## Why Streamlit Is Not The Final Production Frontend

Streamlit is valuable for teaching, inspection, and rapid research workflows. It
is not the right final platform boundary for a polished multi-user product UI,
API-first integration, governance pages, frontend state management, or a
separate backend security layer. It remains useful as a classroom interface, but
the serious platform path needs a backend API and a dedicated frontend.

## Future Next.js Frontend

M11B should introduce a premium Next.js/React frontend that consumes the FastAPI
contract. It should provide responsive pages for teaching labs, replay sessions,
research summaries, governance, and API documentation without embedding backend
logic in the browser.

## Backend/API Boundary

The backend accepts public CSV text, validates schema, computes window counts,
runs replay simulation, and returns teaching content. It does not return raw EEG
rows from replay responses. It does not load private artefacts in public mode.

## Deployment Targets

- Local Docker and `docker compose` for development and review.
- Cloud Run for a simple container-hosted API once release gates pass.
- Kubernetes manifests under `deploy/k8s/` as optional deployment scaffolding,
  not a requirement for the public classroom release and not a reliability
  claim.
- Institutional container hosting for private deployments that need controlled
  model artefacts or approved private data.

## Security Boundary

Public mode has no secrets and no private artefacts. Input validation, row
limits, non-root containers, raw-data response restrictions, and CI smoke checks
are the first controls. Authentication, authorisation, audit logging, rate
limits, private model registry access, and network policy remain future work for
private deployments.

Device-control integrations must remain behind an accepted-command policy,
allowlisted adapters, dry-run defaults, safety interlocks, manual override, and
audit logging. The public platform does not perform real device actuation.

## Observability Gaps

The foundation does not yet include structured request logs, metrics, tracing,
uptime checks, latency SLOs, alerting, or incident runbooks. These should be
added before any production reliability claim.
