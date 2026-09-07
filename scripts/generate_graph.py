from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.io import load_yaml, write_json
from mythoskolis_pipeline.transform import build_graph_payload
from mythoskolis_pipeline.validation import build_validation_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate graph JSON from Mythoskolis YAML.")
    parser.add_argument(
        "--input",
        default=str(PROJECT_ROOT / "examples/data/demo-genealogy.yaml"),
        help="Path to the input YAML file.",
    )
    parser.add_argument(
        "--output",
        default=str(PROJECT_ROOT / "artifacts/demo-genealogy.graph.json"),
        help="Path to the output JSON file.",
    )
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Generate even if validation would fail.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data = load_yaml(args.input)
    report = build_validation_report(data)
    if report.get("errors") and not args.skip_validation:
        print("Validation failed. Refusing to generate JSON.", file=sys.stderr)
        for error in report["errors"]:
            print(f"- {error}", file=sys.stderr)
        return 1
    payload = build_graph_payload(data)
    write_json(args.output, payload)
    print(f"Generated {len(payload['entities'])} entities")
    print(f"Generated {len(payload['relations'])} entity-to-entity relations")
    print(f"Generated {len(payload['extended_relations'])} extended relations")
    print(f"Output: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
