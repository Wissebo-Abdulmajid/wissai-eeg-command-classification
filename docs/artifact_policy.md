# Artefact Policy

## Source-Controlled Artefacts

Source code, tests, documentation, CI configuration, and small text manifests should be committed to
Git.

## Ignored Artefacts

The repository intentionally ignores:

- `.keras`, `.h5`, `.hdf5`, `.ckpt`, `.pt`, `.pth`, `.onnx`;
- `.npy`;
- full raw EEG CSV recordings under `Data/*.csv` unless release-approved;
- generated `Outputs/`;
- local virtual environments such as `wissai_env/` and `.venv/`;
- local secrets and `.env` files.

These artefacts are ignored because they are generated, large, environment-specific, private, or
require explicit provenance before public release.

Synthetic or consent-cleared public samples may be committed under `Data/sample/`.

## Local App Discovery

The app currently searches for local artefacts in:

- `eegnet_app/models/`;
- `models/`;
- `Models/`;
- repository root.

The legacy app location is preferred for compatibility, but duplicate/conflicting files produce
warnings in the productionised artefact loader.

## Checksums

Local checksum references are stored in [../Models/checksums.txt](../Models/checksums.txt). They do
not mean the binaries are tracked in Git.

## Public Release Options

Before deploying a public demo, choose one of:

1. Commit a tiny, consent-safe demo artefact if size and licensing are appropriate.
2. Host model artefacts externally and document download URLs plus SHA-256 checksums.
3. Provide a mock/demo mode for public environments without model binaries.

## Recommendation

For recruiter-facing release, use external artefact hosting or a small demo artefact with clear
model-card documentation. Do not add unreviewed research checkpoints or private data to Git.
