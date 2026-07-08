# Replay-Mode Runtime

WissAI includes a replay/simulation runtime under `src/wissai/realtime/`. This is an engineering
bridge for real-time BCI development, not live hardware support.

## Components

- `BaseEEGStream`: abstract interface for ordered EEG row streams.
- `CSVReplayEEGStream`: replays CSV rows in order, without sleeping by default.
- `EEGWindowBuffer`: collects incoming rows and emits fixed-size `40 x 4` windows using the
  expected channels `TP9`, `AF7`, `AF8`, and `TP10`.
- `BCIRuntime`: connects a stream, buffer, and optional inference callback, returning structured
  runtime events.
- `run_replay_session`: validates a CSV, replays rows through the buffer, extracts features, runs a
  predictor or dry-run mode, applies confidence thresholding, and returns typed session output.
- `ReplaySessionConfig`, `ReplaySessionEvent`, and `ReplaySessionSummary`: public-safe session
  objects for dashboards and JSON logs.

## Runtime Events

The low-level callback runtime can emit:

- `window_ready`: a full EEG window is available.
- `prediction_ready`: an inference callback returned a prediction.
- `low_confidence`: callback confidence was below the configured threshold.
- `error`: a stream row failed validation.

The session runner emits:

- `window_ready`: a full EEG window is available in dry-run mode.
- `prediction`: a predictor returned a command label and probabilities; confidence policy marks it
  accepted or rejected.

Session JSON omits raw EEG rows.

## Replay Inference

The M5 replay inference pipeline adds deterministic feature extraction, predictor interfaces, a
public-safe demo predictor, confidence thresholding, JSON session logs, a CLI, and a Streamlit
Replay Session tab. See [replay_inference.md](replay_inference.md).

## What This Is Not

This module does not connect to Muse, Bluetooth, LSL, serial devices, or any EEG amplifier. It does
not provide latency guarantees. Real hardware integration remains future work and should require
device-specific ingestion, connection recovery, timestamp handling, calibration, monitoring, and
clear safety boundaries.

`DemoPredictor` is not a trained EEG model. It exists only so the public repository can exercise the
runtime path without private artefacts.
