"""Offline release contract, distributed with flutter-dev/scripts/kb/_shared.py."""
import hashlib
import unittest
from pathlib import Path

from scripts.kb import _shared as core


class SharedCoreTest(unittest.TestCase):
    def test_pinned_copy(self):
        source = Path(core.__file__)
        self.assertFalse(source.is_symlink())
        self.assertEqual(source.resolve().parent, Path(__file__).resolve().parents[1])
        self.assertEqual(core.RELEASE, "1.0.0")
        # Universal newlines: CRLF checkouts are valid copies.
        digest = hashlib.sha256(source.read_text(encoding="utf-8").encode("utf-8"))
        self.assertEqual(digest.hexdigest(), "6d218caadca9078d223b9d8f35c44efdbae93d7c4249095da31d074e0026cfc9")

    def test_document_and_point_identity(self):
        doc_id = core._make_id("https://docs.invalid/文档?q=1#界面")
        self.assertEqual(doc_id, "ab7ab7d4813dbbc1b62ed75558d35654fe8dfa1b")
        self.assertEqual(core._point_id(doc_id), 12356390650973633473)
        with self.assertRaises(ValueError):
            core._point_id("not-hex")

    def test_token_ranges(self):
        for ch in ("中", "。", "Ａ", chr(0x20000), chr(0x2EBEF)):
            self.assertTrue(core._is_cjk(ch))
        for ch in ("", "A", "0", chr(0x2EBF0)):
            self.assertFalse(core._is_cjk(ch))

    def test_normalize_scores(self):
        self.assertEqual(core._minmax([]), [])
        self.assertEqual(core._minmax([0, 1e-13]), [1.0, 1.0])
        self.assertEqual(core._minmax([0, 1e-12]), [0.0, 1.0])
        self.assertEqual(core._minmax([-2, 0, 2]), [0.0, 0.5, 1.0])

    def test_vector_conversion(self):
        class Vector:
            def tolist(self):
                return [1, "2.5"]

        self.assertEqual(core._vec_to_list(Vector()), [1.0, 2.5])
        self.assertEqual(core._vec_to_list((3, "4")), [3.0, 4.0])
        with self.assertRaises(ValueError):
            core._vec_to_list(["invalid"])

    def test_links_keep_first_occurrence(self):
        items = ["b", "a", "b", "c"]
        self.assertEqual(core._dedupe(items), ["b", "a", "c"])
        self.assertEqual(items, ["b", "a", "b", "c"])
