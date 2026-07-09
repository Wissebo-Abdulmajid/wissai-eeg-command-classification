# WissAI Public API

The WissAI API is the public classroom backend for CSV validation, windowing,
replay simulation, and teaching metadata. It does not load private EEG
recordings, private model files, TensorFlow artefacts, or local Windows paths.

Base service command:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8080
```

## Public Data Boundary

- `Data/sample/sample_eeg.csv` is the only bundled CSV sample.
- API responses return validation results, counts, summaries, and event metadata.
- Raw EEG rows are not returned by replay or windowing endpoints.
- `DemoPredictor` is deterministic simulation only. It is not a trained EEG model.
- The API makes no medical, clinical, assistive, emergency, live hardware, or
  production reliability claim.

## Endpoints

### `GET /health`

Returns lightweight service status.

```json
{
  "status": "ok",
  "service": "wissai-api",
  "version": "0.1.0",
  "mode": "public_classroom"
}
```

### `GET /ready`

Checks the public sample CSV, core package import, and demo predictor
initialisation.

### `GET /api/v1/metadata`

Returns supported EEG columns, feature sets, public labels, available modes, and
limitations.

### `POST /api/v1/validate-csv`

Request:

```json
{
  "csv_text": "Timestamp,TP9,AF7,AF8,TP10\n0,1,2,3,4\n"
}
```

Response:

```json
{
  "valid": true,
  "errors": [],
  "row_count": 1,
  "columns": ["Timestamp", "TP9", "AF7", "AF8", "TP10"]
}
```

### `POST /api/v1/window`

Returns validation status and window count only.

```json
{
  "csv_text": "...",
  "window_size": 40,
  "step_size": 20
}
```

### `POST /api/v1/replay`

Runs public-safe replay from CSV text or the bundled synthetic sample when
`csv_text` is omitted.

```json
{
  "confidence_threshold": 0.5,
  "window_size": 40,
  "step_size": 20,
  "max_windows": 5,
  "dry_run": false
}
```

Response contains session summary, event summaries, `is_demo_predictor`, and
warnings. Probabilities and raw EEG rows are intentionally omitted.

### `GET /api/v1/teaching/lessons`

Returns structured lesson metadata from `src/wissai/teaching.py`.

## Environment Variables

- `APP_ENV`: deployment environment label, default `local`.
- `LOG_LEVEL`: logging level label, default `INFO`.
- `WISSAI_MODE`: mode label, default `public_classroom`.
- `MAX_UPLOAD_ROWS`: maximum CSV rows accepted from request text, default `5000`.
- `DEMO_MAX_WINDOWS`: maximum replay windows for public API sessions, default `25`.

No secrets are required for public classroom mode.

## Future Modes

Private research mode may later add authenticated model registry access,
approved artefact loading, and institutional data controls. Future live BCI mode
requires a device adapter, signal quality monitoring, latency checks, audit
logging, and explicit safety boundaries before any public claim.

