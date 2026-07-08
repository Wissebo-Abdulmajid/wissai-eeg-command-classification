# Models

This existing `Models/` directory contains model documentation for WissAI alongside local research
artefacts. Large model binaries and generated NumPy arrays are ignored by default in `.gitignore`.

The current local app can discover artefacts from locations such as:

- `eegnet_app/models/`
- `Models/`
- `models/`
- repository root

Do not add model binaries to Git unless they are intentionally approved for public release and
documented with provenance, expected labels, evaluation context, and checksums.

See:

- [model_card.md](model_card.md)
- [checksums.txt](checksums.txt)
- [../docs/artifact_policy.md](../docs/artifact_policy.md)
