# M11B Frontend Blueprint

M11B should build a polished Next.js/React frontend on top of the FastAPI
contract. This batch intentionally does not create a rushed frontend scaffold.

## UI Principles

- Premium, responsive, calm, and credible.
- Product-like interface, not a notebook or single demo page.
- Clear separation between public classroom mode, private research mode, and
  future live BCI mode.
- Evidence-bounded language with visible limitations.
- No medical, clinical, assistive, emergency, live hardware, or production
  reliability claims.

## Information Architecture

- Home: platform overview, current modes, service status, and responsible scope.
- Teaching Lab: lessons, synthetic CSV lab, schema validation, and windowing.
- Replay Session: replay configuration, event table, confidence threshold, and
  public-safe session summary.
- Research Results: aggregate private summaries and reproducibility notes.
- API/Docs: endpoint explorer, request examples, and response contracts.
- Governance: data boundary, artefact policy, release checklist, and security
  posture.

## Component System

- Hero sections for product identity and current mode.
- Cards for service status, platform modes, and repeated lesson items.
- Status badges for public classroom, private planned, future live, demo
  predictor, and no private artefacts.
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

## M11B Milestone

M11B should deliver the Next.js app shell, design system, API client, core pages,
responsive QA, and deployment wiring without adding private data or model
artefacts.

