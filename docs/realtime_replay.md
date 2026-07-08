# Replay-Mode Runtime

WissAI includes a replay/simulation runtime scaffold under `src/wissai/realtime/`. This is an
engineering bridge for real-time BCI development, not live hardware support.

## Components

- `BaseEEGStream`: abstract interface for ordered EEG row streams.
- `CSVReplayEEGStream`: replays CSV rows in order, without sleeping by default.
- `EEGWindowBuffer`: collects incoming rows and emits fixed-size `40 x 4` windows using the
  expected channels `TP9`, `AF7`, `AF8`, and `TP10`.
- `BCIRuntime`: connects a stream, buffer, and optional inference callback, returning structured
  runtime events.

## Runtime Events

The runtime can emit:

- `window_ready`: a full EEG window is available.
- `prediction_ready`: an inference callback returned a prediction.
- `low_confidence`: callback confidence was below the configured threshold.
- `error`: a stream row failed validation.

## What This Is Not

This module does not connect to Muse, Bluetooth, LSL, serial devices, or any EEG amplifier. It does
not provide latency guarantees. Real hardware integration remains future work and should require
device-specific ingestion, connection recovery, timestamp handling, calibration, monitoring, and
clear safety boundaries.
