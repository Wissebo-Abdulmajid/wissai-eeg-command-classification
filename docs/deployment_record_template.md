# WissAI Hosted Deployment Record

Do not add fake URLs. Fill this record only after a real hosted deployment has
completed and smoke validation has passed.

## Deployment Metadata

- Deployment date:
- Deployer/reviewer:
- Git commit:
- Branch:
- Target platform: Vercel + Hugging Face / Cloud Run / other:
- Cloud project/region if applicable:
- Artifact registry/repository if applicable:

## Services

- Backend service name:
- Backend URL:
- Frontend service name:
- Frontend URL:

## Image Tags

- Backend image:
- Frontend image:
- Image tag:

## Environment

- `APP_ENV`:
- `WISSAI_MODE`:
- `LOG_LEVEL`:
- `MAX_UPLOAD_ROWS`:
- `DEMO_MAX_WINDOWS`:
- Frontend server-only `WISSAI_API_BASE_URL`:
- `WISSAI_REQUIRE_PROXY_TOKEN`:
- `WISSAI_ENABLE_DOCS`:
- Proxy token configured on both services without recording its value:

## Smoke Test Results

Command:

```bash
python scripts/smoke_hosted_platform.py --backend-url "<backend-url>" --frontend-url "<frontend-url>"
```

Results:

- Backend `/health`:
- Backend `/ready`:
- Backend `/api/v1/metadata` direct without token:
- Frontend `/`:
- Frontend `/health`:
- Frontend `/api/v1/metadata`:
- Replay through frontend proxy:
- Raw EEG response check:

## Known Limitations

- Public deployment uses synthetic sample data and deterministic demo prediction only.
- No private EEG data or private model artefacts are deployed.
- No medical, clinical, assistive, emergency, live hardware, or production reliability claim.
- Operational monitoring, alerting, incident response, and SLOs are not yet established.

## Rollback

Rollback backend to the previous ready revision:

```bash
gcloud run services update-traffic <backend-service> --region <region> --project <project> --to-revisions <previous-backend-revision>=100
```

Rollback frontend to the previous ready revision:

```bash
gcloud run services update-traffic <frontend-service> --region <region> --project <project> --to-revisions <previous-frontend-revision>=100
```

## Reviewer Notes

-
