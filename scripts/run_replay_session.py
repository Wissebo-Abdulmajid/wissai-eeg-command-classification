"""Run a public-safe replay-mode inference session from a CSV file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.config import DEFAULT_STEP, DEFAULT_WINDOW_SIZE  # noqa: E402
from wissai.predictors import DemoPredictor  # noqa: E402
from wissai.realtime import ReplaySessionConfig, run_replay_session, session_to_json  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, help="Path to an EEG CSV file.")
    parser.add_argument(
        "--feature-set",
        default="channel_stats_28",
        choices=["channel_stats_28", "extended_stats", "flattened_window"],
    )
    parser.add_argument("--window-size", type=int, default=DEFAULT_WINDOW_SIZE)
    parser.add_argument("--step-size", type=int, default=DEFAULT_STEP)
    parser.add_argument("--confidence-threshold", type=float, default=0.5)
    parser.add_argument("--max-windows", type=int, default=None)
    parser.add_argument(
        "--demo-predictor",
        action="store_true",
        help="Use the deterministic demo predictor. Not a trained EEG model.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Replay stream and windows without predictions.",
    )
    parser.add_argument("--out", required=True, help="JSON output path for summary and events.")
    return parser


def run_from_args(args: argparse.Namespace) -> dict[str, object]:
    if args.demo_predictor and args.dry_run:
        raise ValueError("Choose either --demo-predictor or --dry-run, not both.")

    use_dry_run = args.dry_run or not args.demo_predictor
    predictor = DemoPredictor() if args.demo_predictor else None
    config = ReplaySessionConfig(
        window_size=args.window_size,
        step_size=args.step_size,
        feature_set=args.feature_set,
        confidence_threshold=args.confidence_threshold,
        max_windows=args.max_windows,
        dry_run=use_dry_run,
        predictor_name="DemoPredictor" if args.demo_predictor else "none",
    )
    summary, events = run_replay_session(args.csv, predictor=predictor, config=config)
    payload = session_to_json(summary, events)

    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = run_from_args(args)
    except Exception as exc:  # noqa: BLE001
        parser.error(str(exc))

    summary = payload["summary"]
    if not isinstance(summary, dict):
        parser.error("Unexpected replay summary payload.")
    print("Replay session complete.")
    print(f"Windows: {summary['total_windows']}")
    print(f"Predictions: {summary['total_predictions']}")
    print(f"Accepted: {summary['accepted_predictions']}")
    print(f"Rejected: {summary['rejected_predictions']}")
    if args.demo_predictor:
        print("Demo predictor only; not a trained EEG model.")
    print(f"Wrote: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
