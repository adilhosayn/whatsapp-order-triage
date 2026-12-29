import re
import unicodedata
import unittest
from pathlib import Path


class Readme(unittest.TestCase):
    def test_no_dashes_of_any_kind(self):
        text = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
        found = [c for c in text if unicodedata.category(c) == "Pd" or c in "\u2212\u00ad"]
        self.assertEqual(found, [])
        self.assertIsNone(re.search(r"&(?:[mn]dash|#\d+|#x[0-9a-f]+);", text, re.I))
