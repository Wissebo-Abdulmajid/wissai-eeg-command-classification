# Tests

Run the test suite from the repository root:

```powershell
python -m pytest -q
```

The current tests cover:

- EEG CSV schema validation;
- fixed-size EEG window creation;
- inference output structure and shape validation;
- model artefact discovery and label loading using temporary test files;
- evaluation helper output shape and label ordering;
- Streamlit app import smoke checks.

Most tests use deterministic pandas/NumPy fixtures and a lightweight dummy model. They do not require
local `.keras` files, `.npy` artefacts, `Models/`, `Outputs/`, or `wissai_env/`, so CI can run on a
fresh checkout.

Future integration tests should cover:

- loading a documented model artefact from an approved storage location;
- parity between training-time preprocessing and CSV upload inference preprocessing;
- end-to-end Streamlit smoke testing in a browser-like environment;
- regression checks for documented model metrics.
