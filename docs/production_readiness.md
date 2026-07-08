# Production Readiness Checklist

Status values: Complete, Partial, Missing, Not applicable.

| Area | Status | Evidence / Notes |
|---|---|---|
| Product scope | Complete | Offline CSV/sample inference plus evaluation dashboard is documented. |
| Real-time EEG streaming | Not applicable | Not implemented; documented as future work only. |
| Repository hygiene | Partial | `.gitignore` exists; notebooks/data artefact decisions still need review. |
| Reproducible setup | Partial | `pyproject.toml` exists; lockfile is not yet present. |
| Code structure | Complete | Core modules live under `src/wissai/`; Streamlit app is under `app/`. |
| Tests | Complete | Current pytest suite covers schema, preprocessing, inference, loaders, evaluation, and app import. |
| CI | Complete | GitHub Actions runs compile, ruff, format check, and tests. |
| Model governance | Partial | Model card/checksum manifest exist; recording-level baseline reporting has started; provenance and promotion criteria remain incomplete. |
| Data governance | Partial | Synthetic public sample exists; full raw EEG CSV release status still needs manual review. |
| Security/privacy | Partial | Secret/local artefact ignores exist; formal historical secret scan is not complete. |
| Deployment | Partial | Local deployment instructions exist; hosted deployment/Docker not configured. |
| Observability | Missing | No logging, metrics, alerts, or monitoring dashboards. |
| Documentation | Partial | README and governance docs exist; screenshots/demo media and final release notes remain pending. |
| Backups/DR | Missing | Not applicable to local demo yet, but no hosted recovery plan exists. |

## Remaining Blockers Before Strong Public Release

- Remove full raw `Data/*.csv` files from future public commits unless release approval is confirmed.
- Decide whether historical EEG CSVs require private storage, external hosting, or history cleanup.
- Provide hosted or intentionally committed model artefacts if public inference is expected.
- Expand aggregate evaluation reports with more recordings, recording-level or stricter grouping,
  macro F1, per-label error analysis, and independent holdout data before strong public claims.
- Add deployment artefacts such as Dockerfile or hosted demo configuration if needed.
- Review notebooks before committing modified notebook outputs.
- Optional: add screenshots or a short demo GIF after the app is run locally.
