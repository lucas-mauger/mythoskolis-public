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
from mythoskolis_pipeline.transform import (
    build_graph_payload,
    dedupe_relations,
    normalize_entity,
    normalize_localized_passage,
    normalize_participant,
    transformation_counts,
)


def load_demo() -> dict:
    return load_yaml(PROJECT_ROOT / "examples/data/demo-genealogy.yaml")


class TransformTests(unittest.TestCase):
    def test_normalizes_localized_names_slugs_and_aliases(self) -> None:
        entity = normalize_entity(load_demo()["entities"][3])
        self.assertEqual(entity["name_i18n"], {"fr": "Aube", "en": "Dawn"})
        self.assertEqual(entity["slug_i18n"], {"default": "aube", "en": "dawn"})
        self.assertEqual(entity["alter_target"], "aurore")

    def test_normalizes_passage_dash_variants(self) -> None:
        self.assertEqual(normalize_localized_passage("A–1 | B—2"), "A-1|B-2")

    def test_parses_entity_group_and_one_of_participants(self) -> None:
        self.assertEqual(normalize_participant({"entity": "ciel"}), {"kind": "entity", "id": "ciel"})
        self.assertEqual(
            normalize_participant({"group": {"id": "g", "members": ["a", "b"]}}),
            {"kind": "group", "id": "g", "member_ids": ["a", "b"]},
        )
        one_of = normalize_participant({"one_of": [{"entity": "ciel"}, {"entity": "ether"}]})
        self.assertEqual([item["id"] for item in one_of["options"]], ["ciel", "ether"])

    def test_rejects_ambiguous_participant_shape(self) -> None:
        with self.assertRaises(ValueError):
            normalize_participant({"entity": "ciel", "group": "g"})

    def test_family_declaration_infers_parent_sibling_and_consort_edges(self) -> None:
        payload = build_graph_payload(load_demo())
        relation_types = {relation["type"] for relation in payload["relations"]}
        self.assertEqual(relation_types, {"parent", "sibling", "consort"})
        self.assertTrue(any(r["type"] == "parent" and r["source_id"] == "ciel" and r["target_id"] == "orage" for r in payload["relations"]))
        self.assertTrue(any(r["type"] == "sibling" and {r["source_id"], r["target_id"]} == {"aube", "eclair"} for r in payload["relations"]))
        self.assertTrue(any(r["type"] == "consort" and {r["source_id"], r["target_id"]} == {"ciel", "terre"} for r in payload["relations"]))

    def test_group_is_a_first_class_extended_node(self) -> None:
        payload = build_graph_payload(load_demo())
        self.assertEqual(payload["narrative_groups"][0]["kind"], "group")
        self.assertTrue(any("group" in {r["source_kind"], r["target_kind"]} for r in payload["extended_relations"]))

    def test_inline_group_membership_is_projected_onto_entities(self) -> None:
        payload = build_graph_payload(load_demo())
        orage = next(entity for entity in payload["entities"] if entity["id"] == "orage")
        self.assertEqual(orage["narrative_group_ids"], ["fronts-orageux"])

    def test_one_of_preserves_uncertainty_and_alternatives(self) -> None:
        payload = build_graph_payload(load_demo())
        relation = next(r for r in payload["relations"] if r["type"] == "parent" and r["source_id"] == "ether" and r["target_id"] == "aube")
        self.assertFalse(relation["consensus"])
        self.assertTrue(relation["source_texts"][0]["source_uncertain"])
        self.assertEqual(relation["source_texts"][0]["alternative_group_ids"], ["ciel"])

    def test_conflicting_declarations_produce_null_consensus(self) -> None:
        payload = build_graph_payload(load_demo())
        relation = next(r for r in payload["relations"] if r["type"] == "parent" and r["source_id"] == "ciel" and r["target_id"] == "aube")
        self.assertIsNone(relation["consensus"])
        self.assertEqual(len(relation["source_texts"]), 2)

    def test_undirected_edges_are_deduplicated_regardless_of_order(self) -> None:
        sources = [{"author": "Demo", "work": "A", "passage": "1", "consensus": True}]
        edges = dedupe_relations([
            {"source_id": "a", "source_kind": "entity", "target_id": "b", "target_kind": "entity", "type": "sibling", "consensus": True, "sources": sources},
            {"source_id": "b", "source_kind": "entity", "target_id": "a", "target_kind": "entity", "type": "sibling", "consensus": True, "sources": sources},
        ])
        self.assertEqual(len(edges), 1)

    def test_metrics_distinguish_expansion_from_deduplication(self) -> None:
        counts = transformation_counts(load_demo())
        self.assertEqual(counts["declaration_count"], 4)
        self.assertGreater(counts["expanded_relation_count"], counts["extended_graph_relation_count"])

    def test_transform_does_not_mutate_input(self) -> None:
        data = load_demo()
        original = copy.deepcopy(data)
        build_graph_payload(data)
        self.assertEqual(data, original)


if __name__ == "__main__":
    unittest.main()
