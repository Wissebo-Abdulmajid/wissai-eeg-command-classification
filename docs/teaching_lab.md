# WissAI Teaching Lab

This lab uses the public synthetic file `Data/sample/sample_eeg.csv`. Do not use private EEG
recordings for this exercise.

## Setup

From the repository root, install the project dependencies if needed:

```bash
python -m pip install -e ".[dev]"
```

Open the dashboard:

```bash
python -m streamlit run app/streamlit_app.py
```

If model artefacts are not present, the dashboard should still support Teaching Mode, CSV
validation, windowing, feature extraction demonstrations, and replay simulation.

## Part 1: Inspect The Synthetic CSV

1. Open the `Teaching Mode` tab.
2. Select `Synthetic Lab`.
3. Find the first few rows of the sample CSV.
4. Record the required columns:

```text
Timestamp:
TP9:
AF7:
AF8:
TP10:
```

Question: what does one row represent in this simplified public workflow?

## Part 2: Validate The Schema

In the `Synthetic Lab`, inspect the validation result.

Answer:

- Did validation pass?
- What checks does validation perform?
- What does validation not prove about the signal?

## Part 3: Create Windows

The default public workflow uses 40-sample windows and a step size of 20.

Record:

```text
Rows:
Window size:
Step size:
Window tensor shape:
Window count:
```

Question: why does creating more overlapping windows not necessarily create more independent
training examples?

## Part 4: Inspect Features

Choose each available teaching feature set and record the feature matrix shape:

| Feature Set | Feature Matrix Shape |
|---|---|
| `channel_stats_28` | |
| `extended_stats` | |
| `flattened_window` | |

Question: why must training, replay, and inference use the same feature order?

## Part 5: Compare Split Strategies

Open `Leakage & Metrics`.

Answer:

- Why can a random window-level split be risky?
- What does a recording-level split prevent?
- Why does class-balanced recording-level CV need enough recordings per command?

## Part 6: Interpret Metrics

Read the metric cards and answer:

- What can accuracy hide?
- Why is macro F1 useful for multi-command EEG classification?
- How is weighted F1 different from macro F1?
- What is the difference between precision and recall?

## Part 7: Confidence Thresholds

Open `Confidence & Replay` and inspect the aggregate threshold table.

Choose one threshold:

```text
Chosen threshold:
Coverage:
Accepted accuracy:
Justification:
```

Question: why is rejection a risk-control tool rather than a guarantee?

## Part 8: Replay Session

Open the `Replay Session` dashboard tab.

1. Select `Demo predictor`.
2. Keep `channel_stats_28` unless instructed otherwise.
3. Choose a confidence threshold.
4. Run the replay session.
5. Inspect total windows, accepted predictions, rejected predictions, and the event log.

Answer:

- What are the main stages of replay-mode inference?
- Why is the demo predictor not evidence of real EEG model performance?
- What would a future hardware adapter need to add?

## Part 9: Reflection

Write short answers:

1. Why is raw EEG kept private in the public repository?
2. Why was the exploratory macro F1 around `0.73` not promoted as the main baseline?
3. What evidence would you require before trusting a stronger model claim?
4. Design one improvement to the data collection protocol for a 10-command EEG study.

## Submission Checklist

- Required columns identified.
- Validation result explained.
- Window count and feature matrix shape recorded.
- Leakage risk explained.
- Macro F1 justified.
- Confidence threshold tradeoff justified.
- Replay pipeline described.
- Privacy and reproducibility reflection completed.
