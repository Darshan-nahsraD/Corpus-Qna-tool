import math
import tempfile
import unittest
from pathlib import Path
from rank import paragraphs, rank


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "volume.txt"
        self.path.write_text(
            "('1', 0, 0, 1, 0) apple apple pear\n"
            "('1', 0, 0, 2, 1) pear\n"
            "('1', 0, 1, 3, 2) apple\n"
            "('1', 0, 2, 4, 3) plum\n", encoding="utf-8")

    def test_grouping_and_idf(self):
        self.assertEqual(len(list(paragraphs([self.path]))), 3)
        results = rank([self.path], "pear apple", set(), 5)
        self.assertEqual([r[1] for r in results], [("1", 0, 0), ("1", 0, 1)])
        expected = (1 + math.log(2)) * ((math.log(4 / 3) + 1) +
                                         (math.log(4 / 2) + 1))
        self.assertAlmostEqual(results[0][0], expected)

    def test_stopwords_and_limit(self):
        self.assertEqual(rank([self.path], "apple", {"apple"}, 2), [])
        self.assertEqual(len(rank([self.path], "apple", set(), 1)), 1)
        with self.assertRaises(ValueError):
            rank([self.path], "apple", set(), 0)

    def test_invalid_row(self):
        self.path.write_text("bad row\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            list(paragraphs([self.path]))


if __name__ == "__main__":
    unittest.main()
