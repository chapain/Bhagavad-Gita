"""Regression tests for the literal-coverage screening tokenizer.

These tests protect the measurement, not a claim that every reported hole or
ballast item is a semantic defect.  Editorial adjudication remains separate.
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
import audit_literal_coverage as coverage  # noqa: E402


class LiteralCoverageTokenizerTests(unittest.TestCase):
    def test_iast_names_stay_whole(self):
        self.assertEqual(
            coverage.tokens_en("Bhīṣma and Pāṇḍava's sons"),
            ["bhīṣma", "pāṇḍava's", "sons"],
        )

    def test_plural_and_possessive_candidates_match_symmetrically(self):
        for left, right in (("sons", "son"), ("Kurus", "Kuru"),
                            ("Arjuna's", "Arjuna"), ("ours", "our"),
                            ("heroes", "hero"), ("shoes", "shoe"),
                            ("houses", "house"), ("buses", "bus"),
                            ("studies", "study")):
            with self.subTest(left=left, right=right):
                self.assertFalse(coverage.en_keys(left).isdisjoint(
                    coverage.en_keys(right)))

    def test_hero_does_not_collapse_to_heroe(self):
        self.assertIn("hero", coverage.en_keys("heroes"))
        self.assertNotIn("heroe", coverage.en_keys("heroes"))

    def test_audit_accepts_a_singular_row_for_a_plural_literal(self):
        verse = {
            "n": "1.04",
            "lits": {"en": "Here are heroes", "ne": "", "hi": ""},
            "flow": [{"words": [["शूराः", "śūrāḥ", "hero", "", ""]]}],
        }
        with mock.patch.object(coverage, "sutras", return_value=iter([verse])):
            result = list(coverage.audit())
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0:2], ("1.04", "en"))
        self.assertEqual(result[0][3], [])

    def test_english_ballast_uses_the_english_tokenizer(self):
        verse = {
            "n": "9.99",
            "lits": {"en": "known", "ne": "", "hi": ""},
            "flow": [{"words": [["शब्द", "śabda", "unlisted", "", ""]]}],
        }
        with mock.patch.object(coverage, "sutras", return_value=iter([verse])):
            result = list(coverage.ballast())
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0:2], ("9.99", "en"))
        self.assertEqual(result[0][3], ["unlisted→शब्द"])


if __name__ == "__main__":
    unittest.main()
