# WissAI Production Notes

## Current Scope

WissAI is being productionised as an EEG command-classification research prototype with an
offline inference demo. The selected near-term scope is:

- run inference over saved demo EEG windows;
- allow CSV upload with schema validation and fixed-size windowing;
- show saved evaluation metrics when local artefacts are available;
- document limitations honestly.

Real-time EEG acquisition is not currently implemented and must remain future work until the
repository contains live device streaming, session handling, online preprocessing, and latency-aware
inference code.

## Why the Real-Time Claim Was Removed

The original README claimed a real-time brain-to-text BCI system, but the evidenced Streamlit demo
loads saved artefacts and predicts over static NumPy arrays. The current README now positions the
project as an offline EEG command-classification demo. There is no current source evidence for
Muse/device connection, live stream ingestion, background buffering, or online inference.

## Current Model Limitation

The repository data contains 10 command labels:

- call
- cancel
- go
- help
- left
- no
- right
- select
- stop
- yes

The currently loaded application artefacts expose four labels only:

- go
- no
- stop
- yes

This mismatch is now visible in the app and documentation. A 10-command production claim requires a
reproducible training/evaluation pipeline and a documented 10-command model artefact.

## Batch 2 Changes

- Added `pyproject.toml` with controlled runtime and development dependency groups.
- Added reusable modules under `src/wissai/` for configuration, CSV validation, windowing,
  artefact loading, inference, and evaluation.
- Added a new app entrypoint at `app/streamlit_app.py`.
- Preserved the original `eegnet_app/app.py` as a legacy demo entrypoint.
- Added this production note and a tests roadmap.

## Completed Since Batch 2

- Added a pytest suite for schema validation, preprocessing, artefact discovery, inference, evaluation,
  and app import smoke checks.
- Added GitHub Actions CI with compile, ruff, format check, and pytest commands.
- Rewrote `README.md` with an honest offline scope and explicit limitations.
- Added model, data governance, methodology, deployment, artefact policy, architecture, and production
  readiness documentation.

## Remaining Before Strong Public Release

- Decide model artefact storage policy: Git LFS, external download, or tiny test artefact.
- Review consent/release status for tracked EEG CSV files and remove them from future public commits
  unless release approval is confirmed.
- Add a formal evaluation report after the training pipeline and split provenance are documented.
- Add deployment artefacts, screenshots, or hosted demo configuration if needed.
