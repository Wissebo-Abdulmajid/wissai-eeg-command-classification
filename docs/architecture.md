# Architecture

## Current Implemented Flow

```text
User browser
  -> Streamlit app (app/streamlit_app.py)
  -> CSV validator or saved demo sample loader
  -> fixed-size EEG window preprocessing
  -> model artefact loader
  -> inference helper
  -> evaluation/reporting helpers
  -> dashboard output
```

## Core Modules

- `src/wissai/config.py`: central paths, expected EEG columns, labels, and window defaults.
- `src/wissai/config_loader.py`: YAML config loading and validation for reproducible pipelines.
- `src/wissai/data_inventory.py`: CSV inventory and public-safe dataset reporting.
- `src/wissai/data_schema.py`: user-facing EEG dataframe validation.
- `src/wissai/preprocessing.py`: minimal inference-time windowing.
- `src/wissai/training.py`: lightweight sklearn baseline pipeline for labelled CSV windows.
- `src/wissai/reporting.py`: JSON metrics, class distribution, and confusion matrix reports.
- `src/wissai/model_loader.py`: local model/label/test-array discovery and loading.
- `src/wissai/inference.py`: prediction wrapper returning structured output.
- `src/wissai/evaluation.py`: confusion matrix and classification-report helpers.
- `src/wissai/realtime/`: replay/simulation stream, buffer, and runtime scaffolding.

## Replay Runtime Implemented As Simulation

```text
CSV replay stream
  -> EEG window buffer
  -> optional inference callback
  -> structured runtime events
```

This layer is replay/simulation only. Live hardware streaming remains future work and should not be
claimed as implemented until device ingestion, latency handling, connection recovery, tests, and
operational documentation exist.
