from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.io import load_yaml, write_yaml
from mythoskolis_pipeline.transform import factorize_dataset


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Factorize repetitive Mythoskolis YAML relations.")
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the source YAML file.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to the factorized YAML file.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    factorized = factorize_dataset(load_yaml(args.input))
    write_yaml(args.output, factorized)
    print(f"Factorized dataset written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
