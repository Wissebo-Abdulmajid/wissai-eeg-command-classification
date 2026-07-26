# Frontend Blueprint

WissAI provides a polished Next.js/React frontend on top of the FastAPI
contract. The product frame is WissAI Platform: Classroom Studio, Research
Workbench, BCI Runtime Layer, and Device/IoT Command Interface.

The implementation lives in `frontend/` and uses the Next.js App Router,
TypeScript, a small FastAPI proxy route, and reusable product components for
layout, status, cards, metrics, pipeline views, charts, and replay inspection.

## UI Principles

- Premium, responsive, calm, and credible.
- Product-like interface, not a notebook or single demo page.
- Clear separation between Classroom Studio, Research Workbench, BCI Runtime
  Layer, and future Device/IoT Command Interface boundaries.
- Evidence-bounded language with visible limitations.
- No medical, clinical, assistive, emergency, live hardware, or production
  reliability claims.

## Implemented Information Architecture

- Home: platform overview, current modes, service status, and responsible scope.
- Classroom Studio: lessons, synthetic CSV lab, schema validation, leakage
  teaching, metrics, and windowing.
- Research Results: aggregate private summaries, grouped-CV explanations, model
  registry planning, and reproducibility notes.
- Replay Session: replay configuration, event table, confidence threshold,
  acceptance/rejection policy, and public-safe session summary.
- Governance: data privacy, model governance, security boundaries, no medical
  or live-hardware claims, and future Device/IoT command interface gates.
- API Docs: endpoint explorer, request examples, and response contracts.

## Component System

- Hero sections for product identity and current mode.
- Cards for service status, platform modes, and repeated lesson items.
- Status badges for Classroom Studio, private research planned, replay runtime,
  future live adapters, dry-run device interface, demo predictor, and no private
  artefacts.
- Metrics for row counts, window counts, accepted predictions, and confidence.
- Pipeline visualisation for CSV stream, buffer, features, predictor, threshold,
  and event log.
- Charts for threshold tradeoffs.
- Event tables with no raw EEG row display.

Implemented component directories:

- `src/components/layout`: sticky navigation and footer.
- `src/components/cards`: reusable surface cards.
- `src/components/metrics`: metric tiles.
- `src/components/pipeline`: replay pipeline map.
- `src/components/charts`: abstract runtime signal and threshold tradeoff chart.
- `src/components/status`: API status, teaching lessons, and replay workbench.

## API Integration

- `/health`, `/ready`, and `/api/v1/metadata` power frontend status panels.
- `/api/v1/replay` powers the Replay Session workbench using the public sample
  when no CSV text is provided.
- `/api/v1/teaching/lessons` powers Classroom Studio lesson cards.
- `/api/v1/validate-csv` and `/api/v1/window` are documented in API Docs and
  remain ready for later CSV validation UI.

The frontend browser calls same-origin `/health`, `/ready`, and `/api/v1/*`
routes. `next.config.mjs` rewrites those paths to the Next.js route
`src/app/api/backend/[...path]/route.ts`, which forwards requests to the
FastAPI service configured by server-only `WISSAI_API_BASE_URL` and
`WISSAI_PROXY_TOKEN`. This keeps the backend URL and proxy token out of browser
source.

## CI Validation

GitHub Actions validates the frontend as a separate Node.js 20 job. The required
gates are deterministic install with `npm ci`, `npm run lint`, `npm run
typecheck`, `npm run build`, `npm audit --audit-level=high`, and
`docker build -f frontend/Dockerfile -t wissai-frontend:ci frontend`.

The workflow does not deploy the frontend automatically. The FastAPI backend
remains the source of public-safe runtime data, and the Next.js frontend is now
packaged for Docker Compose, managed containers, and Kubernetes blueprints.

## Accessibility And Responsive Behaviour

- Keyboard-accessible controls and tables.
- Sufficient colour contrast for badges and charts.
- Responsive layouts for mobile, tablet, and desktop.
- Avoid text overlap and viewport-dependent font scaling.
- Provide clear loading, empty, success, and error states.

The current UI uses semantic headings, labelled controls, keyboard-accessible
buttons, mobile navigation, responsive grids, and horizontal overflow for wide
event tables.

## Future Authentication Boundary

Public classroom mode should remain anonymous and demo-only. Private research
mode should require authentication, authorisation, audit logging, approved model
registry access, and institutional deployment controls.

Future live BCI and Device/IoT views should require explicit safety boundaries,
accepted-command policy, dry-run defaults, manual override, and audit logging
before any real adapter is enabled.

## Deployment Packaging

The frontend deployment foundation includes:

- `frontend/Dockerfile`: Node 20 multi-stage standalone Next.js image.
- `frontend/.dockerignore`: excludes host dependencies, build output, local
  environment files, coverage, and caches.
- `docker-compose.yml`: `wissai-frontend` on port `3000`, wired to
  `wissai-api` with server-only `WISSAI_API_BASE_URL=http://wissai-api:8080`
  and the shared local/CI `WISSAI_PROXY_TOKEN`.
- `deploy/k8s/deployment-frontend.yaml` and `service-frontend.yaml`: frontend
  Kubernetes blueprint with probes, non-root settings, resource constraints,
  and in-cluster backend URL wiring.

No private data, model binaries, notebooks, or secrets are required by the
frontend package.
