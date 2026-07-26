# Platform Security Boundaries

This document defines the current and future platform boundaries for WissAI. It
is a design boundary, not a claim that every future control is implemented.

## Public Classroom Mode

Public classroom mode is the current public-safe release boundary.

- Uses synthetic sample data and user-provided CSV text for classroom exercises.
- Does not include raw private EEG recordings.
- Does not include private model binaries or generated array artefacts.
- Does not require secrets for the public demo path.
- Runs replay-mode simulation and demo prediction only.
- Must not claim medical, clinical, assistive, emergency, live hardware, or
  production reliability use.
- Should reject or limit inputs that exceed public row and schema constraints.
- Should return summaries and events without exposing raw EEG rows in replay
  responses.
- Uses Vercel as the public frontend gateway for the zero-budget review path.
- Keeps browser calls same-origin through `/health`, `/ready`, and `/api/v1/*`.
- Uses the Next.js server proxy to call the Hugging Face backend with
  `X-WissAI-Proxy-Token`.
- Rejects direct protected Hugging Face `/api/v1/*` calls when the proxy token
  is missing or wrong.

## Private Research Mode

Private research mode is a later, controlled deployment boundary.

- Requires separate institutional approval before private EEG data or model
  artefacts are used.
- Requires authentication and authorisation before private endpoints or artefact
  access are exposed.
- Requires provenance, checksums, retention rules, access logging, and a private
  deployment runbook.
- Requires secrets management outside the repository.
- Requires Supabase service-role keys, OpenAI keys, and database URLs to remain
  backend-only unless a future reviewed server-side route deliberately uses
  them.
- Allows Supabase anon/publishable keys in browser code only after Row Level
  Security is designed, enabled, and reviewed.
- Should separate public classroom resources from private datasets, model
  registries, and experiment outputs.

## Future Live BCI Mode

Future live BCI mode is not implemented in the public release.

- Requires explicit hardware adapter design and review.
- Requires live-stream input validation, buffering limits, disconnect handling,
  and degraded-state behaviour.
- Requires command confidence thresholds and rejection policy before any action
  can be treated as accepted.
- Requires observability, audit logging, and operational runbooks before broader
  use.
- Must avoid reliability claims until validated evidence supports them.

## IoT And Device-Control Boundary

Device-control work must remain behind an explicit safety layer.

- No command should trigger device actuation unless it has passed acceptance
  checks and an adapter-specific safety policy.
- Device adapters should default to dry-run or simulation mode.
- Commands must be allowlisted, bounded, logged, and reversible where possible.
- Manual override and stop controls are required before real device control.
- Emergency, medical, assistive, or safety-critical device control is out of
  scope for the public release.

## Command Acceptance And Rejection

WissAI command handling should distinguish prediction from acceptance.

- A model prediction is not automatically an accepted command.
- Acceptance requires an allowed command label, confidence threshold, runtime
  policy checks, and current mode approval.
- Low-confidence, unknown, disallowed, or unsafe commands should be rejected.
- Rejections should be explicit events, not silent failures.

## Future Platform Controls

The following controls are required before private or multi-user deployment:

- Authentication for users, service accounts, and future device adapters.
- Authorisation for private datasets, model artefacts, command actions, and admin
  functions.
- Audit logging for private artefact access and accepted/rejected command events.
- Rate limiting and request-size limits at the platform edge.
- Secrets management through the deployment platform, never through tracked
  files.
- Network policy and least-privilege runtime identities.
- Monitoring, alerting, incident response, and release rollback procedures.
