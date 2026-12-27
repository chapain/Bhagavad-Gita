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
    def test_4_01_proktavan_nepali_bracketed_copula(self):
        # proktavān is a perfect participle agreeing with aham, not a finite
        # past-tense verb.  The selected Nepali gloss retains that participle
        # and marks the supplied copula हो in brackets; Hindi and the complete
        # Nepali literal are deliberately unchanged.
        self.assertEqual(row("4.01", "proktavān")[2:], [
            "declared, taught", "उपदेश दिएको (हो)", "उपदेश दिया",
        ])
        # 4.04 retains its own established sikāeko/sikhāyā gloss; it is not
        # propagated into 4.01.
        self.assertEqual(row("4.04", "proktavān")[2:], [
            "taught", "सिकाएको", "सिखाया",
        ])
        self.assertIn("उपदेश दिएको थिएँ", VERSES["4.01"]["lits"]["ne"])

    def test_4_02_nashtah_localized_past_helpers_are_explicit(self):
        # naṣṭaḥ is “lost/destroyed”; the bracketed Nepali and Hindi helpers
        # make “the yoga was lost” explicit and agree with the existing
        # literals.  English remains unchanged.
        self.assertEqual(row("4.02", "naṣṭaḥ")[2:], [
            "lost", "नष्ट (भयो)", "नष्ट (हुआ)",
        ])
        self.assertIn("यो योग लोप भयो", VERSES["4.02"]["lits"]["ne"])
        self.assertIn("यह योग लुप्त हो गया", VERSES["4.02"]["lits"]["hi"])

    def test_4_03_asi_nepali_matches_the_literal(self):
        # In bhaktaḥ asi, the Nepali literal uses हौ with the predicate
        # भक्त; retain that occurrence-specific form and the Hindi हो row.
        self.assertEqual(row("4.03", "asi")[2:], [
            "you are", "हौ", "हो",
        ])
        self.assertIn("भक्त र मित्र हौ", VERSES["4.03"]["lits"]["ne"])
        # The paraphrase repeats the same bhaktaḥ asi / me / sakhā relation;
        # keep its copula and possessive aligned with the literal as well.
        self.assertIn("my devotee and friend", VERSES["4.03"]["paras"]["en"])
        self.assertIn("मेरो भक्त र मित्र हौ", VERSES["4.03"]["paras"]["ne"])
        self.assertIn("तू मेरा भक्त और मित्र है", VERSES["4.03"]["paras"]["hi"])

    def test_4_04_iti_quotative_connectors_match_literals(self):
        # In proktavāniti, iti marks the reported content of Arjuna's question.
        # Keep the contextual English "that" and use the language-specific
        # quotative connectors already present in the complete literals.
        self.assertEqual(row("4.04", "iti")[2:], [
            "that", "भनी", "कि",
        ])
        self.assertIn("सिकाउनुभएको भनी", VERSES["4.04"]["lits"]["ne"])
        self.assertIn("समझूँ कि", VERSES["4.04"]["lits"]["hi"])

    def test_4_04_uvaca_hindi_matches_the_literal(self):
        # Both "arjuna bole" and "arjuna ne kaha" occur in Hindi translations.
        # With arjunaḥ = अर्जुन ने, the coherent paired gloss is कहा, matching
        # the complete Hindi literal; Nepali and English remain unchanged.
        self.assertEqual(row("4.04", "uvāca")[2:], [
            "said", "भने", "कहा",
        ])
        self.assertEqual(row("4.04", "arjunaḥ")[4], "अर्जुन ने")
        self.assertIn("अर्जुन ने कहा", VERSES["4.04"]["lits"]["hi"])

    def test_4_05_tava_and_uvaca_match_the_literals(self):
        # tava modifies plural janmāni: the literals use तिम्रा / तेरे.
        self.assertEqual(row("4.05", "tava")[2:], [
            "your", "तिम्रा", "तेरे",
        ])
        self.assertIn("तिम्रा पनि", VERSES["4.05"]["lits"]["ne"])
        self.assertIn("तेरे भी", VERSES["4.05"]["lits"]["hi"])
        self.assertEqual(row("4.05", "me")[2:], [
            "my", "मेरा", "मेरे",
        ])
        self.assertIn("मेरा धेरै जन्महरू", VERSES["4.05"]["lits"]["ne"])
        self.assertIn("मेरे अनेक जन्म", VERSES["4.05"]["lits"]["hi"])
        # With śrībhagavān = श्रीभगवान् ने, कहा matches the Hindi literal.
        self.assertEqual(row("4.05", "uvāca")[2:], [
            "said", "भन्नुभयो", "कहा",
        ])
        self.assertIn("श्री भगवान् ने कहा", VERSES["4.05"]["lits"]["hi"])

    def test_4_06_avyayatma_is_the_imperishable_self(self):
        # avyayātmā is a nominative compound, not a genitive “of” phrase.
        self.assertEqual(row("4.06", "avyayātmā")[2:], [
            "imperishable Self", "अविनाशी आत्मा", "अविनाशी आत्मा",
        ])
        self.assertIn("अविनाशी आत्मा", VERSES["4.06"]["lits"]["ne"])
        self.assertIn("अविनाशी आत्मा", VERSES["4.06"]["lits"]["hi"])
        san_rows = [
            w for flow in VERSES["4.06"]["flow"]
            for w in flow.get("words", []) if w[1] == "san"
        ]
        self.assertEqual(len(san_rows), 2)
        for san_row in san_rows:
            self.assertEqual(san_row[2:], ["being", "भएर", "होते हुए"])

    def test_4_08_owner_directed_manifestation_and_time_glosses(self):
        self.assertEqual(row("4.08", "sādhūnām")[2:], [
            "of the good people", "सज्जनहरूका", "सज्जनों का",
        ])
        self.assertEqual(row("4.08", "sambhavāmi")[2:], [
            "appear/manifest", "प्रकट हुन्छु", "प्रकट होता हूँ",
        ])
        yuge_rows = [
            w for flow in VERSES["4.08"]["flow"]
            for w in flow.get("words", []) if w[1] == "yuge"
        ]
        self.assertEqual(len(yuge_rows), 2)
        self.assertEqual([r[2] for r in yuge_rows], ["in age", "after age"])
        for yuge_row in yuge_rows:
            self.assertEqual(yuge_row[3:], ["युगमा", "युग में"])
        # sambhavāmi is manifestation, not physical birth, in both the
        # complete literal and its paraphrase in every language.
        for field in ("lits", "paras"):
            self.assertIn("manifest myself in every age", VERSES["4.08"][field]["en"])
            self.assertIn("प्रकट हुन्छु", VERSES["4.08"][field]["ne"])
            self.assertIn("प्रकट होता हूँ", VERSES["4.08"][field]["hi"])
        self.assertNotIn("I take birth", VERSES["4.08"]["lits"]["en"])
        self.assertNotIn("I am born", VERSES["4.08"]["paras"]["en"])
        self.assertNotIn("जन्म लिन्छु", VERSES["4.08"]["lits"]["ne"])
        self.assertNotIn("जन्म लेता हूँ", VERSES["4.08"]["lits"]["hi"])

    def test_4_09_eti_attains_with_separate_negation_and_affirmative_clauses(self):
        eti_rows = [
            w for flow in VERSES["4.09"]["flow"]
            for w in flow.get("words", []) if w[1] == "eti"
        ]
        self.assertEqual(len(eti_rows), 2)
        for eti_row in eti_rows:
            self.assertEqual(eti_row[2:], [
                "attains", "प्राप्त गर्दछ", "प्राप्त करता है",
            ])
        # The first eti is lexical “attains” under the separate na row;
        # the second is the affirmative mām eti clause.  Do not read the
        # first clause as an affirmative “attains birth again.”
        self.assertEqual(row("4.09", "na")[2:], ["not", "न", "नहीं"])
        self.assertEqual(row("4.09", "mām")[2:], [
            "to me", "मलाई", "मुझे",
        ])
        expected = {
            "en": ("does not attain birth again", "he attains me"),
            "ne": ("फेरि जन्म प्राप्त गर्दैन", "ऊ मलाई प्राप्त गर्दछ"),
            "hi": ("फिर जन्म प्राप्त नहीं करता", "वह मुझे प्राप्त करता है"),
        }
        for field in ("lits", "paras"):
            for lang, phrases in expected.items():
                for phrase in phrases:
                    with self.subTest(field=field, lang=lang, phrase=phrase):
                        self.assertIn(phrase, VERSES["4.09"][field][lang])
        # The old affirmative “comes” wording is not allowed to reappear in
        # either the literal or the paraphrase.
        for field in ("lits", "paras"):
            self.assertNotIn("he comes to me", VERSES["4.09"][field]["en"])
            self.assertNotIn("मकहाँ आउँछ", VERSES["4.09"][field]["ne"])
            self.assertNotIn("मुझ तक आता है", VERSES["4.09"][field]["hi"])

    def test_4_10_mam_krodhah_and_putah_match_the_context(self):
        # The owner directed an occurrence-specific locative gloss for
        # mām upāśritāḥ, superseding the earlier accusative-only proposal.
        self.assertEqual(row("4.10", "mām")[2:], [
            "in me", "ममा", "मुझमें",
        ])
        # The compound names attachment, fear and anger; Nepali क्रोध is not
        # pluralized merely because the Sanskrit compound is nominative plural.
        self.assertEqual(row("4.10", "krodhāḥ")[2:], [
            "anger", "क्रोध", "क्रोध",
        ])
        self.assertIn("क्रोधबाट मुक्त", VERSES["4.10"]["lits"]["ne"])
        self.assertEqual(row("4.10", "pūtāḥ")[2:], [
            "being purified", "शुद्ध भएर", "शुद्ध होकर",
        ])
        # mām upāśritāḥ is “taking refuge in me,” not “taking my refuge.”
        for field in ("lits", "paras"):
            self.assertIn("ममा शरण", VERSES["4.10"][field]["ne"])
            self.assertIn("मुझमें शरण", VERSES["4.10"][field]["hi"])
            self.assertNotIn("मेरो शरण", VERSES["4.10"][field]["ne"])
            self.assertNotIn("मेरी शरण", VERSES["4.10"][field]["hi"])
        # Keep the Hindi paraphrase's plural/ergative construction coherent:
        # the plural subject is resumed by उन्होंने before शरण ली.
        self.assertIn("उन्होंने मुझमें शरण ली", VERSES["4.10"]["paras"]["hi"])
        self.assertIn("taking refuge in me", VERSES["4.10"]["lits"]["en"])
        self.assertIn("taking shelter in me", VERSES["4.10"]["paras"]["en"])

    def test_4_11_bhajami_means_favour_not_receipt(self):
        # tān ... aham bhajāmi is “I favour them”; the separate tān and
        # aham rows already supply “them” and “I.”  “I receive” is not a
        # supported alternative for bhajāmi in this verse.
        self.assertEqual(row("4.11", "bhajāmi")[2:], [
            "I favour", "अनुग्रह गर्छु", "अनुग्रह करता हूँ",
        ])
        self.assertIn("I favour them", VERSES["4.11"]["lits"]["en"])
        self.assertIn("अनुग्रह गर्छु", VERSES["4.11"]["lits"]["ne"])
        self.assertIn("अनुग्रह करता हूँ", VERSES["4.11"]["lits"]["hi"])

    def test_4_14_limpanti_uses_localized_causative_glosses(self):
        # The complete literals use the causative “make attached” pattern:
        # Nepali लिप्त पार्दैन and Hindi लिप्त नहीं करते.  The affirmative
        # plural word-row glosses therefore use पार्दछन् / करते हैं; English
        # remains the established loose “cling to, stain” gloss.
        self.assertEqual(row("4.14", "limpanti")[2:], [
            "cling to, stain", "लिप्त पार्दछन्", "लिप्त करते हैं",
        ])
        self.assertIn("कर्मले मलाई लिप्त पार्दैन", VERSES["4.14"]["lits"]["ne"])
        self.assertIn("कर्म मुझे लिप्त नहीं करते", VERSES["4.14"]["lits"]["hi"])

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
