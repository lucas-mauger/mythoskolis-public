from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.io import load_yaml
from mythoskolis_pipeline.validation import build_validation_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate Mythoskolis YAML and graph coverage.")
    parser.add_argument(
        "--input",
        default=str(PROJECT_ROOT / "examples/data/demo-genealogy.yaml"),
        help="Path to the input YAML file.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = build_validation_report(load_yaml(args.input))
    stats = report.get("stats", {})
    print(f"Entities: {stats.get('entity_count', 0)}")
    print(f"Narrative groups: {stats.get('narrative_group_count', 0)}")
    print(f"Factorized declarations: {stats.get('declaration_count', 0)}")
    print(f"Extended read-model edges: {stats.get('extended_graph_relation_count', 0)}")
    print(f"Unique citations: {stats.get('unique_citation_count', 0)}")
    print(f"Validation rules: {stats.get('validation_rule_count', 0)}")
    if report.get("warnings"):
        print("Warnings:")
        for warning in report["warnings"]:
            print(f"- {warning}")
    if report.get("errors"):
        print("Errors:")
        for error in report["errors"]:
            print(f"- {error}")
        return 1
    print("Validation OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
