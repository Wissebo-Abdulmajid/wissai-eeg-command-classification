# Release Checklist

Use this checklist before publishing a classroom deployment URL, GitHub release, or version tag.

## Pre-Release Checks

- Confirm `git status --short` contains only intentional release changes.
- Run `python -m compileall src app tests scripts`.
- Run `python -m ruff check src app tests scripts`.
- Run `python -m ruff format --check src app tests scripts`.
- Run `python -m pytest -q`.
- Run `python scripts/smoke_deployment.py`.
- Run `git diff --check`.

## CI Status

- Confirm GitHub Actions passes on `main` or the release branch.
- Confirm CI includes the deployment smoke check.
- Confirm CI does not require private data, model binaries, notebooks, or TensorFlow.

## Data And Privacy Check

- Confirm the only public CSV under `Data/` is `Data/sample/sample_eeg.csv`.
- Confirm raw EEG recordings are not tracked.
- Confirm documentation does not expose participant details, private paths, or sensitive metadata.
- Confirm screenshots, if added, show only synthetic data or reviewed public-safe outputs.

## Artefact Scan

- Confirm no `.keras`, `.npy`, `.joblib`, `.pkl`, `.h5`, or `.onnx` files are tracked.
- Confirm no `private_models/` directory is tracked.
- Confirm no `.streamlit/secrets.toml`, `.env`, keys, tokens, or credentials are tracked.
- Confirm generated reports and runtime logs remain ignored.

## README Claim Check

- Confirm README language stays educational and evidence-bounded.
- Confirm the project does not claim medical, clinical, assistive, emergency, live hardware, or
  production reliability readiness.
- Confirm demo predictor language is clearly labelled as simulation only.
- Confirm hosted URL is not invented before Streamlit Cloud verification.

## Streamlit Deployment Smoke Check

- Confirm `requirements.txt` excludes TensorFlow for the public classroom demo.
- Confirm `.streamlit/config.toml` contains no secrets.
- Confirm `python scripts/smoke_deployment.py` passes.
- Confirm app startup succeeds without model artefacts.
- Confirm Teaching Mode and Replay Session work with the synthetic sample.

## Post-Deployment Classroom Checklist

- Open the hosted dashboard URL.
- Verify Overview, Teaching Mode, and Replay Session tabs render.
- Run replay mode with `DemoPredictor`.
- Confirm the app shows public synthetic sample data only.
- Confirm no private artefact error blocks the app.
- Confirm no local filesystem paths or secrets are visible.
- Add screenshots only after this verification, and only if they remain public-safe.

## GitHub Release Checklist

- Summarise classroom deployment scope.
- Note that the release uses synthetic sample data and demo predictor only.
- Link `docs/deployment.md` and `docs/release_checklist.md`.
- Include the verified hosted URL only after Streamlit Cloud verification.
- Do not attach private model binaries, raw EEG data, notebooks, or generated private reports.

## Version Tag Checklist

- Confirm the version number or tag name matches the intended release.
- Confirm CI passes for the tagged commit.
- Confirm the deployment smoke check passes on the tagged commit.
- Confirm the artefact/privacy scan has been repeated immediately before tagging.
