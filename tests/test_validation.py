from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.validation import build_validation_report


def demo_dataset() -> dict:
    return {
        "entities": [
            {
                "id": "sky",
                "slug": "sky",
                "name": "Sky",
                "relations": {
                    "children": [
                        {
                            "ids": ["storm", "dawn"],
                            "sources": [{"author": "Demo", "work": "Book", "passage": "1-3"}],
                        }
                    ]
                },
            },
            {
                "id": "earth",
                "slug": "earth",
                "name": "Earth",
                "relations": {
                    "consorts": [
                        {
                            "id": "sky",
                            "sources": [{"author": "Demo", "work": "Book", "passage": "1-2"}],
                        }
                    ]
                },
            },
            {"id": "storm", "slug": "storm", "name": "Storm"},
            {"id": "dawn", "slug": "dawn", "name": "Dawn"},
        ]
    }


class ValidationTests(unittest.TestCase):
    def test_demo_dataset_has_no_errors(self) -> None:
        report = build_validation_report(demo_dataset())
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["stats"]["entity_count"], 4)
        self.assertGreater(report["stats"]["graph_relation_count"], 0)

    def test_duplicate_ids_are_reported(self) -> None:
        data = demo_dataset()
        data["entities"].append({"id": "sky", "slug": "sky-2", "name": "Sky clone"})
        report = build_validation_report(data)
        self.assertIn("duplicate entity id: sky", report["errors"])

    def test_orphan_relation_target_is_reported(self) -> None:
        data = demo_dataset()
        data["entities"][0]["relations"]["children"][0]["ids"].append("unknown")
        report = build_validation_report(data)
        self.assertTrue(
            any("points to missing entity unknown" in error for error in report["errors"])
        )

    def test_missing_alias_target_is_reported(self) -> None:
        data = demo_dataset()
        data["entities"].append(
            {"id": "aurora", "slug": "aurora", "name": "Aurora", "alter_self": "missing"}
        )
        report = build_validation_report(data)
        self.assertTrue(
            any("alter_self points to missing entity missing" in error for error in report["errors"])
        )


if __name__ == "__main__":
    unittest.main()
