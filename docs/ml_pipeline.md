# ML Pipeline Foundation

WissAI now includes a reproducible baseline pipeline scaffold for EEG-style CSV data. The public
configuration uses only synthetic/sample data and is designed to fail gracefully when the sample is
not sufficient for supervised learning.

## Configuration

Pipeline configuration lives under `configs/`:

- `configs/default.yaml`: shared EEG schema, windowing defaults, output paths, random seed, and
  model registry path.
- `configs/experiments/baseline_synthetic.yaml`: public-safe baseline experiment pointed at
  `Data/sample`.
- `configs/experiments/full_10_command_private_template.yaml`: local/institutional template for
  user-supplied private EEG data.

The private template is not a data release mechanism. Do not commit private EEG recordings,
derived raw arrays, notebooks with outputs, or trained model binaries to the public repository.

## Inventory

Use the inventory script to inspect CSV folders:

```bash
python scripts/inventory_data.py --data Data/sample --out reports/inventory_public.json
```

The generated JSON reports file paths, row counts, columns, validation status, inferred labels,
total files, total rows, and detected labels. The `reports/` directory is ignored because these
outputs are generated.

## Baseline Training

Use the baseline script:

```bash
python scripts/train_baseline.py --config configs/experiments/baseline_synthetic.yaml
```

The baseline pipeline validates CSVs, creates fixed-size windows, extracts labels, performs a
train/test split, fits a lightweight scikit-learn classifier, and writes a metrics JSON report when
there is enough labelled data.

The bundled public sample has no real class label and is not a training dataset. In that case the
script writes a skipped report explaining what is missing instead of inventing results.

## Current Boundaries

- No raw/private EEG data is shipped.
- No `.keras`, `.npy`, or model binary is saved by default.
- Public results should not be treated as real EEG performance evidence.
- Full research use still requires approved data, documented splits, preprocessing parity, model
  provenance, and review before artefact release.
