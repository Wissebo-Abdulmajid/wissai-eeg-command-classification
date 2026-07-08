from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from wissai.data_inventory import build_dataset_inventory, export_inventory_report  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a WissAI EEG CSV inventory report.")
    parser.add_argument("--data", required=True, help="Folder or CSV file to inventory.")
    parser.add_argument("--out", required=True, help="Output JSON report path.")
    args = parser.parse_args()

    inventory = build_dataset_inventory(args.data)
    export_inventory_report(inventory, args.out)
    print(
        f"Inventory written to {args.out}: "
        f"{inventory['total_files']} file(s), {inventory['total_rows']} row(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
