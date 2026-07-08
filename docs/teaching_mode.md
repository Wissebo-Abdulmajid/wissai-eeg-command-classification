# Teaching Mode

The Streamlit app includes a Teaching Mode tab for explaining the EEG analytics workflow using the
public synthetic sample.

Teaching Mode covers:

- required EEG CSV columns;
- schema validation;
- fixed-size `40 x 4` windowing;
- why the public sample is synthetic;
- why private/raw EEG is not shipped;
- what a full training pipeline requires;
- why overlapping windows need recording-level evaluation to avoid leakage;
- why macro F1 matters when some command labels are harder than others;
- the difference between offline inference, baseline training, replay-mode runtime, and real
  hardware streaming.
- how replay sessions use feature extraction, a predictor interface, confidence thresholding, and
  accepted/rejected events without requiring private artefacts.

The interactive section loads `Data/sample/sample_eeg.csv`, previews rows, validates the schema,
creates windows, counts them, and plots the four public-safe channel traces.

The Replay Session tab complements Teaching Mode by running the public synthetic CSV through the
runtime path. Dry-run mode emits window events only. Demo predictor mode emits deterministic
simulated predictions and clearly labels them as not trained EEG model outputs.

Teaching Mode is intended for brain analytics education and platform transparency. It does not
make medical, clinical, or assistive communication claims.

## Evaluation Lesson

Windowing turns one recording into many related samples. A random split at the window level can
place related windows from one recording in both train and test data. Recording-level
cross-validation is stronger because every window from a held-out recording stays in the held-out
fold.

For multi-class EEG tasks, macro F1 is often more informative than accuracy alone. It weights each
command equally, so weak labels remain visible even when the average result looks acceptable.
Small EEG datasets should be interpreted as early experimental evidence until more recordings and
independent validation are available.
