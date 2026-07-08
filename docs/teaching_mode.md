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
- the difference between offline inference, baseline training, replay-mode runtime, and real
  hardware streaming.

The interactive section loads `Data/sample/sample_eeg.csv`, previews rows, validates the schema,
creates windows, counts them, and plots the four public-safe channel traces.

Teaching Mode is intended for brain analytics education and platform transparency. It does not
make medical, clinical, or assistive communication claims.
