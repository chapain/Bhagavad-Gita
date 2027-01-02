"""Focused regressions for the 2026-12-27 Chapter 1 word-row follow-up.

This is a Chapter 1 check, not whole-book semantic certification.  The expected
rows are editorial decisions read against the Sanskrit flow and each verse's
trilingual literals; the lexical census remains a separate measured check.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = json.loads((ROOT / "source" / "ch1.json").read_text(encoding="utf-8"))
VERSES = {
    verse["n"]: verse
    for theme in CHAPTER["themes"]
    for part in theme["parts"]
    for verse in part["sutras"]
}


def rows(ref, iast=None):
    found = [
        row
        for flow in VERSES[ref]["flow"]
        for row in flow.get("words", [])
        if iast is None or row[1] == iast
    ]
    return found


def row(ref, iast):
    found = rows(ref, iast)
    if len(found) != 1:
        raise AssertionError((ref, iast, len(found)))
    return found[0]


class ChapterOneContextualGlosses(unittest.TestCase):
    def test_1_01_subject_rows_show_the_verb_connection(self):
        # One agent marking per coupled subject (reader review 2026-12-29,
        # ch1 ledger Addendum 2 + the ch1/2/4 joined-gloss audit): the literal
        # marks the pair once (तिनीहरूले/उन्होंने); only the head pāṇḍavāḥ row
        # carries it, following the 1.03 apposition rule.
        self.assertEqual(row("1.01", "māmakāḥ")[2:], [
            "my people", "मेरा मानिसहरू", "मेरे लोग",
        ])
        # Owner, 2026-12-31: the head row carries the agent bracket —
        # छोराहरू (ले) / पुत्रों (ने) — even though the literals place the
        # marker on the pronoun (तिनीहरूले/उन्होंने). The 2026-12-30
        # case-marker pass dropped it as "bare"; restored as missed.
        self.assertEqual(row("1.01", "pāṇḍavāḥ")[2:], [
            "the sons of Pāṇḍu", "पाण्डुका छोराहरू (ले)", "पांडु के पुत्रों (ने)",
        ])
        self.assertEqual(row("1.01", "kim")[2:], ["what", "के", "क्या"])
        self.assertEqual(row("1.01", "akurvata")[2:], [
            "did they do", "गरे", "किया",
        ])
        self.assertIn("छोराहरूले के गरे", VERSES["1.01"]["lits"]["ne"])
        self.assertIn("पुत्रों ने क्या किया", VERSES["1.01"]["lits"]["hi"])

    def test_1_01_yuyutsava_uses_number_neutral_nepali_gloss(self):
        gloss = row("1.01", "yuyutsavaḥ")
        self.assertEqual(gloss[2], "eager for battle")
        self.assertEqual(gloss[3], "युद्धका लागि उत्सुक")

    def test_1_02_agent_marker_connects_duryodhana_and_raja(self):
        # The named subject carries the localized agent marker; rājā remains
        # a separate, bare appositive so the rows can be connected as a sentence.
        self.assertEqual(row("1.02", "duryodhanaḥ")[2:], [
            "Duryodhana", "दुर्योधन (ले)", "दुर्योधन (ने)",
        ])
        self.assertEqual(row("1.02", "rājā")[2:], [
            "the king", "राजा", "राजा",
        ])
        self.assertIn("Duryodhana went to his teacher", VERSES["1.02"]["paras"]["en"])
        self.assertIn("दुर्योधन", VERSES["1.02"]["paras"]["ne"])
        self.assertIn("दुर्योधन", VERSES["1.02"]["paras"]["hi"])

    def test_1_03_compound_case_markers_are_visible(self):
        # The explicit correction uses (का) in both localized glosses; the
        # earlier assistant-inferred Hindi (के) is not retained.
        self.assertEqual(row("1.03", "pāṇḍu")[2:], [
            "of Pāṇḍu", "पाण्डु (का)", "पांडु (का)",
        ])
        self.assertEqual(row("1.03", "drupada")[2:], [
            "of Drupada", "द्रुपद (का)", "द्रुपद (का)",
        ])
        self.assertEqual(row("1.03", "vyūḍhām")[2:], [
            "arrayed", "सजाएको", "सजाई हुई",
        ])
        # Owner, 2026-12-31: the agent marker belongs where the literals put
        # it — on द्रुपदपुत्र (putreṇa), not on शिष्य. Both literals read
        # "विद्वान् शिष्य द्रुपदपुत्रले सजाएको" / "विद्वान् शिष्य द्रुपदपुत्र ने
        # सजाई हुई", so śiṣyeṇa is bare and putreṇa carries ले / (ने).
        # The 2026-12-29 note called śiṣya the head of the agent phrase and
        # marked it there; it is the apposition — Dhṛṣṭadyumna is the agent.
        self.assertEqual(row("1.03", "putreṇa")[2:], [
            "by the son", "पुत्रले", "पुत्र (ने)",
        ])
        self.assertEqual(row("1.03", "śiṣyeṇa")[2:], [
            "disciple", "शिष्य", "शिष्य",
        ])
        self.assertIn("पाण्डुपुत्रहरूको", VERSES["1.03"]["lits"]["ne"])
        self.assertIn("द्रुपदपुत्रले", VERSES["1.03"]["lits"]["ne"])
        self.assertIn("द्रुपदपुत्र ने", VERSES["1.03"]["lits"]["hi"])

    def test_1_11_direct_command_matches_the_addressee_and_literals(self):
        self.assertEqual(row("1.11", "abhirakṣantu")[2:], [
            "protect", "रक्षा गर्नुहोस्", "रक्षा करें",
        ])
        self.assertIn("all of you protect Bhīṣma alone",
                      VERSES["1.11"]["lits"]["en"])
        self.assertIn("रक्षा गर्नुहोस्", VERSES["1.11"]["lits"]["ne"])
        self.assertIn("रक्षा करें", VERSES["1.11"]["lits"]["hi"])
        # The third-person Sanskrit imperative form is not a licence to change
        # the direct second-person address expressed by bhavantaḥ sarve.
        self.assertEqual(row("1.11", "bhavantaḥ")[2:],
                         ["you all", "तपाईंहरू", "आप सब"])
        self.assertEqual(row("1.11", "sarve")[3:], ["सबै (ले)", "सब"])

    def test_1_21_and_1_28_speaker_rows_keep_the_hindi_agent_marker(self):
        for ref, expected in (("1.21", ["Arjuna", "उनले", "उन्होंने"]),
                              ("1.28", ["Arjuna", "अर्जुनले", "अर्जुन ने"])):
            with self.subTest(verse=ref):
                self.assertEqual(row(ref, "arjuna")[2:], expected)
        self.assertIn("अर्जुन ने कृष्ण से कहा", VERSES["1.21"]["paras"]["hi"])
        self.assertIn("अर्जुन ने कहा", VERSES["1.28"]["lits"]["hi"])

    def test_remaining_ch1_connectors_follow_the_literal_and_bracket_rule(self):
        self.assertEqual(row("1.26", "pārthaḥ")[2:], [
            "Arjuna", "अर्जुन (ले)", "अर्जुन (ने)",
        ])
        self.assertEqual(row("1.40", "dharme")[2:], [
            "when dharma", "धर्म", "धर्म",
        ])
        self.assertEqual(row("1.40", "kulam")[2:], [
            "the family", "कुल (लाई)", "कुल (के)",
        ])
        self.assertEqual(row("1.41", "kula")[2:], [
            "of the family", "कुल (का)", "कुल (की)",
        ])
        # rājya + sukha + lobhena merged into the compound rājyasukhalobhena.
        self.assertEqual(row("1.45", "rājyasukhalobhena")[2:], [
            "by greed for kingdom and pleasure", "राज्य-सुखको लोभले", "राज्य-सुख के लोभ से",
        ])
        self.assertIn("अधर्मले सम्पूर्ण कुललाई दबाउँछ", VERSES["1.40"]["lits"]["ne"])
        self.assertIn("अधर्म पूरे कुल को दबा लेता है", VERSES["1.40"]["lits"]["hi"])
        self.assertIn("राज्य र सुखको लोभले", VERSES["1.45"]["lits"]["ne"])
        self.assertIn("राज्य और सुख के लोभ से", VERSES["1.45"]["lits"]["hi"])

    def test_unmarked_subjects_and_existing_pronoun_pins_are_not_normalized(self):
        # 1.27's saḥ is the subject of the absolutive samīkṣya; 1.47's
        # arjunaḥ is the subject of upāviśat (“sat down”). Neither literal
        # supplies an agent marker, so adding ले/ने would change the grammar.
        self.assertEqual(row("1.27", "saḥ")[2:], ["he", "ऊ", "वह"])
        self.assertEqual(row("1.47", "arjunaḥ")[2:], ["Arjuna", "अर्जुन", "अर्जुन"])
        # These localized agent forms are existing contextual pins. In
        # particular, they are not rewritten merely to make them look bracketed.
        self.assertEqual(row("1.37", "vayam")[2:], ["we", "हामीले", "हमें"])
        self.assertEqual(row("1.45", "vayam")[2:], ["we", "हामीले", "हमने"])

    def test_1_35_concession_stays_on_the_separate_api_rows(self):
        self.assertEqual(row("1.35", "ghnataḥ")[2:], [
            "while killing", "मारून्", "मारें",
        ])
        api_rows = rows("1.35", "api")
        self.assertEqual(len(api_rows), 2)
        for api_row in api_rows:
            self.assertEqual(api_row[2:], ["even", "पनि", "भी"])
        self.assertIn("even if they kill me", VERSES["1.35"]["lits"]["en"])
        self.assertIn("चाहे तिनीहरूले मलाई मारून्", VERSES["1.35"]["lits"]["ne"])
        self.assertIn("चाहे वे मुझे ही मारें", VERSES["1.35"]["lits"]["hi"])

    def test_1_36_ashrayet_matches_the_localized_literals(self):
        self.assertEqual(row("1.36", "āśrayet")[2:], [
            "would take hold of", "लाग्नेछ", "लगेगा",
        ])
        self.assertIn("Sin alone would take hold of us",
                      VERSES["1.36"]["lits"]["en"])
        self.assertIn("पाप नै हामीलाई लाग्नेछ", VERSES["1.36"]["lits"]["ne"])
        self.assertIn("पाप ही हमें लगेगा", VERSES["1.36"]["lits"]["hi"])

    def test_archived_1_32_nepali_instrumental_forms_remain_preserved(self):
        # Spell out the three archived forms explicitly: this is an editorial
        # pin, not a licence to normalize them to the literal's other wording.
        for iast, nepali, hindi in (
            ("rājyena", "राज्यले", "राज्य से"),
            ("bhogaiḥ", "भोगहरूले", "भोगों से"),
            ("jīvitena", "जीवनले", "जीवन से"),
        ):
            with self.subTest(iast=iast):
                self.assertEqual(row("1.32", iast)[3:], [nepali, hindi])


if __name__ == "__main__":
    unittest.main()
