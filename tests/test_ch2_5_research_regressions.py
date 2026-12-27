"""Focused regressions for targeted 2026-12-27 Chapters 2–5 research batches.

These are occurrence-specific editorial decisions, not certification of every
verse in Chapters 2–5.  The lexical census and the historical all-700 reviews
remain separate checks.  English loose-gloss choices and established pins are
preserved unless the full verse supplies a supported correction.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_verses(*chapters):
    verses = {}
    for chapter in chapters:
        data = json.loads(
            (ROOT / "source" / f"ch{chapter}.json").read_text(encoding="utf-8")
        )
        for theme in data["themes"]:
            for part in theme["parts"]:
                for verse in part["sutras"]:
                    verses[verse["n"]] = verse
    return verses


VERSES = load_verses(2, 3, 4, 5)


def row(ref, iast):
    found = [
        candidate
        for flow in VERSES[ref]["flow"]
        for candidate in flow.get("words", [])
        if candidate[1] == iast
    ]
    if len(found) != 1:
        raise AssertionError((ref, iast, len(found)))
    return found[0]


class ChaptersTwoToFiveResearchRegressions(unittest.TestCase):
    def test_2_43_visesha_matches_the_localized_literal(self):
        # Shlokam and Śaṅkara give “specific/special” for viśeṣa; the existing
        # Nepali and Hindi literals already use विशेष.  English remains the
        # existing loose compound gloss, and bahulām remains separate.
        self.assertEqual(row("2.43", "viśeṣa"), [
            "विशेष", "viśeṣa", "many kinds", "विशेष", "विशेष",
        ])
        self.assertEqual(row("2.43", "bahulām")[2:], [
            "abundant", "प्रशस्त", "प्रचुर",
        ])
        self.assertIn("अनेक विशेष क्रिया", VERSES["2.43"]["lits"]["ne"])
        self.assertIn("अनेक विशेष कर्म", VERSES["2.43"]["lits"]["hi"])
        self.assertIn("many special rites", VERSES["2.43"]["lits"]["en"])

    def test_4_16_iti_and_atra_are_not_rewritten_as_a_new_case_analysis(self):
        # Śrīdhara and Śaṅkara explain iti atra as “as to”; other published
        # word lists give iti as “thus” or “these.”  The existing localized
        # quotative forms and the deliberate loose English row are retained.
        self.assertEqual(row("4.16", "iti")[2:], [
            "this", "यसरी", "इस प्रकार",
        ])
        self.assertEqual(row("4.16", "atra")[2:], [
            "here", "यहाँ", "यहाँ",
        ])
        self.assertIn("bewildered here", VERSES["4.16"]["lits"]["en"])
        self.assertIn("यस विषयमा", VERSES["4.16"]["lits"]["ne"])
        self.assertIn("यहाँ", VERSES["4.16"]["lits"]["hi"])

    def test_4_25_daivam_has_no_speculative_case_substitution(self):
        # Commentaries variously give “to gods”, “relating to gods”, and the
        # compound name daiva-yajña.  No single prepositional replacement was
        # established for all three rows, so the existing row is preserved.
        self.assertEqual(row("4.25", "daivam")[2:], [
            "of the gods", "दैव", "दैव",
        ])
        self.assertEqual(row("4.25", "paryupāsate")[2:], [
            "worship, serve", "पूजा गर्छन्", "पूजा करते हैं",
        ])
        self.assertIn("worship the gods through sacrifice",
                      VERSES["4.25"]["lits"]["en"])
        self.assertIn("देवताहरूको पूजा", VERSES["4.25"]["lits"]["ne"])
        self.assertIn("देवताओं की पूजा", VERSES["4.25"]["lits"]["hi"])

    def test_2_69_pasyatah_remains_attributive_to_the_sage(self):
        # The seeing-sage relation is attributive/genitive, not a finite-verb
        # replacement.  The existing loose English and localized rows remain.
        self.assertEqual(row("2.69", "paśyataḥ")[2:], [
            "for the seeing", "हेर्ने", "देखने वाले",
        ])
        self.assertEqual(row("2.69", "muneḥ")[2:], [
            "sage", "मुनिको", "मुनि का",
        ])
        self.assertIn("night for the sage who sees", VERSES["2.69"]["lits"]["en"])
        self.assertIn("देख्ने मुनिका निम्ति", VERSES["2.69"]["lits"]["ne"])
        self.assertIn("देखने वाले मुनि के लिए", VERSES["2.69"]["lits"]["hi"])

    def test_5_27_nasa_abhyantara_keeps_the_traditional_compound_reading(self):
        # Bhagavadgita.eu analyzes nāsābhyantara-cāriṇau as
        # nāsāyā abhyantare cāriṇāv iti, “moving inside the nose.”  Thus the
        # existing genitive nāsā plus separate abhyantara is not replaced by an
        # unsupported bare “inside the nostrils” gloss on nāsā alone.
        self.assertEqual(row("5.27", "nāsā")[2:], [
            "of the nostrils", "नासिकाका", "नासिका के",
        ])
        self.assertEqual(row("5.27", "abhyantara")[2:], [
            "within", "भित्र", "भीतर",
        ])
        self.assertEqual(row("5.27", "cāriṇau")[2:], [
            "moving", "चल्ने", "चलने वाले",
        ])
        self.assertIn("within the nostrils", VERSES["5.27"]["lits"]["en"])
        self.assertIn("नासिकाभित्र", VERSES["5.27"]["lits"]["ne"])
        self.assertIn("नासिका के भीतर", VERSES["5.27"]["lits"]["hi"])

    def test_2_31_dharmyat_is_not_forced_to_one_published_alternative(self):
        # The morphology is ablative, but published word lists variously give
        # “than a righteous [war]” and “for religious principles.”  The current
        # loose English row and the localized adjective + ablative war rows are
        # retained rather than replaced by a speculative exact reconstruction.
        self.assertEqual(row("2.31", "dharmyāt"), [
            "धर्म्यात्", "dharmyāt", "than the righteous", "धार्मिक", "धार्मिक",
        ])
        self.assertEqual(row("2.31", "yuddhāt")[2:], [
            "than war", "युद्धभन्दा", "युद्ध से",
        ])
        self.assertIn("righteous war", VERSES["2.31"]["lits"]["en"])
        self.assertIn("धर्मयुद्धभन्दा", VERSES["2.31"]["lits"]["ne"])
        self.assertIn("धर्मयुद्ध से", VERSES["2.31"]["lits"]["hi"])

    def test_5_13_manasa_uses_the_instrumental_english_gloss(self):
        # manasā is instrumental here: Shlokam and Holy Bhagavad Gita give
        # “by the mind,” and all three literals describe mental renunciation.
        # The already-correct Nepali and Hindi instrumental forms stay intact.
        self.assertEqual(row("5.13", "manasā"), [
            "मनसा", "manasā", "by the mind", "मनले", "मन से",
        ])
        self.assertIn("mentally renounced", VERSES["5.13"]["lits"]["en"])
        self.assertIn("मनबाटै", VERSES["5.13"]["lits"]["ne"])
        self.assertIn("मन से ही", VERSES["5.13"]["lits"]["hi"])

    def test_5_13_nine_gated_city_rows_remain_a_supported_split(self):
        # Shlokam gives navadvāre = “in the nine-gate” and pure = “in the
        # city.”  The existing rows distribute that locative phrase across the
        # compound and its head; the full literals confirm the same construction.
        self.assertEqual(row("5.13", "navadvāre"), [
            "नवद्वारे", "navadvāre", "in the nine-gated",
            "नौ ढोकाको", "नौ द्वारों वाले",
        ])
        self.assertEqual(row("5.13", "pure"), [
            "पुरे", "pure", "city", "सहरमा", "नगर में",
        ])
        self.assertIn("city of nine gates", VERSES["5.13"]["lits"]["en"])
        self.assertIn("नौ द्वारको नगरमा", VERSES["5.13"]["lits"]["ne"])
        self.assertIn("नौ द्वारों वाले नगर में", VERSES["5.13"]["lits"]["hi"])

    def test_5_20_sthirabuddhi_is_nominative_steady_minded(self):
        # The compound is nominative singular (“one with stable intelligence”),
        # not genitive “of steady intellect.”  The English correction also
        # matches the established 2.56 sthitadhīḥ gloss; the attested localized
        # compound forms remain unchanged.
        self.assertEqual(row("5.20", "sthirabuddhiḥ"), [
            "स्थिरबुद्धिः", "sthirabuddhiḥ", "steady-minded",
            "स्थिरबुद्धि", "स्थिरबुद्धि",
        ])
        self.assertEqual(row("5.20", "asammūḍhaḥ")[2:], [
            "undeluded", "अमोहित", "अमोहित",
        ])
        self.assertIn("with steady intellect", VERSES["5.20"]["lits"]["en"])
        self.assertIn("स्थिर बुद्धि", VERSES["5.20"]["lits"]["ne"])
        self.assertIn("स्थिर बुद्धि", VERSES["5.20"]["lits"]["hi"])

    def test_2_03_prohibitive_gamah_and_sma_are_contextual(self):
        # mā sma gamaḥ is a prohibitive construction, not an affirmative
        # “indeed” followed by a bare motion verb.  Mā is the prohibitive
        # particle (“do not”); sma emphasizes that prohibition.  Gamaḥ is
        # √gam (“go/yield”), not the verb √bhū (“be”).  Enjoy Learning Sanskrit
        # identifies the aorist injunctive and gives “you yield (to it)”; the
        # other published word lists give “take to” / “yield to.”
        self.assertEqual(row("2.03", "mā"), [
            "मा", "mā", "do not", "न", "मत",
        ])
        self.assertEqual(row("2.03", "na")[2:], ["not", "न", "नहीं"])
        self.assertEqual(row("2.03", "sma"), [
            "स्म", "sma", "emphatic with mā", "नै", "ही",
        ])
        self.assertEqual(row("2.03", "gamaḥ"), [
            "गमः", "gamaḥ", "yield to", "अपनाऊ", "अपनाओ",
        ])
        self.assertIn("Yield not to unmanliness", VERSES["2.03"]["lits"]["en"])
        self.assertIn("कापुरुषता नअपनाऊ", VERSES["2.03"]["lits"]["ne"])
        self.assertIn("कापुरुषता को मत अपना", VERSES["2.03"]["lits"]["hi"])

    def test_next_participle_rows_remain_supported(self):
        # These are retention verdicts after reading each complete verse, not
        # a blanket replacement of absolutives by a different English form.
        expected = {
            ("2.03", "tyaktvā"): ["having abandoned", "त्यागेर", "त्यागकर"],
            ("3.20", "sampaśyan"): ["having regard for", "ध्यान राख्दै", "ध्यान रखते हुए"],
            ("4.22", "kṛtvā"): ["having done", "गरेर", "करके"],
            ("5.11", "tyaktvā"): ["having abandoned", "त्यागेर", "त्यागकर"],
            ("5.29", "jñātvā"): ["having known", "जानेर", "जानकर"],
        }
        for (ref, iast), gloss in expected.items():
            with self.subTest(verse=ref, word=iast):
                self.assertEqual(row(ref, iast)[2:], gloss)


if __name__ == "__main__":
    unittest.main()
