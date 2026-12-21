"""Run with python -m unittest -v test_retrieval."""
import math
import os
from pathlib import Path
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from index_local import build
from minisearch.search_call import search, DEFAULT_INDEX


class SearchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.index = self.root / "sample.parquet"

    def test_legacy_layout(self):
        pq.write_table(pa.table({"_1": ["war", "peace", "war"],
                                 "_2": ["1.txt", "1.txt", "2.txt"],
                                 "_3": [1., 2., 4.]}), self.index)
        self.assertEqual(search("WAR, peace war", 20, index_path=self.index),
                         (2, [(3., "1.txt"), (2., "2.txt")]))
        self.assertEqual(search("absent", 2, index_path=self.index), (0, []))

    def test_empty(self):
        for q, n in [("", 3), ("!!!", 2), ("data", 0)]:
            self.assertEqual(search(q, n, index_path=self.index), (0, []))
        with self.assertRaises(ValueError):
            build(self.root, self.index)

    def test_weight_and_rank(self):
        for name, text in {"a": "blue blue sea", "b": "blue sky", "c": "red sky"}.items():
            (self.root / (name+".txt")).write_text(text, encoding="utf8")
        build(self.root, self.index)
        with self.assertRaises(FileExistsError):
            build(self.root, self.index)
        n, hits = search("Blue", 1, index_path=self.index)
        self.assertEqual((n, hits[0][1]), (1, "a.txt"))
        self.assertAlmostEqual(hits[0][0], (1+math.log10(2))*math.log10(1.5))
        self.assertEqual(search("blue sky", 1, index_path=self.index)[1][0][1], "b.txt")

    def test_shipped_index(self):
        path = Path(os.environ.get("MINISEARCH_INDEX_PATH", DEFAULT_INDEX))
        if not path.exists():
            self.skipTest("No archived index")
        n, hits = search("war peace", 3, index_path=path)
        self.assertEqual(n, 3)
        self.assertEqual([d for _, d in hits], ["pg70427.txt", "pg70343.txt", "pg70419.txt"])


if __name__ == "__main__":
    unittest.main()
