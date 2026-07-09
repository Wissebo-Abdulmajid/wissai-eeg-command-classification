# Private 10-Command Reproducibility Note

## Scope

This is a public-safe aggregate reproducibility note for private 10-command EEG experiments. Raw
EEG recordings remain private. No private reports, private paths, private file names, notebooks,
model binaries, raw arrays, or registry artefacts are included.

This note is not a production, clinical, assistive, or real-time hardware claim.

## Why This Note Exists

A previous exploratory grouped-CV run reached macro F1 around `0.73`. A later self-contained,
replay-compatible private registry run reached macro F1 around `0.67`. The discrepancy was
investigated instead of ignored.

The earlier result remains useful exploratory evidence, but it is not the locked promoted private
baseline because the exact fold IDs, feature implementation/order, and model seed were not fully
preserved.

## Reconciliation Summary

The main cause is fold-assignment and model-seed sensitivity on a small private EEG dataset. The
dataset has only 50 recordings, five per command. With small EEG datasets, fold composition can
materially affect aggregate and per-label metrics, even when folds remain leakage-safe at the
recording level.

## Result Status

| Result | Macro F1 | Status |
|---|---:|---|
| Exploratory grouped-CV result | around `0.73` | Useful improvement evidence, but not promoted as the locked baseline. |
| Promoted replay-compatible registry baseline | around `0.67` | Current promoted private baseline with preserved replay-compatible metadata. |
| Controlled alternate leakage-safe folds | varied materially | Confirms sensitivity to fold assignment and model seed on the small dataset. |

Controlled private checks showed macro F1 moving across leakage-safe fold and seed choices. This
supports the interpretation that the higher exploratory result is possible, but not stable enough
to advertise as the main baseline.

## Promoted Baseline

The current promoted private replay-compatible baseline is:

- accuracy around `0.70`;
- macro F1 around `0.67`;
- weighted F1 around `0.67`;
- an ExtraTrees classical model;
- a replay-compatible private registry model with preserved metadata;
- private artefacts kept private.

The promoted status is based on reproducibility metadata: fixed random state, registry metadata,
feature specification, checksums, metrics, and private model-card notes.

## Interpretation

Grouped recording-level private baselines show useful 10-command EEG signal, with macro F1 varying
materially across fold and model-seed choices. The current self-contained replay-compatible private
registry model reaches macro F1 around `0.67`; an earlier exploratory run reached around `0.73` but
is not the locked promoted baseline.

The current model is suitable for private teaching and replay demonstration. It is not production
reliable, clinical-ready, assistive-ready, or evidence of live hardware readiness. The higher
exploratory result should not be advertised as the main baseline.

More data, locked fold assignments, and complete experiment tracking are needed before stronger
model promotion.

## Next Research Actions

- Lock fold assignments and preserve fold IDs with every promoted report.
- Save the full feature specification, including implementation and feature order.
- Save model seeds, random states, and model configuration.
- Run repeated recording-level cross-validation.
- Collect more recordings per command.
- Strengthen weak labels with targeted data collection and error analysis.
- Improve live-compatible preprocessing and verify training/replay/inference parity.
- Only then consider stronger model promotion.
