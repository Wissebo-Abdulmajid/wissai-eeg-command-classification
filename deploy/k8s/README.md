# WissAI Kubernetes Blueprint

These manifests are professional deployment scaffolding for the FastAPI backend.
They are not required for the public classroom release, and they are not proof of
production reliability.

## Scope

- Namespace: `wissai`.
- Service: `wissai-api` on container port `8080`.
- Runtime mode: `public_classroom`.
- Health probes: `/health` for liveness and `/ready` for readiness.
- No Kubernetes `Secret` objects.
- No raw EEG, private data, or private model mounts.
- Non-root container settings are enabled where possible.

## Files

- `namespace.yaml`: dedicated namespace for the blueprint.
- `configmap.yaml`: non-secret public runtime settings.
- `deployment-api.yaml`: FastAPI backend deployment.
- `service-api.yaml`: internal ClusterIP service.
- `ingress-example.yaml`: provider-specific placeholder; replace host,
  annotations, TLS, and ingress class for a real cluster.
- `hpa-example.yaml`: optional autoscaling example; requires cluster metrics.

## Validation

Run the local validation script before changing these manifests:

```bash
python scripts/validate_k8s_manifests.py
```

The validator checks required files, namespace consistency, absence of secrets
and `hostPath` volumes, absence of private data/model paths, API probes, and
container port `8080`.

## Real Cluster Work Still Required

Before deploying to an actual cluster, an institution or platform owner should
define image registry policy, ingress/TLS configuration, authentication,
authorisation, rate limiting, audit logging, network policy, secrets management,
backups, monitoring, incident response, and data/model governance.
