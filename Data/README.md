# Data

This directory contains public-safe sample data for the productionised WissAI demo.

## Public Sample

`sample/sample_eeg.csv` is synthetic data. It is not a real EEG recording and should not be used for
model training, evaluation, biometric analysis, or performance claims.

The file exists so a fresh clone can exercise CSV validation and windowing with the expected schema:

- `Timestamp`
- `TP9`
- `AF7`
- `AF8`
- `TP10`

## Raw Research Data

The top-level CSV files in this historical `Data/` directory contain EEG-style research recordings.
Those files should be treated as private/raw physiological data unless public release consent,
licence, and provenance are confirmed.

For a public repository, prefer one of:

- keep only synthetic or consent-cleared sample data in Git;
- keep full raw data private;
- host approved datasets externally with clear provenance and usage terms.
