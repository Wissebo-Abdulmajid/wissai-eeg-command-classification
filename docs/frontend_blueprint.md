# M11B Frontend Blueprint

M11B should build a polished Next.js/React frontend on top of the FastAPI
contract. This batch intentionally does not create a rushed frontend scaffold.
The product frame is WissAI Platform: Classroom Studio, Research Workbench, BCI
Runtime Layer, and Device/IoT Command Interface.

## UI Principles

- Premium, responsive, calm, and credible.
- Product-like interface, not a notebook or single demo page.
- Clear separation between Classroom Studio, Research Workbench, BCI Runtime
  Layer, and future Device/IoT Command Interface boundaries.
- Evidence-bounded language with visible limitations.
- No medical, clinical, assistive, emergency, live hardware, or production
  reliability claims.

## Information Architecture

- Home: platform overview, current modes, service status, and responsible scope.
- Classroom Studio: lessons, synthetic CSV lab, schema validation, leakage
  teaching, metrics, and windowing.
- Research Workbench: aggregate private summaries, grouped-CV explanations,
  model registry planning, and reproducibility notes.
- BCI Runtime Layer: replay configuration, event table, confidence threshold,
  acceptance/rejection policy, and public-safe session summary.
- Device/IoT Command Interface: future dry-run plugin view for accepted command
  events, allowlists, adapter status, and safety controls.
- API/Docs: endpoint explorer, request examples, and response contracts.
- Governance: data boundary, artefact policy, security boundaries, release
  checklist, and deployment posture.

## Component System

- Hero sections for product identity and current mode.
- Cards for service status, platform modes, and repeated lesson items.
- Status badges for Classroom Studio, private research planned, replay runtime,
  future live adapters, dry-run device interface, demo predictor, and no private
  artefacts.
- Metrics for row counts, window counts, accepted predictions, and confidence.
- Pipeline visualisation for CSV stream, buffer, features, predictor, threshold,
  and event log.
- Charts for label distribution and threshold tradeoffs.
- Event tables with no raw EEG row display.

## API Integration Plan

- Use `/health` and `/ready` for status.
- Use `/api/v1/metadata` to populate supported columns, labels, and limitations.
- Use `/api/v1/validate-csv` for pasted/uploaded CSV text validation.
- Use `/api/v1/window` for window-count previews.
- Use `/api/v1/replay` for demo replay sessions.
- Use `/api/v1/teaching/lessons` for teaching content.

## Accessibility And Responsive Behaviour

- Keyboard-accessible controls and tables.
- Sufficient colour contrast for badges and charts.
- Responsive layouts for mobile, tablet, and desktop.
- Avoid text overlap and viewport-dependent font scaling.
- Provide clear loading, empty, success, and error states.

## Future Authentication Boundary

Public classroom mode should remain anonymous and demo-only. Private research
mode should require authentication, authorisation, audit logging, approved model
registry access, and institutional deployment controls.

Future live BCI and Device/IoT views should require explicit safety boundaries,
accepted-command policy, dry-run defaults, manual override, and audit logging
before any real adapter is enabled.

## M11B Milestone

M11B should deliver the Next.js app shell, design system, API client, core pages,
responsive QA, and deployment wiring without adding private data or model
artefacts.
