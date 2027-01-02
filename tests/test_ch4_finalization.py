"""Focused regressions for the Chapter 4 finalization pass (4.24–4.42).

The brackets in localized rows are readability helpers.  The English lexical
meaning and the canonical Sanskrit/IAST/flow forms are not replaced by them.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = json.loads((ROOT / "source/ch4.json").read_text(encoding="utf-8"))
VERSES = {
    v["n"]: v
    for theme in CHAPTER["themes"]
    for part in theme["parts"]
    for v in part["sutras"]
}


def gloss(ref, iast, occurrence=0):
    matches = [
        row
        for flow in VERSES[ref]["flow"]
        for row in flow.get("words", [])
        if row[1] == iast
    ]
    return matches[occurrence][2:]


class ChapterFourFinalization(unittest.TestCase):
    def test_4_24_anvaya_matches_the_verified_reference_and_flow(self):
        verse = VERSES["4.24"]
        self.assertEqual(
            verse["anvaya"],
            "ब्रह्म अर्पणं, ब्रह्म हविः, ब्रह्मणा ब्रह्माग्नौ हुतम्; ब्रह्मकर्मसमाधिना तेन ब्रह्म एव गन्तव्यम्।",
        )
        self.assertEqual(
            verse["anvaya_iast"],
            "brahma arpaṇaṃ, brahma haviḥ, brahmaṇā brahmāgnau hutam; brahmakarmasamādhinā tena brahma eva gantavyam.",
        )
        # The printed verse remains the canonical fused/sandhi text.
        self.assertEqual(
            verse["d"],
            "ब्रह्मार्पणं ब्रह्म हविर्ब्रह्माग्नौ ब्रह्मणा हुतम् । ब्रह्मैव तेन गन्तव्यं ब्रह्मकर्मसमाधिना",
        )
        self.assertEqual(
            verse["t"],
            "brahmārpaṇaṃ brahma havirbrahmāgnau brahmaṇā hutam । brahmaiva tena gantavyaṃ brahmakarmasamādhinā",
        )
        self.assertEqual(verse["flow"][0]["d"], "ब्रह्मार्पणं ब्रह्म हविर्")
        self.assertEqual(verse["flow"][0]["t"], "brahmārpaṇaṃ brahma havir")
        self.assertEqual(
            [row[1] for row in verse["flow"][0]["words"]],
            ["brahma", "arpaṇam", "brahma", "haviḥ"],
        )

    def test_4_24_literals_and_paraphrases_keep_the_ladle_oblation_distinction(self):
        verse = VERSES["4.24"]
        self.assertEqual(verse["lits"], {
            "en": "The ladle is Brahman, the oblation is Brahman, offered in the fire of Brahman by Brahman; Brahman alone is reached by him who is absorbed in the action of Brahman.",
            "ne": "ब्रह्म नै आहुति चढाउने साधन हो, ब्रह्म नै हवनको सामग्री हो; ब्रह्मरूपी अग्निमा ब्रह्मद्वारा आहुति चढाइन्छ; ब्रह्मकर्ममा तल्लीन हुनेले ब्रह्म नै प्राप्त गर्छ।",
            "hi": "ब्रह्म ही आहुति देने का साधन है, ब्रह्म ही हवन की सामग्री है; ब्रह्म-रूप अग्नि में ब्रह्म द्वारा आहुति दी जाती है; ब्रह्म-कर्म में लीन होने वाला ब्रह्म को ही प्राप्त करता है।",
        })
        self.assertEqual(verse["paras"], {
            "en": "“The ladle, the offering, the fire and the one who offers are Brahman; one absorbed in the action of Brahman reaches Brahman.”",
            "ne": "“आहुति चढाउने साधन, हवनको सामग्री, अग्नि र आहुति चढाउने व्यक्ति — सबै ब्रह्म हुन्; यस्तो दृष्टिले कर्म गर्नेले ब्रह्म नै प्राप्त गर्छ।”",
            "hi": "“आहुति देने का साधन, हवन की सामग्री, अग्नि और आहुति देने वाला — सब ब्रह्म ही हैं; ऐसी दृष्टि से कर्म करने वाला ब्रह्म को ही प्राप्त करता है।”",
        })
        self.assertEqual(gloss("4.24", "arpaṇam"), [
            "the ladle (instrument of offering)",
            "आहुति चढाउने साधन (हो)",
            "आहुति देने का साधन (है)",
        ])
        self.assertEqual(gloss("4.24", "haviḥ"), [
            "the oblation", "आहुति (हवनको सामग्री हो)", "आहुति (हवन की सामग्री है)",
        ])

    def test_readability_helpers_across_the_remaining_verses(self):
        # (verse, IAST, occurrence, exact EN/NE/HI row glosses).  These are
        # occurrence-specific: repeated forms can have different relations.
        cases = [
            ("4.25", "yoginaḥ", 0, ["yogis", "योगीहरू (केही)", "योगी (कुछ)"]),
            ("4.25", "brahma", 0, ["of Brahman", "ब्रह्म (रूपी)", "ब्रह्म (रूप)"]),
            ("4.25", "yajñam", 1, ["sacrifice", "यज्ञ (लाई नै)", "यज्ञ (को ही)"]),
            ("4.26", "indriyāṇi", 0, ["the senses", "इन्द्रियहरू (लाई)", "इन्द्रियों को"]),
            ("4.26", "saṁyama", 0, ["of restraint", "संयम (रूपी)", "संयम (रूप)"]),
            ("4.26", "viṣayān", 0, ["objects", "विषयहरू (लाई)", "विषय (को)"]),
            ("4.26", "indriya", 0, ["of the senses", "इन्द्रिय (रूपी)", "इन्द्रिय (रूप)"]),
            ("4.27", "karmāṇi", 0, ["the activities", "क्रियाहरू (लाई)", "क्रियाओं (को)"]),
            ("4.27", "karmāṇi", 1, ["the activities", "क्रियाहरू (लाई)", "क्रियाओं (को)"]),
            ("4.27", "apare", 0, ["others", "अरू (ले)", "अन्य (लोग)"]),
            ("4.27", "yoga", 0, ["of yoga", "योग (रूपी)", "योग (रूप)"]),
            ("4.27", "dīpite", 0, ["kindled", "प्रज्वलित", "प्रज्वलित"]),
            ("4.28", "dravya", 0, ["of wealth", "द्रव्य (को)", "द्रव्य (का)"]),
            ("4.28", "jñāna", 0, ["of knowledge", "ज्ञान (को)", "ज्ञान (का)"]),
            ("4.28", "apare", 0, ["others", "अरू (गर्छन्)", "अन्य लोग (करते हैं)"]),
            ("4.28", "vratāḥ", 0, ["of vows", "व्रत (का)", "व्रत (के)"]),
            ("4.29", "prāṇam", 0, ["the up-breath", "प्राण (लाई)", "प्राण (को)"]),
            ("4.29", "apāna", 0, ["and down-breaths", "अपानहरू", "अपानों"]),
            ("4.29", "prāṇāyāma", 0, ["breath-control", "प्राणायाम (मा)", "प्राणायाम (में)"]),
            ("4.29", "parāyaṇāḥ", 0, ["devoted to", "तत्पर भएर", "तत्पर होकर"]),
            ("4.30", "niyata", 0, ["regulated", "संयम (राखेर)", "संयम (रखकर)"]),
            ("4.30", "prāṇeṣu", 0, ["in the vital breaths", "प्राणमै", "प्राणों में (ही)"]),
            ("4.30", "yajñavidaḥ", 0, ["knowers of sacrifice", "यज्ञका ज्ञाता (हुन्)", "यज्ञ के ज्ञाता (हैं)"]),
            ("4.30", "kṣapita", 0, ["consumed", "भस्म (हुन्छन्)", "भस्म (हो जाते हैं)"]),
            ("4.31", "yajña", 0, ["of sacrifice", "यज्ञ (को)", "यज्ञ (के)"]),
            ("4.31", "bhujaḥ", 0, ["tasting", "चाखेर", "चखकर"]),
            ("4.31", "ayajñasya", 0, ["of the non-sacrificer", "यज्ञरहितको (निम्ति)", "यज्ञ-रहित का (के लिए)"]),
            ("4.31", "anyaḥ", 0, ["the next", "परलोक", "परलोक"]),
            ("4.32", "vitatāḥ", 0, ["set forth", "बताइएका छन्", "बताए गए हैं"]),
            ("4.32", "karmajān", 0, ["born of action", "कर्मबाट जन्मेका (हुन्)", "कर्म से उत्पन्न (हैं)"]),
            ("4.32", "viddhi", 0, ["know", "जान", "जान"]),
            ("4.32", "vimokṣyase", 0, ["released", "तिमी मुक्त हुनेछौ", "मुक्त हो जाएगा"]),
            ("4.33", "śreyān", 0, ["better", "श्रेष्ठ (छ)", "श्रेष्ठ (है)"]),
            ("4.33", "yajñāt", 0, ["sacrifice", "यज्ञ (भन्दा)", "यज्ञ (से)"]),
            # Phase 2 (2027-01-02): the literal has ज्ञानमा नै; मै would
            # incorrectly supply a first-person helper. Witnesses are recorded
            # in source/verifications.json for this verse.
            ("4.33", "jñāne", 0, ["in knowledge", "ज्ञानमा (नै)", "ज्ञान में (ही)"]),
            ("4.34", "tat", 0, ["that", "त्यो तत्त्वज्ञान (लाई)", "वह"]),
            ("4.34", "praṇipātena", 0, ["by prostration", "प्रणिपात (द्वारा)", "प्रणिपात (से)"]),
            ("4.34", "jñānam", 0, ["knowledge", "ज्ञान (लाई)", "ज्ञान (को)"]),
            ("4.34", "jñāninaḥ", 0, ["the wise", "ज्ञानीहरू (सत्य देखेका)", "ज्ञानी (सत्य को देख चुके)"]),
            ("4.35", "yat", 0, ["which", "जुन (त्यो)", "जो"]),
            ("4.35", "pāṇḍava", 0, ["O son of Pāṇḍu", "हे पाण्डुपुत्र", "हे पाण्डुपुत्र"]),
            ("4.35", "bhūtāni", 0, ["beings", "प्राणीहरू (लाई)", "प्राणियों (को)"]),
            ("4.35", "ātmani", 0, ["in the Self", "आफूमा", "अपने में"]),
            ("4.36", "asi", 0, ["you are", "तिमी छौ", "हो"]),
            ("4.36", "jñāna", 0, ["of knowledge", "ज्ञान (रूपी)", "ज्ञान (रूप)"]),
            ("4.36", "vṛjinam", 0, ["evil", "पाप (लाई)", "पाप (को)"]),
            ("4.36", "santariṣyasi", 0, ["you will cross", "पार गर्नेछौ", "पार कर जाएगा"]),
            ("4.37", "edhāṁsi", 0, ["fuel", "इन्धनहरू (लाई)", "ईंधन (को)"]),
            ("4.37", "samiddhaḥ", 0, ["kindled", "प्रज्वलित", "प्रज्वलित"]),
            ("4.37", "jñāna", 0, ["of knowledge", "ज्ञान", "ज्ञान"]),
            ("4.37", "sarvakarmāṇi", 0, ["all actions", "सबै कर्महरू (लाई)", "सब कर्म (को)"]),
            ("4.37", "tathā", 0, ["so", "त्यसरी (नै)", "वैसे ही"]),
            ("4.38", "hi", 0, ["indeed", "नै", "ही"]),
            ("4.38", "sadṛśam", 0, ["equal", "समान", "समान"]),
            ("4.38", "kālena", 0, ["in time", "समयक्रममा", "समय से"]),
            ("4.38", "ātmani", 0, ["in the Self", "आत्मामा", "आत्मा में"]),
            ("4.39", "labhate", 0, ["gains", "प्राप्त गर्छ", "प्राप्त करता है"]),
            ("4.39", "jñānam", 0, ["knowledge", "ज्ञान (लाई)", "ज्ञान (को)"]),
            ("4.39", "saṁyatendriyaḥ", 0, ["with senses subdued", "इन्द्रिय संयत (व्यक्ति)", "इन्द्रियों को वश में किए (पुरुष)"]),
            ("4.39", "śāntim", 0, ["peace", "शान्ति (मा)", "शान्ति (को)"]),
            ("4.39", "adhigacchati", 0, ["attains", "पुग्छ", "प्राप्त होता है"]),
            ("4.40", "saṁśayātmanaḥ", 0, ["of the doubting soul", "सन्देही आत्माको (निम्ति)", "सन्देही आत्मा का (के लिए)"]),
            ("4.41", "sannyasta", 0, ["renounced", "त्यागेको", "त्याग करने वाला"]),
            ("4.41", "saṁśayam", 0, ["whose doubt", "सन्देह", "सन्देह"]),
            ("4.41", "ātmavantam", 0, ["self-possessed", "आत्मस्थ (व्यक्तिलाई)", "आत्मस्थ (पुरुष को)"]),
            ("4.41", "nibadhnanti", 0, ["bind", "बाँध्छन्", "बाँधते हैं"]),
            ("4.42", "hṛtstham", 0, ["dwelling in the heart", "हृदयमा रहेको", "हृदय में रहने वाला"]),
            ("4.42", "asinā", 0, ["with the sword", "तरबारले", "तलवार से"]),
            ("4.42", "yogam", 0, ["in yoga", "योग (मा)", "योग (में)"]),
            ("4.42", "ātiṣṭha", 0, ["take your stand", "स्थित होऊ", "स्थित हो"]),
        ]
        for ref, iast, occurrence, expected in cases:
            with self.subTest(verse=ref, iast=iast, occurrence=occurrence):
                self.assertEqual(gloss(ref, iast, occurrence), expected)

    def test_rows_that_required_no_provisional_rewrite_remain_unchanged(self):
        # These rows were checked during the pass but deliberately retained:
        # the provisional parenthetical forms changed their grammatical relation.
        # Reader review 2026-12-29 supersedes the 4.29 prāṇa retention: in the
        # prāṇa-apāna pair the literal marks the genitive once (on apāna), so
        # prāṇa is curtailed bare under the pair rule.
        cases = [
            ("4.29", "prāṇa", 0, ["of the breaths", "प्राण", "प्राणों"]),
            ("4.29", "gatī", 0, ["the courses", "गतिहरू", "गतियाँ"]),
            # Owner bracket pass 2026-12-31 supersedes the retention for
            # 4.31/4.37 below: the literals mark the row (ब्रह्ममा / ब्रह्म को;
            # आगोले), so the bracketed forms are the retained ones now.
            ("4.31", "brahma", 0, ["Brahman", "ब्रह्म (मा)", "ब्रह्म (को)"]),
            ("4.35", "drakṣyasi", 0, ["you will see", "देख्नेछौ", "देखोगे"]),
            ("4.37", "agniḥ", 0, ["fire", "आगो (ले)", "अग्नि"]),
            ("4.37", "agniḥ", 1, ["the fire", "अग्नि", "अग्नि"]),
        ]
        for ref, iast, occurrence, expected in cases:
            with self.subTest(verse=ref, iast=iast, occurrence=occurrence):
                self.assertEqual(gloss(ref, iast, occurrence), expected)

    def test_every_target_verse_has_trilingual_literals_and_paraphrases(self):
        for number in range(24, 43):
            verse = VERSES[f"4.{number:02d}"]
            with self.subTest(verse=verse["n"]):
                self.assertEqual(set(verse["lits"]), {"en", "ne", "hi"})
                self.assertEqual(set(verse["paras"]), {"en", "ne", "hi"})
                for field in ("lits", "paras"):
                    for language in ("en", "ne", "hi"):
                        self.assertTrue(verse[field][language].strip())
                        self.assertNotEqual(verse["lits"][language], verse["paras"][language])


if __name__ == "__main__":
    unittest.main()
