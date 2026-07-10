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

The browser UI calls the Next.js proxy at `/api/backend/...`. The proxy forwards to the FastAPI
service configured by:

```bash
WISSAI_API_BASE_URL=http://localhost:8080
```

If unset, the proxy defaults to `http://localhost:8080`.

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
