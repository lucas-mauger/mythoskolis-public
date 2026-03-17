from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mythoskolis_pipeline.transform import (
    build_graph_payload,
    dedupe_relations,
    extract_relation_alternative_ids,
    extract_relation_self_uncertain_ids,
    extract_relation_target_ids,
    factorize_relation_entries,
)


class TransformTests(unittest.TestCase):
    def test_extract_relation_target_ids_supports_id_and_ids(self) -> None:
        self.assertEqual(extract_relation_target_ids({"id": "sky"}), ["sky"])
        self.assertEqual(
            extract_relation_target_ids({"ids": ["sky", "earth", "sky"]}),
            ["sky", "earth"],
        )

    def test_extract_relation_alternative_ids_supports_legacy_field(self) -> None:
        self.assertEqual(
            extract_relation_alternative_ids({"one_of": ["sky", "ether"]}),
            ["sky", "ether"],
        )

    def test_extract_relation_self_uncertain_ids_supports_scalar(self) -> None:
        self.assertEqual(
            extract_relation_self_uncertain_ids({"uncertain_self": "dawn"}),
            ["dawn"],
        )

    def test_dedupe_relations_computes_mixed_consensus(self) -> None:
        relations = [
            {
                "source_id": "sky",
                "target_id": "storm",
                "type": "parent",
                "consensus": True,
                "sources": [],
            },
            {
                "source_id": "sky",
                "target_id": "storm",
                "type": "parent",
                "consensus": False,
                "sources": [],
            },
        ]
        deduped = dedupe_relations(relations)
        self.assertEqual(len(deduped), 1)
        self.assertIsNone(deduped[0]["consensus"])

    def test_factorize_relation_entries_groups_identical_metadata(self) -> None:
        entries = [
            {
                "id": "storm",
                "consensus": True,
                "sources": [{"author": "Demo", "work": "Book", "passage": "1"}],
            },
            {
                "id": "dawn",
                "consensus": True,
                "sources": [{"author": "Demo", "work": "Book", "passage": "1"}],
            },
        ]
        factorized = factorize_relation_entries(entries)
        self.assertEqual(len(factorized), 1)
        self.assertEqual(factorized[0]["ids"], ["storm", "dawn"])

    def test_build_graph_payload_expands_uncertain_targets(self) -> None:
        data = {
            "entities": [
                {"id": "sky", "slug": "sky", "name": "Sky"},
                {
                    "id": "earth",
                    "slug": "earth",
                    "name": "Earth",
                    "relations": {
                        "consorts": [
                            {
                                "uncertain_target": ["sky", "ether"],
                                "consensus": False,
                                "sources": [{"author": "Demo", "work": "Book", "passage": "1"}],
                            }
                        ]
                    },
                },
                {"id": "ether", "slug": "ether", "name": "Ether"},
            ]
        }
        payload = build_graph_payload(data)
        self.assertEqual(len(payload["relations"]), 2)
        alternative_ids = {
            relation["target_id"] if relation["source_id"] == "earth" else relation["source_id"]
            for relation in payload["relations"]
        }
        self.assertEqual(alternative_ids, {"sky", "ether"})


if __name__ == "__main__":
    unittest.main()
