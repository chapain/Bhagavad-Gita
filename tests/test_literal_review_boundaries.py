"""Regression checks for reviewed literal boundaries and approved 2026 corrections."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verses():
    result = {}
    for chapter in range(1, 19):
        data = json.loads((ROOT / 'source' / f'ch{chapter}.json').read_text())
        for theme in data['themes']:
            for part in theme['parts']:
                for verse in part['sutras']:
                    result[verse['n']] = verse
    return result


class LiteralReviewBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verses = verses()

    def test_sorrow_union_and_knowing_belong_to_6_23(self):
        for lang, know, disconnection in (
            ('en', 'Know', 'disconnection'),
            ('ne', 'जान्नुपर्छ', 'विच्छेद'),
            ('hi', 'जानना चाहिए', 'विच्छेद'),
        ):
            with self.subTest(lang=lang):
                self.assertNotIn(disconnection, self.verses['6.22']['lits'][lang])
                self.assertIn(disconnection, self.verses['6.23']['lits'][lang])
                self.assertIn(know, self.verses['6.23']['lits'][lang])

    def test_entry_into_mouths_belongs_to_11_27(self):
        # प्रमुख contains मुख as a substring, but is not the word for mouths.
        for lang, mouth in (('en', 'mouth'), ('ne', 'मुखहरूमा'), ('hi', 'मुखों में')):
            with self.subTest(lang=lang):
                self.assertNotIn(mouth, self.verses['11.26']['lits'][lang])
                self.assertIn(mouth, self.verses['11.27']['lits'][lang])

    def test_knowledge_pointer_in_4_34(self):
        self.assertIn('त्यो तत्त्वज्ञानलाई', self.verses['4.34']['lits']['ne'])
        self.assertIn('उस तत्त्व-ज्ञान को', self.verses['4.34']['lits']['hi'])

    def test_only_pronoun_referent_parentheticals_remain(self):
        found = [(v['n'], lang) for v in self.verses.values()
                 for lang, text in v['lits'].items() if '(' in text or ')' in text]
        self.assertEqual(found, [('3.42', 'en'), ('3.42', 'ne'), ('3.42', 'hi')])
        for lang, marker in (('en', '(the Self)'), ('ne', '(आत्मा)'), ('hi', '(आत्मा)')):
            self.assertIn(marker, self.verses['3.42']['lits'][lang])
        self.assertIn('साङ्ख्य', self.verses['18.13']['lits']['ne'])
        self.assertIn('सांख्य', self.verses['18.13']['lits']['hi'])

    def test_both_3_02_iva_rows_are_comparisons(self):
        rows = [r for f in self.verses['3.02']['flow'] for r in f['words'] if r[0] == 'इव']
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][2:], ['as if', 'झैँ', 'के समान'])
        self.assertEqual(rows[0][3:], ['झैँ', 'के समान'])

    def test_2_58_nepali_uses_natural_withdrawing_image(self):
        text = self.verses['2.58']['lits']['ne']
        self.assertIn('अङ्गहरू चारैतिरबाट भित्र समेट्छ', text)
        self.assertIn('इन्द्रिय-विषयहरूबाट फर्काउँछ', text)
        self.assertIn('बुद्धि दृढ रूपमा स्थापित हुन्छ', text)
        self.assertNotIn('सङ्कोच गर्छ', text)

    def test_1_19_nepali_keeps_tumultuous_past_verb(self):
        text = self.verses['1.19']['lits']['ne']
        self.assertIn('कोलाहलपूर्ण', text)
        self.assertIn('हृदय चिरिदियो', text)
        self.assertNotIn('भयानक घोष', text)

    def test_2_70_nepali_does_not_add_all_directions(self):
        text = self.verses['2.70']['lits']['ne']
        self.assertIn('भरिइरहेको', text)
        self.assertNotIn('चारैतिरबाट', text)

    def test_4_02_royal_sages_carry_the_agent_marker(self):
        verse = self.verses['4.02']
        rows = {r[1]: r[2:] for f in verse['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['rājarṣayaḥ'], ['the royal sages', 'राजर्षिहरूले', 'राजर्षियों ने'])
        self.assertIn('राजर्षिहरूले जाने', verse['lits']['ne'])
        self.assertIn('राजर्षियों ने इसे जाना', verse['lits']['hi'])

    def test_4_06_manifest_wording_across_languages(self):
        verse = self.verses['4.06']
        self.assertIn('manifest myself', verse['lits']['en'])
        self.assertIn('म प्रकट हुन्छु', verse['lits']['ne'])
        self.assertIn('मैं प्रकट होता हूँ', verse['lits']['hi'])
        self.assertIn('brought my own prakṛti under control', verse['lits']['en'])
        self.assertIn('प्रकृतिलाई वशमा राखेर', verse['lits']['ne'])
        self.assertIn('प्रकृति को वश में करके', verse['lits']['hi'])
        row = next(r for f in verse['flow'] for r in f['words'] if r[0] == 'सम्भवामि')
        self.assertEqual(row[2:], ['I manifest, appear', 'म प्रकट हुन्छु', 'मैं प्रकट होता हूँ'])

    def test_4_38_reflexive_and_time_meanings(self):
        self.assertIn('by himself', self.verses['4.38']['lits']['en'])
        self.assertIn('समय के साथ', self.verses['4.38']['lits']['hi'])

    def test_4_41_uses_atmastha_not_self_control(self):
        self.assertIn('आत्मस्थ व्यक्तिलाई', self.verses['4.41']['lits']['ne'])
        self.assertIn('आत्मस्थ पुरुष को', self.verses['4.41']['lits']['hi'])
        self.assertIn('आत्मस्थ', next(r for f in self.verses['4.41']['flow'] for r in f['words'] if r[0] == 'आत्मवन्तम्')[3:5])
        self.assertIn('self-possessed', self.verses['4.41']['lits']['en'])

    def test_6_18_means_well_restrained(self):
        self.assertIn('well-restrained mind', self.verses['6.18']['lits']['en'])
        self.assertIn('राम्ररी संयमित मन', self.verses['6.18']['lits']['ne'])
        self.assertIn('भली-भाँति संयमित मन', self.verses['6.18']['lits']['hi'])

    def test_6_28_means_contact_with_brahman(self):
        self.assertIn('contact with Brahman', self.verses['6.28']['lits']['en'])
        self.assertIn('ब्रह्मसँगको सम्पर्क', self.verses['6.28']['lits']['ne'])
        self.assertIn('ब्रह्म के स्पर्श', self.verses['6.28']['lits']['hi'])
        for lang in ('en', 'ne', 'hi'):
            self.assertNotIn('union', self.verses['6.28']['lits'][lang].lower())


if __name__ == '__main__':
    unittest.main()
