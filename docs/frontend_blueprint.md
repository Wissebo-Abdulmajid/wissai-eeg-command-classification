# M11B Frontend Blueprint

M11B adds a polished Next.js/React frontend on top of the FastAPI contract. The
product frame is WissAI Platform: Classroom Studio, Research Workbench, BCI
Runtime Layer, and Device/IoT Command Interface.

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

The frontend browser calls `/api/backend/...`. The Next.js route
`src/app/api/backend/[...path]/route.ts` forwards requests to the FastAPI
service configured by `WISSAI_API_BASE_URL`, defaulting to
`http://localhost:8080`. This avoids requiring browser CORS changes in the
FastAPI backend.

## CI Validation

GitHub Actions validates the frontend as a separate Node.js 20 job. The required
gates are deterministic install with `npm ci`, `npm run lint`, `npm run
typecheck`, `npm run build`, and `npm audit --audit-level=high`.

The workflow does not deploy the frontend. The FastAPI backend remains the
source of public-safe runtime data, and the Next.js frontend remains an M11B
foundation until M11C deployment packaging is added.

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

## M11B Milestone

M11B delivers the Next.js app shell, design system, API client, core pages, and
responsive UI foundation without adding private data or model artefacts.

Docker and Kubernetes wiring remains an M11C deployment task so the Node build,
runtime image, environment variables, and ingress/service boundaries can be
reviewed as a deployment change rather than hidden inside the UI milestone.
