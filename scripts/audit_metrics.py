from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.io import load_yaml
from mythoskolis_pipeline.validation import build_validation_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Print reproducible metrics for the public sample.")
    parser.add_argument("--input", default=str(PROJECT_ROOT / "examples/data/demo-genealogy.yaml"))
    args = parser.parse_args()
    report = build_validation_report(load_yaml(args.input))
    print(json.dumps(report["stats"], ensure_ascii=False, indent=2, sort_keys=True))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
