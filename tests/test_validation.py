from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.io import load_yaml
from mythoskolis_pipeline.validation import VALIDATION_RULES, build_validation_report


def load_demo() -> dict:
    return load_yaml(PROJECT_ROOT / "examples/data/demo-genealogy.yaml")


class ValidationTests(unittest.TestCase):
    def test_demo_is_valid(self) -> None:
        report = build_validation_report(load_demo())
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["stats"]["entity_count"], 8)
        self.assertEqual(report["stats"]["narrative_group_count"], 1)

    def test_rule_count_is_reported_from_named_rules(self) -> None:
        report = build_validation_report(load_demo())
        self.assertEqual(report["stats"]["validation_rule_count"], len(VALIDATION_RULES))
        self.assertEqual(len(VALIDATION_RULES), 16)

    def test_duplicate_entity_id_is_rejected(self) -> None:
        data = load_demo()
        data["entities"].append(copy.deepcopy(data["entities"][0]))
        self.assertTrue(any("duplicate entity id" in error for error in build_validation_report(data)["errors"]))

    def test_entity_group_namespace_collision_is_rejected(self) -> None:
        data = load_demo()
        data["narrative_groups"][0]["id"] = "ciel"
        self.assertTrue(any("shared by entity" in error for error in build_validation_report(data)["errors"]))

    def test_missing_participant_reference_is_rejected(self) -> None:
        data = load_demo()
        data["consorts"][0]["partners"][1]["entity"] = "inconnu"
        self.assertTrue(any("missing entity inconnu" in error for error in build_validation_report(data)["errors"]))

    def test_missing_group_member_is_rejected(self) -> None:
        data = load_demo()
        data["nuclear_families"][0]["children"][1]["group"]["members"].append("inconnu")
        self.assertTrue(any("contains missing entity inconnu" in error for error in build_validation_report(data)["errors"]))

    def test_non_reciprocal_alias_is_rejected(self) -> None:
        data = load_demo()
        data["entities"][4].pop("alter_self")
        self.assertTrue(any("without reciprocal alter_self" in error for error in build_validation_report(data)["errors"]))

    def test_alter_self_node_cannot_be_a_relation_participant(self) -> None:
        data = load_demo()
        data["consorts"][0]["partners"][0]["entity"] = "aurore"
        self.assertTrue(any("uses alter_self node aurore" in error for error in build_validation_report(data)["errors"]))

    def test_declaration_without_source_is_rejected(self) -> None:
        data = load_demo()
        data["siblings"][0]["sources"] = []
        self.assertTrue(any("has no usable source citation" in error for error in build_validation_report(data)["errors"]))

    def test_one_of_requires_two_options(self) -> None:
        data = load_demo()
        data["nuclear_families"][1]["parents"][1]["one_of"] = [{"entity": "ciel"}]
        self.assertTrue(any("one_of requires at least two" in error for error in build_validation_report(data)["errors"]))

    def test_undirected_declaration_requires_two_participants(self) -> None:
        data = load_demo()
        data["siblings"][0]["members"] = [{"entity": "orage"}]
        self.assertTrue(any("needs at least two participants" in error for error in build_validation_report(data)["errors"]))

    def test_citation_metrics_are_reproducible(self) -> None:
        stats = build_validation_report(load_demo())["stats"]
        self.assertEqual(stats["source_record_count"], 4)
        self.assertEqual(stats["unique_citation_count"], 4)


if __name__ == "__main__":
    unittest.main()
