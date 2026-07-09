# Replay-Mode Inference Session Pipeline

WissAI now includes a replay-mode inference session pipeline. It simulates the architecture of a
future live BCI loop without requiring EEG hardware, private raw EEG recordings, or private model
artefacts.

## Architecture

```text
CSV replay stream
  -> EEG window buffer
  -> feature extraction
  -> predictor interface
  -> confidence thresholding
  -> accepted/rejected command events
  -> session summary and JSON log
  -> Streamlit replay visualisation
```

The implementation lives in:

- `src/wissai/features.py`
- `src/wissai/predictors.py`
- `src/wissai/realtime/session.py`
- `src/wissai/realtime/runtime.py`
- `scripts/run_replay_session.py`
- `app/streamlit_app.py`

## Modes

Dry-run mode replays CSV rows, builds EEG windows, and emits `window_ready` events. It is useful for
checking stream and buffer behaviour without predictions.

Demo predictor mode uses `DemoPredictor`, a deterministic public-safe predictor. It produces stable
pseudo-probabilities from extracted feature vectors so the session pipeline can be exercised without
private model binaries. It is not a trained EEG model and must not be reported as model performance.

Future private or approved models can be connected through the predictor interface, provided the
model feature expectations match the selected feature extractor.

Promoting a private replay-compatible model requires feature/preprocessing parity with training,
locked fold assignments for evaluation, saved model seeds/configuration, and registry metadata. A
higher exploratory metric without those details should remain research evidence rather than the
main promoted baseline.

## Feature Sets

Supported replay feature sets:

- `channel_stats_28`: mean, standard deviation, min, max, median, q25, and q75 for each of the four
  EEG channels.
- `extended_stats`: the basic channel statistics plus range and absolute mean.
- `flattened_window`: the raw window flattened into a 2D model input matrix.

Feature extraction is deterministic. A trained model must use the same feature set and ordering that
was used during training.

## Confidence Thresholding

Each prediction has a predicted label, confidence, and label-probability map. The confidence policy
marks a prediction accepted only when:

```text
confidence >= confidence_threshold
```

Rejected predictions keep the predicted label for analysis but include `accepted=false` and
`reason="below_threshold"`.

## Session Logs

Replay sessions return a `ReplaySessionSummary` and a list of `ReplaySessionEvent` objects. JSON
logs include window indexes, timestamps when present, prediction metadata, acceptance status, and
aggregate counts.

Session logs do not include raw EEG rows.

CLI example:

```bash
python scripts/run_replay_session.py --csv Data/sample/sample_eeg.csv --demo-predictor --out reports/replay_sample_session.json
```

## What This Proves

- CSV replay can feed the runtime in stream order.
- The window buffer can emit fixed-size EEG windows.
- Feature extraction and predictor interfaces are connected.
- Confidence thresholding produces accepted/rejected events.
- Public-safe JSON session logs and dashboard visualisation work without private artefacts.

## What This Does Not Prove

- It does not implement live EEG hardware streaming.
- It does not validate latency, device recovery, clock synchronisation, calibration, or signal
  quality monitoring.
- It does not prove medical, clinical, assistive communication, or production reliability.
- The demo predictor is not trained on private EEG data.

## Future Hardware Adapter Path

The replay pipeline is an engineering bridge. A future hardware adapter should implement a stream
interface that yields validated EEG rows in the same shape as `CSVReplayEEGStream`, then add device
connection handling, timestamps, buffering policy, quality checks, monitoring, calibration, and
clear user-facing safety boundaries before any live BCI claim is made.
