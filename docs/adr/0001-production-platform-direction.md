# ADR 0001: Production Platform Direction

## Status

Accepted

## Context

The public WissAI repository contains a Streamlit classroom dashboard and a
reusable `src/wissai` ML package. Streamlit is effective for teaching and
research inspection, but a serious deployable platform needs a stable API,
container runtime, frontend/backend separation, and explicit public/private data
boundaries.

## Decision

- Streamlit remains the teaching and research interface.
- FastAPI is introduced as the production API foundation.
- The future premium frontend will be built with Next.js/React.
- Docker containers are the preferred deployment unit for Cloud Run or
  institutional container hosting.
- Private EEG data and private model artefacts stay out of the public
  deployment.

## Consequences

The repository now supports an API-first deployment path without deleting the
classroom dashboard. The public API remains synthetic/demo-only until private
artefact governance, authentication, observability, and deployment controls are
implemented.

