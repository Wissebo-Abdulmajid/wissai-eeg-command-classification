from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.training import run_baseline_training  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run WissAI baseline EEG training.")
    parser.add_argument("--config", required=True, help="YAML training config path.")
    args = parser.parse_args()

    report = run_baseline_training(args.config)
    if report["status"] == "skipped":
        print("Baseline training skipped.")
        print(report["reason"])
        print(f"Report written to {report['training_config']['outputs']['report_path']}")
        return 0

    print("Baseline training complete.")
    print(f"Accuracy: {report['metrics']['accuracy']:.3f}")
    print(f"Report written to {report['training_config']['outputs']['report_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
