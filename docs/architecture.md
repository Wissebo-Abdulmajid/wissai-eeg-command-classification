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
- `src/wissai/data_schema.py`: user-facing EEG dataframe validation.
- `src/wissai/preprocessing.py`: minimal inference-time windowing.
- `src/wissai/model_loader.py`: local model/label/test-array discovery and loading.
- `src/wissai/inference.py`: prediction wrapper returning structured output.
- `src/wissai/evaluation.py`: confusion matrix and classification-report helpers.

## Future Layer Not Implemented

```text
Live EEG device stream
  -> stream buffer
  -> online preprocessing
  -> latency-aware inference
  -> calibrated command output
```

This live streaming layer is future work and should not be claimed as implemented until code,
tests, device documentation, and latency/error-handling evidence exist.

