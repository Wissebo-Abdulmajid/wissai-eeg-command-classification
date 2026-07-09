# Production Readiness Checklist

Status values: Complete, Partial, Partial/Improving, Partial, promising, Missing, Missing/Not yet,
Insufficient, Deferred, Not applicable.

| Area | Status | Evidence / Notes |
|---|---|---|
| Product scope | Complete | Offline CSV/sample inference plus evaluation dashboard is documented. |
| Real-time EEG streaming | Not applicable | Live hardware streaming is not implemented; documented as future work only. |
| Repository hygiene | Partial | `.gitignore` exists; notebooks/data artefact decisions still need review. |
| Reproducible setup | Partial | `pyproject.toml` exists; lockfile is not yet present. |
| Code structure | Complete | Core modules live under `src/wissai/`; Streamlit app is under `app/`. |
| Tests | Complete | Current pytest suite covers schema, preprocessing, inference, replay sessions, predictors, loaders, evaluation, and app import. |
| CI | Complete | GitHub Actions runs compile, ruff, format check, and tests. |
| Model governance | Partial | Model card/checksum manifest exist; recording-level baseline reporting has started; provenance and promotion criteria remain incomplete. |
| Research evaluation | Partial/Improving | Private aggregate 10-command grouped-CV reporting exists. The current promoted replay-compatible private registry baseline is around `0.67` macro F1; an earlier exploratory run reached around `0.73`. No raw EEG is public. |
| 10-command signal evidence | Partial, promising | Classical grouped-CV results show useful signal, but the dataset is still small and weak labels remain. |
| Production model reliability | Missing/Not yet | No production-grade reliability, calibration, independent holdout, monitoring, or governed artefact promotion has been established. |
| Data scale | Insufficient | Current private aggregate result uses 50 recordings, which is not enough for strong production claims. |
| Deep learning | Deferred | Deep learning is not the main claim until there are more recordings, multiple sessions, and stronger preprocessing parity. |
| Data governance | Partial | Synthetic public sample exists; full raw EEG CSV release status still needs manual review. |
| Security/privacy | Partial | Secret/local artefact ignores exist; formal historical secret scan is not complete. |
| Deployment | Partial | Local deployment instructions exist; hosted deployment/Docker not configured. |
| Observability | Missing | No logging, metrics, alerts, or monitoring dashboards. |
| Documentation | Partial | README and governance docs exist; screenshots/demo media and final release notes remain pending. |
| Backups/DR | Missing | Not applicable to local demo yet, but no hosted recovery plan exists. |

## Replay Inference Status

Replay-mode inference is implemented for public-safe simulation:

- CSV replay stream to EEG window buffer;
- deterministic feature extraction;
- predictor interface with `DemoPredictor` and `SklearnPredictor`;
- confidence thresholding with accepted/rejected events;
- JSON session summaries under ignored report paths;
- Streamlit Replay Session visualisation.

This is not live EEG hardware support. The demo predictor is not a trained private EEG model and is
not evidence of production, medical, clinical, or assistive communication reliability.

## Remaining Blockers Before Strong Public Release

- Remove full raw `Data/*.csv` files from future public commits unless release approval is confirmed.
- Decide whether historical EEG CSVs require private storage, external hosting, or history cleanup.
- Provide hosted or intentionally committed model artefacts if public inference is expected.
- Expand aggregate evaluation reports with more recordings, recording-level or stricter grouping,
  macro F1, per-label error analysis, and independent holdout data before strong public claims.
- Treat the higher 10-command exploratory result as non-promoted until data scale, locked fold
  assignments, saved seeds/configuration, preprocessing/feature parity, confidence/rejection
  policy, and model registry promotion criteria are stronger.
- Add deployment artefacts such as Dockerfile or hosted demo configuration if needed.
- Review notebooks before committing modified notebook outputs.
- Optional: add screenshots or a short demo GIF after the app is run locally.
