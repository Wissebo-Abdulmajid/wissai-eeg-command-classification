# WissAI Kubernetes Blueprint

These manifests are runtime-tested deployment scaffolding for the public FastAPI
backend and Next.js frontend. They are applied to a kind cluster in CI and
checked through port-forwarded HTTP smoke tests. They are not proof of
production reliability.

## Scope

- Namespace: `wissai`.
- API Service: `wissai-api` on service and container port `8080`.
- Frontend Service: `wissai-frontend` on service and container port `3000`.
- Runtime mode: `public_classroom`.
- API health probes: `/health` for liveness and `/ready` for readiness.
- Frontend health probes: `/` for liveness and readiness.
- Frontend-to-API URL:
  `http://wissai-api.wissai.svc.cluster.local:8080`.
- No Kubernetes `Secret` objects.
- No raw EEG, private data, or private model mounts.
- Ephemeral `/tmp` `emptyDir` mounts support read-only root filesystems without
  storing private data.
- Non-root container settings are enabled where possible.

## Files

- `namespace.yaml`: dedicated namespace for the blueprint.
- `configmap.yaml`: non-secret public runtime settings.
- `deployment-api.yaml`: FastAPI backend deployment.
- `service-api.yaml`: internal API ClusterIP service.
- `deployment-frontend.yaml`: Next.js frontend deployment.
- `service-frontend.yaml`: internal frontend ClusterIP service.
- `ingress-example.yaml`: provider-specific placeholder; replace host,
  annotations, TLS, and ingress class for a real cluster.
- `hpa-example.yaml`: optional autoscaling example; requires cluster metrics.

## Apply Order

The local kind smoke path builds and loads these local image names:

- `wissai-platform:latest`
- `wissai-frontend:latest`

For a real cluster, replace those image names with approved registry image
references, then update ingress settings before applying:

```bash
kubectl apply -f deploy/k8s/namespace.yaml
kubectl apply -f deploy/k8s/configmap.yaml
kubectl apply -f deploy/k8s/deployment-api.yaml
kubectl apply -f deploy/k8s/service-api.yaml
kubectl apply -f deploy/k8s/deployment-frontend.yaml
kubectl apply -f deploy/k8s/service-frontend.yaml
kubectl apply -f deploy/k8s/ingress-example.yaml
```

## Routing Strategy

The ingress example routes `/` to the Next.js frontend. Direct backend API
access is routed at `/api/v1`, with `/health` and `/ready` also routed to the
API service. The frontend's internal `/api/backend/*` proxy remains handled by
Next.js and forwards to `WISSAI_API_BASE_URL`.

## Validation

Run the local validation script before changing these manifests:

```bash
python scripts/validate_k8s_manifests.py
```

Run a real kind runtime smoke test when Docker, `kubectl`, and `kind` are
available:

```bash
python scripts/run_kind_smoke.py
```

The kind script creates or reuses `wissai-runtime-smoke`, builds and loads the
backend and frontend images, applies the manifests, waits for both deployments,
port-forwards `wissai-api` to `127.0.0.1:18080` and `wissai-frontend` to
`127.0.0.1:13000`, then runs:

```bash
python scripts/smoke_k8s_runtime.py
```

Cleanup:

```bash
kind delete cluster --name wissai-runtime-smoke
```

The validator checks required files, namespace consistency, absence of secrets
and `hostPath` volumes, absence of private data/model paths, API and frontend
services, probes, resource constraints, container ports, and frontend API
environment wiring.

## Real Cluster Work Still Required

Before deploying to an actual cluster, an institution or platform owner should
define image registry policy, ingress/TLS configuration, authentication,
authorisation, rate limiting, audit logging, network policy, secrets management,
backups, monitoring, incident response, and data/model governance.
