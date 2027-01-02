"""Regression checks for honest verification-ledger accounting."""
import json
import unittest
from pathlib import Path

from source.verification_summary import summarize


ROOT = Path(__file__).resolve().parents[1]


class VerificationSummaryTests(unittest.TestCase):
    def test_sanskrit_commentary_is_not_an_outside_translation(self):
        result = summarize([
            {"witnesses": ["shankara-bhashya"]},
            {"witnesses": ["besant-1922"]},
            {"witnesses": []},
        ])
        self.assertEqual(result["any_witness"], 2)
        self.assertEqual(result["shankara"], 1)
        self.assertEqual(result["translation_witness"], 1)
        self.assertEqual(result["translation_gap"], 2)

    def test_current_ledger_accounting_is_not_overclaimed(self):
        ledger = json.loads(
            (ROOT / "source" / "verifications.json").read_text(encoding="utf-8")
        )
        result = summarize(ledger["checked"])
        # These are metadata counts, not a claim that every row was semantically
        # certified. Update them deliberately when new evidence is recorded.
        self.assertEqual(result["entries"], 700)
        self.assertEqual(result["dated"], 700)
        self.assertEqual(result["sanskrit_read"], 700)
        self.assertEqual(result["any_witness"], 700)
        self.assertEqual(result["shankara"], 643)
        self.assertEqual(result["translation_witness"], 700)
        self.assertEqual(result["translation_gap"], 0)

    def test_besant_comparison_records_have_complete_metadata(self):
        ledger = json.loads(
            (ROOT / "source" / "verifications.json").read_text(encoding="utf-8")
        )
        comparisons = [
            (ref, entry)
            for ref, entry in ledger["checked"].items()
            if "App EN:" in entry.get("note", "")
            and "IAST:" in entry.get("note", "")
            and "Besant (1922), Discourse" in entry.get("note", "")
        ]
        self.assertEqual(len(comparisons), 554)
        for _ref, entry in comparisons:
            self.assertEqual(entry["date"], "2027-01-02")
            self.assertIn("besant-1922", entry["witnesses"])

    def test_stale_pending_metadata_is_not_restored(self):
        ledger = json.loads(
            (ROOT / "source" / "verifications.json").read_text(encoding="utf-8")
        )
        self.assertNotIn("awaiting the depth re-read", ledger["_about"])
        self.assertIn("not an outside translation", ledger["_about"])
        self.assertIn("translation gap is 0", ledger["_shankara_witness_coverage"])
        self.assertIn("Translation comparison completed 2027-01-02", ledger["_about"])


if __name__ == "__main__":
    unittest.main()
