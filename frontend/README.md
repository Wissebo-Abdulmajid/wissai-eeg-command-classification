# WissAI Frontend

Premium Next.js foundation for the public WissAI Platform interface.

## Run Locally

Start the FastAPI backend from the repository root:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8080
```

Install and run the frontend:

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:3000`.

## Configuration

The browser UI calls same-origin `/health`, `/ready`, and `/api/v1/*` routes. Next.js rewrites
those requests to its server-side proxy at `/api/backend/...`. The proxy forwards to the FastAPI
service configured by server-only environment variables:

```bash
WISSAI_API_BASE_URL=http://localhost:8080
WISSAI_PROXY_TOKEN=optional-for-local-required-in-production
WISSAI_PROXY_MAX_BODY_BYTES=1000000
```

Do not use `NEXT_PUBLIC_` for the backend URL or proxy token. Vercel should set
`WISSAI_API_BASE_URL` to the Hugging Face backend URL and set the same `WISSAI_PROXY_TOKEN` as the
backend.

The frontend does not load private EEG data or model artefacts. Replay mode uses the public API
sample when no CSV text is supplied.

## CI Gates

GitHub Actions validates the frontend with Node.js 20:

```bash
npm ci
npm run lint
npm run typecheck
npm run build
npm audit --audit-level=high
```

The frontend is a CI-validated foundation and is not yet deployed by the workflow. Runtime data
continues to come from the public-safe FastAPI backend.
