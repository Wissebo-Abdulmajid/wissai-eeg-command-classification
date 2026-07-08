# Data Governance

## Data Description

The public demo data lives under `Data/sample/`. `Data/sample/sample_eeg.csv` is synthetic and is
intended only to exercise CSV validation and windowing.

The local historical research folder `Data/` contains EEG-style CSV files. The observed required
columns are:

- `Timestamp`
- `TP9`
- `AF7`
- `AF8`
- `TP10`

The local historical dataset appears to include 10 command labels inferred from filenames:

- `call`
- `cancel`
- `go`
- `help`
- `left`
- `no`
- `right`
- `select`
- `stop`
- `yes`

The full `Data/*.csv` files should be treated as private/raw physiological research data unless a
stronger provenance, licence, and consent record is added.

## Data Sensitivity

EEG data may be sensitive biometric or physiological data depending on jurisdiction and context.
WissAI should handle it conservatively. Public demos should avoid exposing private participant data.

## Public Repository Policy

- Do not publish private participant data without clear consent and licensing.
- Prefer anonymised, synthetic, or minimal sample data for public demonstrations.
- Avoid committing raw sensitive data unless the consent basis and release scope are documented.
- Keep `Data/sample/` for synthetic or consent-cleared public samples.
- Remove `Data/*.csv` from future public commits unless release approval is confirmed.
- Do not commit local `.env` files, credentials, raw private staging data, or participant notes.

## Retention

Local research data should be retained only as long as needed for legitimate project work. Before a
public release, review whether all tracked CSV files are appropriate for publication. If release
approval is unknown, keep only synthetic or consent-cleared sample data in Git.

## Access Control

Local research data should be stored in access-restricted locations. Public deployments should not
provide browsing access to private data files, raw participant data, or local-only artefacts.

## Future Improvements

- Add a data dictionary.
- Add consent/provenance records where appropriate.
- Add anonymisation notes.
- Add dataset versioning.
- Add checksums for public sample datasets.
- Document exactly which data files are approved for public release.
