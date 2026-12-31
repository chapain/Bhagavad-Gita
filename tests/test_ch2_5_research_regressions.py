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
    def test_4_01_proktavan_and_abravi_match_reviewed_sentences(self):
        # The reviewed natural Nepali sentence uses finite उपदेश दिएँ; this
        # deliberately supersedes the earlier bracketed readability copula.
        self.assertEqual(row("4.01", "proktavān")[2:], [
            "declared, taught", "उपदेश दिएँ", "उपदेश दिया",
        ])
        self.assertEqual(row("4.01", "abravīt")[2:], ["proclaimed (it)", "घोषणा गरे", "कहा"])
        # 4.04 retains its own established sikāeko/sikhāyā gloss; it is not
        # propagated into 4.01.
        self.assertEqual(row("4.04", "proktavān")[2:], ["taught", "सिकाएको", "सिखाया (था)"])
        self.assertIn("उपदेश दिएँ", VERSES["4.01"]["lits"]["ne"])
        self.assertIn("घोषणा गरे", VERSES["4.01"]["lits"]["ne"])
        self.assertIn("मैंने यह अविनाशी योग", VERSES["4.01"]["lits"]["hi"])
        self.assertIn("मनु ने इक्ष्वाकु को कहा", VERSES["4.01"]["lits"]["hi"])

    def test_4_02_nashtah_and_reviewed_literals_align(self):
        # The approved natural sentences use नष्ट भयो and लुप्त हो गया.  The
        # word row keeps the supplied auxiliaries visibly bracketed.
        self.assertEqual(row("4.02", "naṣṭaḥ")[2:], ["lost (was)", "नष्ट (भयो)", "लुप्त (हो गया)"])
        self.assertIn("त्यही योग यहाँ नष्ट भयो", VERSES["4.02"]["lits"]["ne"])
        self.assertIn("वह योग यहाँ लुप्त हो गया", VERSES["4.02"]["lits"]["hi"])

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

    def test_4_03_anvaya_based_literals_and_retained_iti_row(self):
        verse = VERSES["4.03"]
        self.assertEqual(verse["lits"], {
            "en": "This same ancient yoga is declared to you by me today; because you are my devotee and friend, this indeed is the supreme secret.",
            "ne": "यही प्राचीन योग आज मबाट तिमीलाई भनिएको छ; किनकि तिमी मेरो भक्त र मित्र हौ — वास्तवमा, यो उत्तम रहस्य हो।",
            "hi": "यही प्राचीन योग आज मेरे द्वारा तुझे कहा गया है; क्योंकि तू मेरा भक्त और मित्र है — वास्तव में, यह उत्तम रहस्य है।",
        })
        # This is the documented loose/contextual row; do not silently
        # rewrite it to match the because relation in the complete literals.
        self.assertEqual(row("4.03", "iti")[2:], [
            "because, thus", "यसरी", "इस प्रकार",
        ])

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

    def test_4_04_anvaya_literals_and_case_forms(self):
        verse = VERSES["4.04"]
        self.assertEqual(verse["lits"], {
            "en": "Arjuna said: Your birth is later, and the birth of Vivasvān is earlier; how am I to understand that you taught this in the beginning?",
            "ne": "अर्जुनले भने: तपाईंको जन्म पछिको, र विवस्वान्को जन्म पहिलेको; तपाईंले सुरुमा यो सिकाउनुभएको भनी म कसरी बुझूँ?",
            "hi": "अर्जुन ने कहा: आपका जन्म पीछे का है, और विवस्वान् का जन्म पहले का; मैं कैसे समझूँ कि आपने आदि में इसे सिखाया था?",
        })
        # Keep the established case forms and quotative row aligned with the
        # literals; do not propagate the separate 4.01 proktavān gloss here.
        self.assertEqual(row("4.04", "aparam")[2:], ["later", "पछिको", "पीछे का (है)"])
        self.assertEqual(row("4.04", "param")[2:], ["earlier", "पहिलेको (र)", "पहले का"])
        self.assertEqual(row("4.04", "proktavān")[2:], ["taught", "सिकाएको", "सिखाया (था)"])
        self.assertEqual(row("4.04", "iti")[2:], [
            "that", "भनी", "कि",
        ])

    def test_4_05_vyatitani_uses_the_reviewed_perfect_gloss(self):
        self.assertEqual(row("4.05", "vyatītāni")[2:], ["have passed", "बितिसकेको (छन्)", "बीत चुके (हैं)"])

    def test_4_05_anvaya_literals_and_established_rows(self):
        # tava modifies plural janmāni: the literals use तिम्रा / तेरे.
        self.assertEqual(row("4.05", "tava")[2:], [
            "your", "तिम्रा", "तेरे",
        ])
        self.assertEqual(row("4.05", "me")[2:], ["mine", "मेरा", "मेरे"])
        # With śrībhagavān = श्रीभगवान् ने, कहा matches the Hindi literal.
        self.assertEqual(row("4.05", "uvāca")[2:], [
            "said", "भन्नुभयो", "कहा",
        ])
        self.assertEqual(VERSES["4.05"]["lits"], {
            "en": "The Blessed Lord said: O Arjuna! Many births of mine and yours have passed; O scorcher of foes! I know them all, but you do not know them.",
            "ne": "श्रीभगवान्ले भन्नुभयो: हे अर्जुन, मेरा र तिम्रा धेरै जन्महरू बितिसकेको छन्; हे परन्तप, म ती सबै जान्दछु, तर तिमी जान्दैनौ।",
            "hi": "श्रीभगवान् ने कहा: हे अर्जुन, मेरे और तेरे अनेक जन्म बीत चुके हैं; हे परंतप, मैं उन सबको जानता हूँ, किन्तु तू नहीं जानता।",
        })

    def test_4_06_avyayatma_is_the_imperishable_self(self):
        # avyayātmā is a nominative compound, not a genitive “of” phrase.
        self.assertEqual(row("4.06", "avyayātmā")[2:], ["imperishable Self", "अविनाशी आत्मा (र)", "अविनाशी आत्मा"])
        self.assertIn("अविनाशी आत्मा", VERSES["4.06"]["lits"]["ne"])
        self.assertIn("अविनाशी आत्मा", VERSES["4.06"]["lits"]["hi"])
        san_rows = [
            w for flow in VERSES["4.06"]["flow"]
            for w in flow.get("words", []) if w[1] == "san"
        ]
        self.assertEqual(len(san_rows), 2)
        for san_row in san_rows:
            self.assertEqual(san_row[2:], ["being", "भएर", "होते हुए"])

    def test_4_07_atmanam_readability_matches_the_literals(self):
        self.assertEqual(row("4.07", "ātmānam")[2:], [
            "myself", "आफैँलाई", "अपने आपको",
        ])
        self.assertIn("आफैँलाई", VERSES["4.07"]["lits"]["ne"])
        self.assertIn("अपने आपको", VERSES["4.07"]["lits"]["hi"])

    def test_4_08_owner_directed_manifestation_and_time_glosses(self):
        self.assertEqual(row("4.08", "sādhūnām")[2:], ["of the good people", "असलहरूको", "साधुओं की"])
        self.assertEqual(row("4.08", "sambhavāmi")[2:], [
            "appear/manifest", "प्रकट हुन्छु", "प्रकट होता हूँ",
        ])
        yuge_rows = [
            w for flow in VERSES["4.08"]["flow"]
            for w in flow.get("words", []) if w[1] == "yuge"
        ]
        self.assertEqual(len(yuge_rows), 2)
        self.assertEqual([r[2] for r in yuge_rows], ["age after age", "age after age"])
        for yuge_row in yuge_rows:
            self.assertEqual(yuge_row[3:], ["युग-युगमा", "युग-युग में"])
        # sambhavāmi is manifestation, not physical birth, in both the
        # complete literal and its paraphrase in every language.
        for field in ("lits", "paras"):
            self.assertIn("manifest myself age after age", VERSES["4.08"][field]["en"])
            self.assertIn("प्रकट हुन्छु", VERSES["4.08"][field]["ne"])
            self.assertIn("प्रकट होता हूँ", VERSES["4.08"][field]["hi"])
            self.assertIn("युग-युगमा", VERSES["4.08"][field]["ne"])
            self.assertIn("युग-युग में", VERSES["4.08"][field]["hi"])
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
        # Keep the localized paraphrases in the same present tense as the
        # English paraphrase, with the plural subject resumed naturally.
        self.assertIn("ममा शरण लिन्छन्", VERSES["4.10"]["paras"]["ne"])
        self.assertIn("वे मुझमें शरण लेते हैं", VERSES["4.10"]["paras"]["hi"])
        self.assertIn("मेरा भाव प्राप्त करते हैं", VERSES["4.10"]["paras"]["hi"])
        self.assertIn("taking refuge in me", VERSES["4.10"]["lits"]["en"])
        self.assertIn("seek refuge in me", VERSES["4.10"]["paras"]["en"])

    def test_4_09_anvaya_order_literal_readability(self):
        # The vocative and clauses now follow the anvaya while retaining the
        # established lexical rows for evam, tattvatah, na, eti, and mām.
        self.assertEqual(VERSES["4.09"]["lits"], {
            "en": "O Arjuna! He who thus knows my divine birth and action in truth, having abandoned the body, he does not attain birth again; he attains me.",
            "ne": "हे अर्जुन! जसले यसरी मेरो दिव्य जन्म र कर्म वास्तवमा जान्दछ, शरीर त्यागेर ऊ फेरि जन्म प्राप्त गर्दैन; ऊ मलाई प्राप्त गर्दछ।",
            "hi": "हे अर्जुन! जो इस प्रकार मेरे दिव्य जन्म और कर्म को वास्तव में जानता है, शरीर त्यागकर वह फिर जन्म प्राप्त नहीं करता; वह मुझे प्राप्त करता है।",
        })
        self.assertEqual(row("4.09", "evam")[2:], [
            "thus", "यसरी", "इस प्रकार",
        ])
        self.assertEqual(row("4.09", "tattvataḥ")[2:], [
            "in truth", "वास्तव (मा)", "वास्तव (में)",
        ])

    def test_4_10_readability_helpers_are_bracketed(self):
        expected_rows = {
            "vīta": ["free from", "बाट मुक्त", "से मुक्त"],
            "bhaya": ["fear", "भय (र)", "भय (और)"],
            "manmayāḥ": [
                "absorbed in me", "ममा लीन (भएका)", "मुझ में लीन (हुए)",
            ],
            "upāśritāḥ": [
                "taking refuge", "शरण (लिएका)", "शरण (लिए हुए)",
            ],
            "jñāna": ["of knowledge", "ज्ञान (को)", "ज्ञान (की)"],
            "bahavaḥ": ["many", "धेरै (ले)", "अनेकों"],
            "āgatāḥ": ["have reached", "प्राप्त गरेका छन्", "प्राप्त किया है"],
        }
        for iast, expected in expected_rows.items():
            with self.subTest(iast=iast):
                self.assertEqual(row("4.10", iast)[2:], expected)
        self.assertEqual(VERSES["4.10"]["lits"], {
            "en": "Many, free from attachment, fear and anger, absorbed in me and taking refuge in me, purified by the austerity of knowledge, have attained my state.",
            "ne": "आसक्ति, भय र क्रोधबाट मुक्त, ममा लीन भएका, ममा शरण लिएका, ज्ञानको तपस्याले शुद्ध भएर धेरैले मेरो भाव प्राप्त गरेका छन्।",
            "hi": "आसक्ति, भय और क्रोध से मुक्त, मुझ में लीन हुए, मुझमें शरण लिए हुए, ज्ञान की तपस्या से शुद्ध होकर अनेकों ने मेरा भाव प्राप्त किया है।",
        })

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

    def test_4_11_anvaya_order_and_bracketed_connectors(self):
        # Approved readability alignment: the vocative comes first, and the
        # correlative is singular rather than the former reduplicated wording.
        self.assertEqual(VERSES["4.11"]["lits"], {
            "en": "O Pārtha! Those who take refuge in me in whatever way, I favour them in the same way; people follow my path in every way.",
            "ne": "हे पार्थ! जसले जसरी ममा शरण लिन्छन्, त्यसरी नै म तिनीहरूलाई अनुग्रह गर्छु; मानिसहरू सबै तरिकाले मेरो मार्गको अनुसरण गर्छन्।",
            "hi": "हे पार्थ! जो जैसे मुझमें शरण लेते हैं, वैसे ही मैं उन पर अनुग्रह करता हूँ; मनुष्य सब प्रकार से मेरे मार्ग का अनुसरण करते हैं।",
        })
        self.assertEqual(row("4.11", "ye")[2:], ["who", "जसले", "जो"])
        self.assertEqual(row("4.11", "mām")[2:], [
            "me", "मलाई (ममा)", "मुझे (मुझमें)",
        ])
        self.assertEqual(row("4.11", "tān")[2:], [
            "them", "तिनीहरूलाई", "उन (पर)",
        ])
        self.assertEqual(row("4.11", "vartma")[2:], [
            "path", "मार्ग (को)", "मार्ग (का)",
        ])
        # These rows carry the correlative and emphasis without new helpers.
        self.assertEqual(row("4.11", "yathā")[2:], [
            "in whatever way", "जसरी", "जैसे",
        ])
        self.assertEqual(row("4.11", "tathā")[2:], [
            "in that way", "त्यसरी", "वैसे ही",
        ])
        self.assertEqual(row("4.11", "eva")[2:], ["indeed", "नै", "ही"])
        self.assertNotIn("जसरी जसरी", VERSES["4.11"]["lits"]["ne"])
        self.assertNotIn("जिस-जिस प्रकार", VERSES["4.11"]["lits"]["hi"])

    def test_4_12_anvaya_order_and_readability_helpers(self):
        self.assertEqual(VERSES["4.12"]["lits"], {
            "en": "Those who desire the success of actions worship the gods here; indeed, in the human world, success born of action comes quickly.",
            "ne": "कर्महरूको सिद्धि चाहनेहरू यहाँ देवताहरूको पूजा गर्छन्; किनकि मानव लोकमा कर्मबाट जन्मेको सिद्धि छिट्टै हुन्छ।",
            "hi": "कर्मों की सिद्धि चाहने वाले यहाँ देवताओं की पूजा करते हैं; क्योंकि मनुष्य-लोक में कर्म से उत्पन्न सिद्धि शीघ्र होती है।",
        })
        self.assertEqual(row("4.12", "karmaṇām")[2:], [
            "of actions", "कर्महरूको", "कर्मों का (की)",
        ])
        self.assertEqual(row("4.12", "hi")[2:], [
            "indeed", "नै (किनकि)", "ही (क्योंकि)",
        ])
        self.assertEqual(row("4.12", "loke")[2:], ["world", "संसारमा, लोकमा", "संसार में, लोक में"])
        self.assertEqual(row("4.12", "bhavati")[2:], ["comes to be", "हुन्छ", "होती है"])
        # The other earlier lexical decisions remain intact beneath the genitive helpers.
        self.assertEqual(row("4.12", "mānuṣe")[2:], [
            "in the human", "मानव", "मनुष्य",
        ])
        self.assertEqual(row("4.12", "karmajā")[2:], [
            "born of action", "कर्मबाट जन्मेको", "कर्म से उत्पन्न",
        ])
        # Owner, 2026-12-30: a gloss must read natural in its own language.
        # This row briefly carried the Sanskrit case instead (devatāḥ is the
        # accusative object of yajanti, so "देवताहरू (लाई)"), but Nepali and
        # Hindi both say the object of पूजा/रक्षा/चिन्तन in the genitive:
        # "देवताहरूको पूजा", "देवताओं की पूजा". The marker follows the
        # sentence the app prints, not the vibhakti on its own.
        self.assertEqual(row("4.12", "devatāḥ")[2:], [
            "the gods", "देवताहरू (को)", "देवताओं (की)",
        ])

    def test_4_13_anvaya_order_and_bracketed_readability_helpers(self):
        self.assertEqual(VERSES["4.13"]["lits"], {
            "en": "According to the division of guṇas and actions, the fourfold order was created by me; though I am its doer, know me as the non-doer and imperishable.",
            "ne": "गुण र कर्मको विभागअनुसार मैले चार वर्ण सृष्टि गरेको हुँ; म यसको कर्ता भए पनि मलाई अकर्ता र अविनाशी जान।",
            "hi": "गुण और कर्म के विभाग के अनुसार मैंने चार वर्णों की रचना की है; यद्यपि मैं इसका कर्ता हूँ, मुझे अकर्ता और अविनाशी जानो।",
        })
        self.assertEqual(row("4.13", "karma")[2:], [
            "and actions", "कर्म (को)", "कर्म (के)",
        ])
        self.assertEqual(row("4.13", "api")[2:], [
            "even (though)", "(भए) पनि", "भी (यद्यपि)",
        ])
        self.assertEqual(row("4.13", "akartāram")[2:], [
            "as the non-doer", "अकर्ता (र)", "अकर्ता (और)",
        ])
        # The established lexical decisions remain intact beneath the helpers.
        self.assertEqual(row("4.13", "guṇa")[2:], [
            "of qualities", "गुण र", "गुण और",
        ])
        self.assertEqual(row("4.13", "mām")[2:], ["me", "मलाई", "मुझे"])
        self.assertEqual(row("4.13", "viddhi")[2:], ["know", "जान", "जानो"])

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

    def test_4_14_anvaya_literal_removes_unsupported_also(self):
        # saḥ has no api: the former NE/HI “also” was not in the anvaya.
        self.assertEqual(VERSES["4.14"]["lits"], {
            "en": "Actions do not stain me, nor have I any longing for the fruit of action; he who knows me thus is not bound by actions.",
            "ne": "कर्मले मलाई लिप्त पार्दैन, न मलाई कर्मफलको कामना नै छ; जसले मलाई यसरी जान्दछ, ऊ कर्मले बाँधिँदैन।",
            "hi": "कर्म मुझे लिप्त नहीं करते, न मुझे कर्म-फल की इच्छा ही है; जो मुझे ऐसा जानता है, वह कर्मों से नहीं बँधता।",
        })
        self.assertNotIn("ऊ पनि", VERSES["4.14"]["lits"]["ne"])
        self.assertNotIn("वह भी", VERSES["4.14"]["lits"]["hi"])
        # The preceding test pins limpanti; paraphrases were not edited.

    def test_4_14_sprha_uses_kamana_in_nepali_and_hindi(self):
        # कामना matches the Nepali literal and avoids the greed-tinged
        # लालसा; English longing already carries the same neutral desire sense.
        self.assertEqual(row("4.14", "spṛhā")[2:], ["longing", "कामना (नै छ)", "कामना (इच्छा ही है)"])

    def test_2_43_visesha_matches_the_localized_literal(self):
        # Shlokam and Śaṅkara give “specific/special” for viśeṣa; the existing
        # Nepali and Hindi literals already use विशेष.  English remains the
        # existing loose compound gloss, and bahulām remains separate.
        self.assertEqual(row("2.43", "viśeṣa"), [
            "विशेष", "viśeṣa", "many kinds", "विशेष", "विशेष",
        ])
        self.assertEqual(row("2.43", "bahulām")[2:], [
            "abundant", "भरिएका", "भरे (प्रचुर)",
        ])
        self.assertIn("अनेक विशेष क्रिया", VERSES["2.43"]["lits"]["ne"])
        self.assertIn("अनेक विशेष कर्म", VERSES["2.43"]["lits"]["hi"])
        self.assertIn("many special rites", VERSES["2.43"]["lits"]["en"])

    def test_4_15_anvaya_literal_restores_ancient_agent(self):
        self.assertEqual(VERSES["4.15"]["lits"], {
            "en": "Knowing this, the ancient seekers of liberation performed action; therefore you too perform action, as was done before by the ancients.",
            "ne": "यो जानेर, प्राचीन मुक्तिकामीहरूले कर्म गरे; त्यसैले तिमी पनि कर्म गर, जसरी पूर्वजहरूद्वारा पहिले कर्म गरिएको थियो।",
            "hi": "यह जानकर प्राचीन मुक्तिकामियों ने कर्म किया; इसलिए तू भी कर्म कर, जैसा पूर्वजों ने पहले किया था।",
        })
        def rows(iast):
            return [r for f in VERSES["4.15"]["flow"] for r in f["words"] if r[1] == iast]
        self.assertEqual([r[2:] for r in rows("pūrvaiḥ")], [["by the ancients", "पूर्वजहरूद्वारा", "पूर्वजों द्वारा"], ["by the ancients", "पूर्वजहरूद्वारा", "पूर्वजों द्वारा"]])
        self.assertEqual([r[2:] for r in rows("kṛtam")], [["performed", "गरिएको", "किया हुआ"], ["performed", "गरिएको", "किया हुआ"]])
        self.assertEqual(row("4.15", "pūrvataram")[2:], ["in earlier times", "पहिले", "पहले"])
        self.assertEqual(row("4.15", "api")[2:], ["even", "पनि", "भी"])
        self.assertEqual(row("4.15", "eva")[2:], ["indeed, too", "पनि", "भी"])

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

    def test_4_16_yat_readability_helper_is_bracketed(self):
        self.assertEqual(VERSES["4.16"]["lits"], {
            "en": "What is action, what is inaction — even the wise are bewildered here; I shall declare to you that action, knowing which you will be released from evil.",
            "ne": "के कर्म, के अकर्म — यस विषयमा ज्ञानीहरू पनि अलमलमा परेका छन्; म तिमीलाई त्यो कर्म बताउनेछु, जसलाई जानेर तिमी अशुभबाट मुक्त हुनेछौ।",
            "hi": "क्या कर्म, क्या अकर्म — यहाँ ज्ञानी भी उलझन में हैं; मैं तुझे वह कर्म बताऊँगा, जिसे जानकर तू अशुभ से मुक्त हो जाएगा।",
        })
        self.assertEqual(row("4.16", "yat")[2:], ["which", "जुन (जसलाई)", "जो (जिसे)"])
        self.assertEqual(row("4.16", "mohitāḥ")[2:], [
            "bewildered (are)", "अलमलमा परेका, भ्रमित (छन्)", "उलझन में, भ्रमित (हैं)",
        ])
        self.assertIn("जसलाई जानेर", VERSES["4.16"]["lits"]["ne"])
        self.assertIn("जिसे जानकर", VERSES["4.16"]["lits"]["hi"])

    def test_4_11_paraphrases_restore_reciprocal_favour(self):
        # The approved row is bhajāmi = I favour, not “welcome” or “accept.”
        expected = {
            "en": "“Those who take refuge in me in any way are favoured by me in return. People follow my path in every way, Arjuna.”",
            "ne": "“जसले जसरी ममा शरण लिन्छ, म तिनीहरूलाई त्यसरी नै अनुग्रह गर्छु। मानिसहरू सबै प्रकारले मेरै बाटो पछ्याउँछन्।”",
            "hi": "“जो जैसे मुझमें शरण लेता है, मैं उन्हें उसी तरह अनुग्रह करता हूँ। अर्जुन, लोग सब प्रकार से मेरे मार्ग पर चलते हैं।”",
        }
        for lang, text in expected.items():
            self.assertEqual(VERSES["4.11"]["paras"][lang], text)
        self.assertNotIn("welcome", VERSES["4.11"]["paras"]["en"])
        self.assertNotIn("ग्रहण", VERSES["4.11"]["paras"]["ne"])
        self.assertNotIn("स्वीकार", VERSES["4.11"]["paras"]["hi"])

    def test_4_12_hindi_paraphrase_keeps_success_not_fruit(self):
        # The other two languages already render karmajā siddhiḥ as success;
        # the Hindi paraphrase must not turn it into the fruit of action.
        self.assertEqual(
            VERSES["4.12"]["paras"]["hi"],
            "“कर्म की सफलता चाहने वाले लोग देवताओं की पूजा करते हैं; मनुष्य-लोक में कर्म से जन्मी सफलता शीघ्र मिलती है।”",
        )
        self.assertNotIn("कर्म का फल", VERSES["4.12"]["paras"]["hi"])

    def test_4_14_paraphrases_do_not_restore_unsupported_also(self):
        expected = {
            "en": "“I crave no results; actions do not stain me. Whoever knows me thus is not bound by actions.”",
            "ne": "“म कर्मफलको कामना गर्दिनँ; कर्मले मलाई लिप्त पार्दैन। जसले मलाई यसरी जान्दछ, ऊ कर्मको बन्धनबाट मुक्त हुन्छ।”",
            "hi": "“म कर्म-फल की इच्छा नहीं करता; कर्म मुझे लिप्त नहीं करते। जो मुझे ऐसा जानता है, वह कर्म के बंधन से मुक्त होता है।”",
        }
        for lang, text in expected.items():
            self.assertEqual(VERSES["4.14"]["paras"][lang], text)
        self.assertNotIn("equally free", VERSES["4.14"]["paras"]["en"])
        self.assertNotIn("पनि", VERSES["4.14"]["paras"]["ne"])
        self.assertNotIn("भी", VERSES["4.14"]["paras"]["hi"])

    def test_4_17_gahanā_literal_row_and_paraphrase_agree(self):
        self.assertEqual(VERSES["4.17"]["lits"], {
            "en": "Indeed the nature of action must be understood, and of forbidden action too, and of inaction; the course of action is deep and mysterious.",
            "ne": "निश्चय नै कर्मको स्वरूप बुझ्नुपर्ने, र विकर्मको पनि, र अकर्मको पनि; कर्मको गति गहिरो र रहस्यमय छ।",
            "hi": "निश्चय ही कर्म का स्वरूप समझना चाहिए, और विकर्म का भी, और अकर्म का भी; कर्म की गति गहन और रहस्यमय है।",
        })
        self.assertEqual(row("4.17", "gahanā")[2:], [
            "mysterious, deep", "गहिरो, रहस्यमय", "गहन, रहस्यमय",
        ])
        karma_rows = [
            r for flow in VERSES["4.17"]["flow"]
            for r in flow.get("words", []) if r[1] == "karmaṇaḥ"
        ]
        self.assertEqual(karma_rows[0][2:], [
            "nature of action", "कर्मको (स्वरूप)", "कर्म का (स्वरूप)",
        ])
        self.assertEqual(row("4.17", "vikarmaṇaḥ")[2:], [
            "nature of forbidden action", "विकर्मको (स्वरूप)", "विकर्म का (स्वरूप)",
        ])
        self.assertEqual(row("4.17", "akarmaṇaḥ")[2:], [
            "nature of inaction", "अकर्मको (स्वरूप)", "अकर्म का (स्वरूप)",
        ])
        self.assertIn("गहिरो", VERSES["4.17"]["paras"]["ne"])
        self.assertIn("गहिरो र बुझ्न गाह्रो", VERSES["4.17"]["paras"]["ne"])

    def test_4_19_finite_rows_match_the_literals(self):
        self.assertEqual(row("4.19", "varjitāḥ")[2:], [
            "free from (are)", "रहित (छन्)", "रहित (हैं)",
        ])
        self.assertEqual(row("4.19", "dagdha")[2:], [
            "burnt (are)",
            "जलेका (छन्)",
            "जले हुए (हैं)",
        ])
        self.assertEqual(row("4.19", "karmāṇam")[2:], [
            "whose actions", "जसका कर्महरू", "जिसके कर्म",
        ])
        self.assertIn("actions are burnt", VERSES["4.19"]["lits"]["en"])
        self.assertIn("कर्महरू ज्ञानाग्निले जलेका", VERSES["4.19"]["lits"]["ne"])
        self.assertEqual(VERSES["4.19"]["lits"]["hi"], "जिसके सब आरम्भ इच्छा और संकल्प से रहित हैं, और जिसके कर्म ज्ञानाग्नि से जले हुए हैं — उसे ही ज्ञानी पण्डित कहते हैं।")

    def test_4_18_paraphrases_use_requested_copular_wording(self):
        expected = {
            "en": "“Who sees inaction in action, and who sees action in inaction, is wise among men — yoked, he performs every action.”",
            "ne": "“कर्ममा अकर्म देख्ने, अकर्ममा कर्म देख्ने — ऊ नै ज्ञानी; योगमा युक्त हो र सबै कर्म गर्ने हो।”",
            "hi": "“कर्म में अकर्म देखे, अकर्म में कर्म देखे — वही ज्ञानी है; योग में युक्त है और सभी कर्म करने वाला है।”",
        }
        for lang, value in expected.items():
            with self.subTest(language=lang):
                self.assertEqual(VERSES["4.18"]["paras"][lang], value)
        self.assertIn("युक्त हो", VERSES["4.18"]["paras"]["ne"])
        self.assertIn("सबै कर्म गर्ने हो", VERSES["4.18"]["paras"]["ne"])
        self.assertIn("युक्त है", VERSES["4.18"]["paras"]["hi"])
        self.assertNotIn("सम्पन्न गर्छ", VERSES["4.18"]["paras"]["ne"])
        self.assertNotIn("सिद्ध करता है", VERSES["4.18"]["paras"]["hi"])

    def test_latest_chapter_4_localized_glosses(self):
        expected = {
            ("4.17", "gatiḥ", 0): ["गति (छ)", "गति (है)"],
            ("4.18", "yaḥ", 1): ["जो (देख्छ)", "जो (देखता)"],
            ("4.18", "yuktaḥ", 0): ["युक्त (योगमा हो)", "युक्त (योग में है)"],
            ("4.18", "kṛtsnakarmakṛt", 0): ["सबै कर्म गर्ने (हो)", "सब कर्म करने वाला (है)"],
            ("4.19", "dagdha", 0): ["जलेका (छन्)", "जले हुए (हैं)"],
            ("4.22", "yadṛcchā", 0): ["अनायास (इच्छा बिनाको)", "अनायास (इच्छा के बिना)"],
            ("4.22", "lābha", 0): ["लाभ (मा)", "लाभ (में)"],
            ("4.22", "santuṣṭaḥ", 0): ["सन्तुष्ट (रहने)", "संतुष्ट (रहने वाला)"],
            ("4.22", "vimatsaraḥ", 0): ["डाहरहित (व्यक्ति)", "ईर्ष्या-रहित (व्यक्ति)"],
            ("4.22", "kṛtvā", 0): ["(कर्म) गरेर", "(कर्म) करके"],
        }
        for (ref, iast, occurrence), gloss in expected.items():
            found = [
                w for flow in VERSES[ref]["flow"]
                for w in flow.get("words", []) if w[1] == iast
            ]
            with self.subTest(verse=ref, form=iast, occurrence=occurrence):
                self.assertEqual(found[occurrence][3:], gloss)
        vyaktiko = [
            w for flow in VERSES["4.23"]["flow"]
            for w in flow.get("words", []) if "व्यक्तिको" in w[3]
        ]
        self.assertEqual(len(vyaktiko), 1)
        self.assertEqual(vyaktiko[0][1], "ācarataḥ")

    def test_4_21_literals_mean_desireless(self):
        self.assertEqual(VERSES["4.21"]["lits"]["ne"],
                         "इच्छारहित, मन र आत्मा संयमित, सबै परिग्रह त्यागेर, केवल शारीरिक कर्म गर्दा उसलाई पाप लाग्दैन।")
        self.assertEqual(VERSES["4.21"]["lits"]["hi"],
                         "इच्छा से रहित, मन और आत्मा संयमित, सब परिग्रह त्यागकर, केवल शारीरिक कर्म करने वाला वह पाप को नहीं प्राप्त होता।")
        self.assertEqual(row("4.21", "nirāśīḥ")[2:], ["free from desire", "इच्छारहित", "इच्छा से रहित"])
        self.assertNotIn("आशारहित", VERSES["4.21"]["lits"]["ne"])
        self.assertNotIn("आशा से रहित", VERSES["4.21"]["lits"]["hi"])

    def test_4_28_paraphrases_keep_the_cumulative_sacrifice_list(self):
        expected = {
            "en": "“Some sacrifice by giving wealth, by austerities, by yoga, and through scriptural learning and knowledge — all are seekers steadfast in their vows.”",
            "ne": "“अरूले धन दान गरेर, तपस्या, योग, शास्त्र अध्ययन र ज्ञानद्वारा यज्ञ गर्छन् — यी सबै आफ्नो व्रतमा दृढ साधक हुन्।”",
            "hi": "“अन्य लोग धन-दान, तप, योग, शास्त्र-अध्ययन और ज्ञान से यज्ञ करते हैं — सब अपने व्रत में दृढ़ साधक हैं।”",
        }
        for lang, text in expected.items():
            self.assertEqual(VERSES["4.28"]["paras"][lang], text)
        self.assertNotIn(" or through", VERSES["4.28"]["paras"]["en"])
        self.assertNotIn("कोही", VERSES["4.28"]["paras"]["ne"])
        self.assertNotIn("कोई", VERSES["4.28"]["paras"]["hi"])

    def test_4_32_paraphrases_keep_brahman_mouth(self):
        self.assertIn("ब्रह्मको मुखमा", VERSES["4.32"]["paras"]["ne"])
        self.assertIn("ब्रह्म के मुख में", VERSES["4.32"]["paras"]["hi"])
        for lang, text in VERSES["4.32"]["paras"].items():
            self.assertNotIn("शास्त्र" if lang != "en" else "scripture", text)

    def test_4_38_paraphrases_restore_self_and_by_himself(self):
        expected = {
            "en": "“Nothing purifies like wisdom. One perfected in yoga, by himself and in due time, attains it within the Self.”",
            "ne": "“ज्ञानजस्तो पवित्र अरू केही छैन। योगमा सिद्ध व्यक्ति समयक्रममा आफ्नै आत्मामा यसलाई आफैँ भेट्टाउँछ।”",
            "hi": "“ज्ञान से बढ़कर पवित्र कुछ नहीं है। योग में सिद्ध व्यक्ति समय के साथ स्वयं उसे अपने आत्मा में पाता है।”",
        }
        for lang, text in expected.items():
            self.assertEqual(VERSES["4.38"]["paras"][lang], text)
        self.assertNotIn("arising within himself", VERSES["4.38"]["paras"]["en"])

    def test_4_41_paraphrases_restore_self_possessed(self):
        expected = {
            "en": "“One who has surrendered his karma through yoga, whose doubts are cut by wisdom, and who is self-possessed — action cannot bind him, Arjuna.”",
            "ne": "“जसले योगद्वारा आफ्नो कर्म समर्पण गरेको छ, जसका सन्देह ज्ञानले काटिएका छन् र जो आत्मस्थ छ — उसलाई कर्मले बाँध्न सक्दैन, अर्जुन।”",
            "hi": "“जिसने योग से अपना कर्म समर्पण कर दिया है, जिसके सन्देह ज्ञान से कट गए हैं और जो आत्मस्थ है — उसे कर्म नहीं बाँधते, अर्जुन।”",
        }
        for lang, text in expected.items():
            self.assertEqual(VERSES["4.41"]["paras"][lang], text)
        self.assertIn("self-possessed", VERSES["4.41"]["paras"]["en"])
        self.assertIn("आत्मस्थ", VERSES["4.41"]["paras"]["ne"])
        self.assertIn("आत्मस्थ", VERSES["4.41"]["paras"]["hi"])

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
            "for the seeing", "देख्ने", "देखने वाले",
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
            "नौ ढोका (को)", "नौ द्वारों वाले",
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
        # These are occurrence-specific verb-row decisions after reading each
        # complete verse; the 4.22 row reflects the latest owner request.
        expected = {
            ("2.03", "tyaktvā"): ["having abandoned", "त्यागेर", "त्यागकर"],
            ("3.20", "sampaśyan"): ["having regard for", "ध्यान राख्दै", "ध्यान रखते हुए"],
            ("4.22", "kṛtvā"): ["having done", "(कर्म) गरेर", "(कर्म) करके"],
            ("5.11", "tyaktvā"): ["having abandoned", "त्यागेर", "त्यागकर"],
            ("5.29", "jñātvā"): ["having known", "जानेर", "जानकर"],
        }
        for (ref, iast), gloss in expected.items():
            with self.subTest(verse=ref, word=iast):
                self.assertEqual(row(ref, iast)[2:], gloss)

    def test_4_30_nepali_paraphrase_uses_the_sacrificial_instrument(self):
        # The literal and yajña-kṣapita-kalmaṣāḥ say that sacrifice consumes
        # the sins; therefore is not the relation expressed by that compound.
        self.assertEqual(
            VERSES["4.30"]["paras"]["ne"],
            "“अरूले खानपानमा संयम राखेर श्वासलाई श्वासमै अर्पण गर्छन्। यज्ञ बुझ्ने सबैका पाप यज्ञले भस्म हुन्छन्।”",
        )
        self.assertNotIn("त्यसैले", VERSES["4.30"]["paras"]["ne"])
        # api is an emphatic particle here; its existing indeed/पनि/भी reading
        # is retained rather than forced into a new particle count.
        self.assertEqual(row("4.30", "api")[2:], ["indeed", "पनि", "भी"])

    def test_4_35_yāsyasi_localized_readability_is_bracketed(self):
        self.assertEqual(row("4.35", "yāsyasi")[2:], [
            "you will go, fall (into)",
            "जानेछौ (पर्नेछौ)",
            "जाओगे (पड़ोगे)",
        ])
        # The separate na row supplies the negative; the literals already
        # render na punar moham as not falling into delusion again.
        self.assertIn("मोहमा पर्नेछैनौ", VERSES["4.35"]["lits"]["ne"])
        self.assertIn("मोह में नहीं पड़ेगा", VERSES["4.35"]["lits"]["hi"])
        self.assertIn("you will not again fall under delusion",
                      VERSES["4.35"]["lits"]["en"])

    def test_4_36_english_paraphrase_preserves_condition_and_future(self):
        self.assertEqual(
            VERSES["4.36"]["paras"]["en"],
            "“Even if you are the worst of sinners, the boat of knowledge alone will carry you across all evil.”",
        )
        self.assertIn("Even if you are", VERSES["4.36"]["lits"]["en"])
        self.assertIn("you shall cross", VERSES["4.36"]["lits"]["en"])
        self.assertNotIn("you were", VERSES["4.36"]["paras"]["en"])
        self.assertNotIn("would carry", VERSES["4.36"]["paras"]["en"])

    def test_4_40_nominative_doubting_soul_and_no_added_contrast(self):
        # saṁśayātmā is the nominative subject of vinaśyati, not a genitive
        # “of doubting mind.”  The following saṁśayātmanaḥ is genitive.
        self.assertEqual(row("4.40", "saṁśayātmā")[2:], ["doubting soul", "सन्देही आत्मा, सन्देहमा डुबेको मानिस", "सन्देही आत्मा, सन्देह से भरा हुआ पुरुष"])
        self.assertEqual(row("4.40", "saṁśayātmanaḥ")[2:], [
            "of the doubting soul", "सन्देही आत्माको (निम्ति)", "सन्देही आत्मा का (के लिए)",
        ])
        self.assertEqual(VERSES["4.40"]["lits"], {
            "en": "The ignorant man without faith, full of doubt, perishes; for the doubting soul there is neither this world, nor the next, nor happiness.",
            "ne": "अज्ञानी, श्रद्धारहित, सन्देहमा डुबेको मानिस नष्ट हुन्छ; सन्देही आत्माका निम्ति न यो लोक छ, न परलोक, न सुख।",
            "hi": "अज्ञानी, श्रद्धा-रहित, सन्देह से भरा हुआ पुरुष नष्ट होता है; सन्देही आत्मा के लिए न यह लोक है, न परलोक, न सुख।",
        })
        # Both ca rows mean “and”; the former But/तर/किन्तु was not in the
        # Sanskrit and was absent from all three paraphrases.
        for lang, connector in (("en", "But "), ("ne", "तर "), ("hi", "किन्तु ")):
            with self.subTest(lang=lang):
                self.assertFalse(VERSES["4.40"]["lits"][lang].startswith(connector))
                self.assertNotIn(connector, VERSES["4.40"]["paras"][lang])

    def test_4_35_atho_means_and_also(self):
        # atho is the additive connective in ātmani atho mayi: “in the Self
        # and also in me,” not a temporal “and then.”
        self.assertEqual(row("4.35", "atho")[2:], ["and also", "अनि", "और"])
        self.assertIn("and also in me", VERSES["4.35"]["lits"]["en"])

    def test_4_39_tatpara_refers_to_that_knowledge(self):
        # tat refers back to jñānam; the paraphrases should not replace that
        # referent with the broader word “goal.”
        self.assertEqual(row("4.39", "tatparaḥ")[2:], [
            "intent on it, devoted to it", "त्यसमा तत्पर", "उसी में तत्पर",
        ])
        self.assertEqual(VERSES["4.39"]["paras"], {
            "en": "“One who has faith, devotion to that knowledge, and mastery of the senses gains wisdom — and soon after gaining wisdom, finds supreme peace.”",
            "ne": "“जसमा श्रद्धा, ज्ञानप्रति समर्पण, र इन्द्रियमाथि विजय छ — उसले ज्ञान पाउँछ र त्यसपछि छिट्टै परम शान्तिमा पुग्छ।”",
            "hi": "“जिसमें श्रद्धा, ज्ञान के प्रति समर्पण, और इन्द्रियों पर विजय है — वह ज्ञान पाता है; और ज्ञान पाकर शीघ्र ही परम शान्ति तक पहुँचता है।”",
        })
        for lang in ("en", "ne", "hi"):
            with self.subTest(lang=lang):
                self.assertNotIn("goal", VERSES["4.39"]["paras"][lang])
                self.assertNotIn("लक्ष्य", VERSES["4.39"]["paras"][lang])


if __name__ == "__main__":
    unittest.main()
