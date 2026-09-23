from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from run_inspector import DemoStore, START_DOCUMENT
from mythoskolis_pipeline.io import load_yaml


class InspectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="mythoskolis-inspector-test-")
        self.addCleanup(self.temporary.cleanup)
        self.store = DemoStore(Path(self.temporary.name))

    def test_starts_from_copy_and_keeps_versioned_example_unchanged(self) -> None:
        initial = load_yaml(START_DOCUMENT)
        self.assertEqual(self.store.snapshot()["document"], initial)
        self.assertNotEqual(self.store.document_path, START_DOCUMENT)
        full = load_yaml(PROJECT_ROOT / "examples/data/demo-genealogy.yaml")
        self.store.save(full, "Ajout de l’alternative")
        self.assertEqual(len(load_yaml(START_DOCUMENT)["nuclear_families"]), 1)
        self.assertEqual(len(load_yaml(self.store.document_path)["nuclear_families"]), 2)
        self.assertEqual(len(self.store.snapshot()["graph"]["extended_relations"]), 16)

    def test_rejects_unknown_participant_without_writing(self) -> None:
        original = self.store.document_path.read_text(encoding="utf-8")
        invalid = copy.deepcopy(self.store.document)
        invalid["nuclear_families"][0]["parents"][0]["entity"] = "unknown"
        with self.assertRaisesRegex(ValueError, "missing entity"):
            self.store.save(invalid)
        self.assertEqual(self.store.document_path.read_text(encoding="utf-8"), original)

    def test_only_two_fictional_sources_are_catalogued(self) -> None:
        self.assertEqual(set(self.store.texts), {"maelis-origines-du-monde", "sorell-origines-du-monde"})
        self.assertTrue(all(item["language"] == "fr" for item in self.store.texts.values()))
        self.assertFalse(any("hesiode" in item_id for item_id in self.store.texts))

    def test_offset_reference_is_checked_against_local_text(self) -> None:
        document = copy.deepcopy(self.store.document)
        document["nuclear_families"][0]["sources"][0]["passage"] = "maelis-origines-du-monde-[1160:1208]"
        self.store.save(document)
        invalid = copy.deepcopy(document)
        invalid["nuclear_families"][0]["sources"][0]["passage"] = "maelis-origines-du-monde-[999999:1000000]"
        with self.assertRaisesRegex(ValueError, "out-of-range offsets"):
            self.store.save(invalid)

    def test_undo_redo_and_reset_are_persistent(self) -> None:
        full = load_yaml(PROJECT_ROOT / "examples/data/demo-genealogy.yaml")
        self.store.save(full, "Alternative")
        self.store.move_history(-1)
        self.assertEqual(len(self.store.document["nuclear_families"]), 1)
        self.store.move_history(1)
        self.assertEqual(len(self.store.document["nuclear_families"]), 2)
        reopened = DemoStore(Path(self.temporary.name))
        self.assertEqual(reopened.snapshot()["history"]["count"], 2)
        reopened.reset()
        self.assertEqual(len(reopened.document["nuclear_families"]), 1)
        reopened.move_history(-1)
        self.assertEqual(len(reopened.document["nuclear_families"]), 2)


if __name__ == "__main__":
    unittest.main()
