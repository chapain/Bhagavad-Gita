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
        self.assertEqual(rows[1][2:], ['as if', 'मानौँ', 'मानो'])
        self.assertEqual(rows[0][3:], ['मानौँ', 'मानो'])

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
        self.assertEqual(rows['rājarṣayaḥ'], ['the royal sages', 'राजर्षिहरू (ले)', 'राजर्षियों (ने)'])
        self.assertIn('राजर्षिहरूले जाने', verse['lits']['ne'])
        self.assertIn('राजर्षियों ने जाना', verse['lits']['hi'])

    def test_reported_speech_agents_keep_both_language_markers(self):
        import re
        labels = ('धृतराष्ट्र', 'संजय', 'श्री\s*भगवान्', 'अर्जुन')
        for verse in self.verses.values():
            for match in re.finditer(r'(' + '|'.join(labels) + r')\s+ने कहा', verse['lits']['hi']):
                speaker = ''.join(match.group(1).split())
                rows = [r for f in verse['flow'] for r in f.get('words', [])]
                matches = []
                for row in rows:
                    gloss = ''.join(re.sub(r'\s*\([^)]*\)', '', row[4]).split())
                    if gloss.endswith('ने'):
                        gloss = gloss[:-2]
                    if gloss == speaker:
                        matches.append(row)
                self.assertEqual(len(matches), 1, (verse['n'], speaker))
                self.assertTrue(matches[0][3].endswith(('ले', '(ले)')), (verse['n'], matches[0]))
                self.assertTrue(matches[0][4].endswith(('ने', '(ने)')), (verse['n'], matches[0]))

    def test_reviewed_past_agent_glosses_follow_their_literals(self):
        expected = {
            # Duryodhana carries the bracketed agent marker; rājā remains a bare appositive.
            '1.02': {'duryodhanaḥ': ('दुर्योधन (ले)', 'दुर्योधन (ने)')},
            '1.14': {'pāṇḍavaḥ': ('पाण्डुपुत्र (ले)', 'पांडु-पुत्र (ने)')},
            '1.15': {
                'hṛṣīkeśaḥ': ('हृषीकेश (ले)', 'हृषीकेश (ने)'),
                'dhanañjayaḥ': ('धनञ्जय (ले)', 'धनंजय (ने)'),
                'vṛkodaraḥ': ('भीम (ले)', 'भीम (ने)'),
            },
            '1.16': {
                'yudhiṣṭhiraḥ': ('युधिष्ठिर (ले)', 'युधिष्ठिर (ने)'),
                'sahadevaḥ': ('सहदेव (ले)', 'सहदेव (ने)'),
            },
            '1.19': {'ghoṣaḥ': ('घोष (ले)', 'कोलाहल (ने)')},
            '1.37': {'vayam': ('हामीले', 'हमें')},
            '1.24': {'hṛṣīkeśaḥ': ('हृषीकेश (ले)', 'हृषीकेश (ने)')},
            '1.45': {'vayam': ('हामीले', 'हमने')},
            '2.01': {'madhusūdanaḥ': ('मधुसूदनले', 'मधुसूदन ने')},
            '2.10': {'hṛṣīkeśaḥ': ('हृषीकेशले', 'हृषीकेश ने')},
            '3.20': {'janakādayaḥ': ('जनक आदि (ले)', 'जनक आदि (ने)')},
            '4.04': {'tvam': ('तपाईंले', 'आपने')},
            '11.03': {'tvam': ('तपाईंले', 'आपने')},
            '11.09': {'hariḥ': ('हरि (ले)', 'हरि (ने)')},
            '11.14': {'dhanañjayaḥ': ('धनञ्जय (ले)', 'धनंजय (ने)')},
            '11.50': {
                'vāsudevaḥ': ('वासुदेव (ले)', 'वासुदेव (ने)'),
                'mahātmā': ('महात्मा (ले)', 'महात्मा (ने)'),
            },
            '18.74': {'aham': ('मैले', 'मैंने')},
        }
        for verse_id, forms in expected.items():
            rows = {r[1]: r for f in self.verses[verse_id]['flow'] for r in f.get('words', [])}
            for form, (ne, hi) in forms.items():
                with self.subTest(verse=verse_id, form=form):
                    self.assertEqual(rows[form][3], ne)
                    self.assertEqual(rows[form][4], hi)

    def test_context_reviewed_nepali_case_markers_are_pinned(self):
        reviewed = {
            '1.11': {'sarve': 1}, '1.37': {'vayam': 1}, '1.38': {'lobhopahatacetasaḥ': 1},
            '1.40': {'adharmaḥ': 1}, '1.42': {'saṅkaraḥ': 1}, '1.47': {'śoka': 1},
            '2.07': {'doṣa': 1}, '2.21': {'puruṣaḥ': 1}, '2.22': {'naraḥ': 1},
            '2.26': {'tvam': 1}, '2.27': {'tvam': 1}, '2.29': {'anyaḥ': 2},
            '2.30': {'tvam': 1}, '2.33': {'tvam': 1}, '2.34': {'bhūtāni': 1},
            '2.35': {'mahārathāḥ': 1}, '2.36': {'ahitāḥ': 1}, '2.42': {'avipaścitaḥ': 1},
            '2.43': {'kriyā': 1}, '2.51': {'manīṣiṇaḥ': 1}, '2.58': {'kūrmaḥ': 1},
            '2.60': {'indriyāṇi': 1}, '2.67': {'manaḥ': 1}, '2.70': {'kāmakāmī': 1},
            '3.09': {'karma': 1}, '3.11': {'devāḥ': 1}, '3.12': {'devāḥ': 1, 'yajña': 1},
            '3.21': {'janaḥ': 1}, '3.25': {'vidvān': 1}, '3.26': {'vidvān': 1},
            '3.29': {'guṇa': 1}, '3.35': {'dharmaḥ': 1},
            '4.10': {'bahavaḥ': 1}, '4.26': {'anye': 2}, '4.27': {'jñāna': 1},
            '4.30': {'yajña': 1}, '4.34': {'tattvadarśinaḥ': 1}, '4.41': {'jñāna': 1},
            '5.04': {'paṇḍitāḥ': 1}, '5.08': {'tattvavit': 1}, '5.11': {'yoginaḥ': 1},
            '5.16': {'jñānam': 1}, '5.17': {'jñāna': 1}, '5.18': {'paṇḍitāḥ': 1},
            '5.24': {'yogī': 1}, '5.25': {'ṛṣayaḥ': 1}, '6.10': {'yogī': 1},
            '6.15': {'yogī': 1}, '6.28': {'yogī': 1}, '7.21': {'bhaktaḥ': 1},
            '7.25': {'yogamāyā': 1}, '9.09': {'karmāṇi': 1}, '9.10': {'prakṛtiḥ': 1},
            '9.24': {'te': 1}, '10.02': {'maharṣayaḥ': 1}, '10.13': {'ṛṣayaḥ': 1},
            '10.14': {'dānavāḥ': 1}, '10.15': {'svayam': 1}, '11.20': {'ekena': 1},
            '11.44': {'pitā': 1, 'sakhā': 1, 'priyaḥ': 1}, '11.49': {'prītamanāḥ': 1},
            '11.52': {'devāḥ': 1}, '13.21': {'puruṣaḥ': 1}, '13.33': {'raviḥ': 1, 'kṣetrī': 1},
            '14.05': {'guṇāḥ': 1}, '14.09': {'sattvam': 1, 'rajaḥ': 1, 'tamaḥ': 1},
            '14.14': {'dehabhṛt': 1}, '14.19': {'draṣṭā': 1}, '14.20': {'dehī': 1},
            '14.23': {'guṇāḥ': 1}, '15.06': {'pāvakaḥ': 1}, '15.07': {'aṁśaḥ': 1},
            '15.08': {'īśvaraḥ': 1}, '15.10': {'vimūḍhāḥ': 1, 'jñānacakṣuṣaḥ': 1},
            '15.11': {'yoginaḥ': 1}, '16.05': {'sampat': 1, 'āsurī': 1, 'sampadam': 0},
            '16.07': {'āsurāḥ': 1}, '16.10': {'mada': 1}, '16.18': {'krodham': 1},
            '16.22': {'naraḥ': 1}, '16.24': {'śāstram': 1}, '18.10': {'tyāgī': 1},
            '18.15': {'naraḥ': 1}, '18.16': {'sati': 1}, '18.45': {'naraḥ': 1},
            '18.46': {'mānavaḥ': 1}, '18.59': {'ahaṅkāram': 1, 'prakṛtiḥ': 1},
            '18.75': {'svayam': 1},
        }
        for verse_id, forms in reviewed.items():
            rows = [r for f in self.verses[verse_id]['flow'] for r in f.get('words', [])]
            for form, expected_marked in forms.items():
                matches = [r for r in rows if r[1] == form]
                with self.subTest(verse=verse_id, form=form):
                    self.assertEqual(sum('ले' in r[3] for r in matches), expected_marked)

    def test_4_26_some_and_others_are_distinguished_in_the_glosses(self):
        rows = [r for f in self.verses['4.26']['flow'] for r in f.get('words', []) if r[1] == 'anye']
        self.assertEqual([r[2:] for r in rows], [
            ['some', 'केही (ले)', 'कुछ (लोग)'],
            ['others', 'अरू (ले)', 'अन्य'],
        ])

    def test_6_08_realization_gloss_uses_the_literal_locative(self):
        row = next(r for f in self.verses['6.08']['flow'] for r in f.get('words', []) if r[1] == 'vijñāna')
        self.assertEqual(row[2:], ['and realization', 'साक्षात्कार (मा)', 'साक्षात्कार (में)'])

    def test_6_09_and_6_43_witness_adjudication(self):
        # 6.09: the locative rows and the coordinated list/predicate construction
        # are compatible; do not turn the scanner's bare-stem lead into an edit.
        rows09 = {r[1]: r for f in self.verses['6.09']['flow']
                  for r in f.get('words', [])}
        self.assertEqual(rows09['pāpeṣu'][2:], [
            'among sinners', 'पापीहरूमा', 'पापी (में)'])
        self.assertEqual(rows09['samabuddhiḥ'][2:], [
            'the same toward (of equal mind)', 'सबैप्रति समान', 'सबके प्रति समान'])
        self.assertIn('सबैप्रति समान', self.verses['6.09']['lits']['ne'])
        self.assertIn('सबके प्रति समान', self.verses['6.09']['lits']['hi'])

        # 6.43: follow Śaṅkara/Besant for buddhi-saṃyoga and the address,
        # while retaining the established pinned word rows.
        v43 = self.verses['6.43']
        self.assertEqual(v43['lits']['en'],
            'There he regains the connection with the intellect belonging to his former body, '
            'O joy of the Kurus, and from there he strives again for perfection.')
        self.assertIn('पूर्वशरीरको बुद्धिसँगको सम्बन्ध', v43['lits']['ne'])
        self.assertIn('पूर्व-शरीर की बुद्धि से जुड़ाव को', v43['lits']['hi'])
        rows43 = {r[1]: r for f in v43['flow'] for r in f.get('words', [])}
        self.assertEqual(rows43['buddhisaṁyogam'][2:], [
            'connection with the intellect', 'बुद्धिसँगको सम्बन्ध', 'बुद्धि से जुड़ाव'])
        self.assertEqual(rows43['kurunandana'][2], 'O joy of the Kurus')

    def test_16_05_second_endowment_is_not_the_ergative_subject(self):
        row = next(r for f in self.verses['16.05']['flow'] for r in f.get('words', []) if r[1] == 'sampadam')
        self.assertEqual(row[2:], ['the endowment', 'सम्पत्ति', 'सम्पदा'])
        self.assertIn('दैवी सम्पत्ति लिएर जन्मेका', self.verses['16.05']['lits']['ne'])

    def test_17_03_faith_compound_matches_its_literal(self):
        row = next(r for f in self.verses['17.03']['flow'] for r in f.get('words', []) if r[1] == 'śraddhāmayaḥ')
        self.assertEqual(row[2:], ['made of faith', 'श्रद्धाले बनेको', 'श्रद्धा से बना'])

    def test_1_02_teacher_gloss_matches_the_approach_phrase(self):
        rows = {r[1]: r for f in self.verses['1.02']['flow'] for r in f.get('words', [])}
        # Rows now sum to the literals word for word: NE गुरुकहाँ + पुगेर,
        # Hindi गुरु (के पास) with पहुँचे.
        self.assertEqual(rows['ācāryam'][2:], ['the teacher', 'गुरुकहाँ', 'गुरु (के पास)'])
        self.assertEqual(rows['pāṇḍava'][2:], ['of the Pāṇḍavas', 'पाण्डव', 'पांडव'])
        self.assertIn('गुरुकहाँ पुगे', self.verses['1.02']['lits']['ne'])
        self.assertIn('गुरु के पास पहुँचे', self.verses['1.02']['lits']['hi'])

    def test_1_03_instrumental_agents_match_both_literals(self):
        rows = {r[1]: r for f in self.verses['1.03']['flow'] for r in f.get('words', [])}
        # Owner, 2026-12-31: the agent marker sits on द्रुपदपुत्र in both
        # literals, so putreṇa carries it and śiṣyeṇa is bare.
        self.assertEqual(rows['putreṇa'][2:], ['by the son', 'पुत्रले', 'पुत्र (ने)'])
        self.assertEqual(rows['śiṣyeṇa'][2:], ['disciple', 'शिष्य', 'शिष्य'])
        self.assertIn('पुत्रले सजाएको', self.verses['1.03']['lits']['ne'])
        self.assertIn('शिष्य द्रुपदपुत्रले सजाएको', self.verses['1.03']['lits']['ne'])
        self.assertIn('पुत्र', self.verses['1.03']['lits']['hi'])
        self.assertIn('शिष्य द्रुपदपुत्र ने सजाई हुई', self.verses['1.03']['lits']['hi'])

    def test_1_19_patronymic_names_the_sons_in_all_languages(self):
        row = next(r for f in self.verses['1.19']['flow'] for r in f.get('words', []) if r[1] == 'dhārtarāṣṭrāṇām')
        self.assertEqual(row[2:], ['of the sons of Dhṛtarāṣṭra', 'धृतराष्ट्रका छोराहरूको', 'धृतराष्ट्र के पुत्रों का'])
        self.assertIn('धृतराष्ट्रका छोराहरूको हृदय', self.verses['1.19']['lits']['ne'])

    def test_1_22_mayā_and_kaiḥ_saha_match_each_language_clause(self):
        rows = {r[1]: r for f in self.verses['1.22']['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['mayā'][2:], ['I', 'मैले', 'मुझे'])
        self.assertEqual(rows['kaiḥ'][2:], ['whom', 'कस', 'किस'])
        self.assertEqual(rows['saha'][2:], ['with', 'सँग', 'से'])
        self.assertIn('मैले कससँग लड्नुपर्छ', self.verses['1.22']['lits']['ne'])
        self.assertIn('मुझे किससे लड़ना है', self.verses['1.22']['lits']['hi'])

    def test_1_22_yoddhavyam_does_not_add_a_weaker_should(self):
        rows = {r[1]: r for f in self.verses['1.22']['flow'] for r in f.get('words', [])}
        # Phase 2 (2027-01-02): the gerundive and Besant's "must strive"
        # support obligation.  The literal's लड़ना है already carries it;
        # the removed (चाहिए) would introduce a weaker modal.
        self.assertEqual(rows['yoddhavyam'][2:],
                         ['to be fought', 'लड्नुपर्छ', 'लड़ना है'])

    def test_1_23_dhartarashtra_patronymic_in_nepali(self):
        row = next(r for f in self.verses['1.23']['flow'] for r in f.get('words', []) if r[1] == 'dhārtarāṣṭrasya')
        self.assertEqual(row[2:], ['of the son of Dhṛtarāṣṭra', 'धृतराष्ट्रका छोराको', 'धृतराष्ट्र के पुत्र का'])

    def test_1_29_possessive_agrees_with_plural_limbs(self):
        row = next(r for f in self.verses['1.29']['flow'] for r in f.get('words', []) if r[1] == 'mama')
        self.assertEqual(row[2:], ['my', 'मेरा', 'मेरे'])
        self.assertIn('मेरा अङ्गहरू', self.verses['1.29']['lits']['ne'])

    def test_1_40_locative_clause_is_read_as_the_literals_do(self):
        verses = [r for f in self.verses['1.40']['flow'] for r in f.get('words', [])]
        # kulakṣaye (kula + kṣaye) is a single compound row, not split.
        kulakṣaye = next(r for r in verses if r[1] == 'kulakṣaye')
        self.assertEqual(kulakṣaye[2:], ['when the family is destroyed', 'कुलविनाशमा', 'कुल के नाश में'])
        kulam = next(r for r in verses if r[1] == 'kulam')
        self.assertEqual(kulam[2:], ['the family', 'कुल (लाई)', 'कुल (के)'])

    def test_1_42_people_led_to_hell_take_their_contextual_case(self):
        rows = {r[1]: r for f in self.verses['1.42']['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['ghnānām'][2:], ['destroyers', 'घातीहरू (लाई)', 'घातियों (को)'])
        self.assertEqual(rows['kulasya'][2:], ['the family', 'कुल (लाई)', 'कुल (को)'])
        self.assertEqual(rows['narakāya'][2:], ['to hell', 'नरकतर्फ', 'नरक की ओर'])
        self.assertIn('कुलघातीहरूलाई र कुललाई नै नरकतर्फ', self.verses['1.42']['lits']['ne'])
        self.assertIn('कुलघातियों को और कुल को ही नरक की ओर', self.verses['1.42']['lits']['hi'])

    def test_1_43_instrumental_cause_uses_bata_not_ergative_le(self):
        row = next(r for f in self.verses['1.43']['flow'] for r in f.get('words', []) if r[1] == 'doṣaiḥ')
        self.assertEqual(row[2:], ['by the faults', 'दोषहरूबाट', 'दोषों से'])
        self.assertIn('दोषहरूबाट', self.verses['1.43']['lits']['ne'])

    def test_2_05_motive_phrase_has_one_postposition(self):
        rows = {r[1]: r for f in self.verses['2.05']['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['artha'][2:], ['for wealth', 'धन', 'धन'])
        self.assertEqual(rows['kāmān'][2:], ['and desires', 'र कामनाका निम्ति', 'और कामनाओं के लिए'])
        self.assertIn('धन र कामनाका निम्ति', self.verses['2.05']['lits']['ne'])
        self.assertIn('धन और कामनाओं के लिए', self.verses['2.05']['lits']['hi'])

    def test_2_06_standing_phrase_matches_the_literals(self):
        row = next(r for f in self.verses['2.06']['flow'] for r in f.get('words', []) if r[1] == 'avasthitāḥ')
        self.assertEqual(row[2:], ['standing', 'उभिएका', 'खड़े'])

    def test_2_08_my_senses_drying_up_are_one_phrase(self):
        rows = {r[1]: r for f in self.verses['2.08']['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['mama'][2:], ['my', 'मेरा', 'मेरी'])
        self.assertEqual(rows['indriyāṇām'][2:], ['senses', 'इन्द्रियहरू', 'इन्द्रियों (को)'])
        self.assertEqual(rows['ādhipatyam'][2:], ['sovereignty', 'प्रभुत्व', 'प्रभुत्व'])
        self.assertIn('मेरा इन्द्रियहरू सुकाउने', self.verses['2.08']['lits']['ne'])
        self.assertIn('मेरी इन्द्रियों को सुखाने', self.verses['2.08']['lits']['hi'])

    def test_3_02_demonstrative_matches_one_thing(self):
        row = next(r for f in self.verses['3.02']['flow'] for r in f.get('words', []) if r[1] == 'tat')
        self.assertEqual(row[2:], ['that', 'त्यो', 'वह'])

    def test_3_06_mind_phrase_matches_literal_locative(self):
        row = next(r for f in self.verses['3.06']['flow'] for r in f.get('words', []) if r[1] == 'manasā')
        self.assertEqual(row[2:], ['in mind', 'मन (मा)', 'मन (में)'])

    def test_3_10_wish_fulfilling_cow_and_dative_form_one_phrase(self):
        rows = {r[1]: r for f in self.verses['3.10']['flow'] for r in f.get('words', [])}
        self.assertEqual(rows['vaḥ'][2:], ['for you', 'तिमीहरूका लागि', 'तुम्हारे लिए'])
        self.assertEqual(rows['iṣṭa'][2:], ['wishes', 'इच्छाहरू', 'इच्छाओं (को)'])
        self.assertEqual(rows['kāmadhuk'][2:], ['fulfilling cow', 'पूरा गर्ने कामधेनु', 'पूरा करने वाली कामधेनु'])
        self.assertIn('कामधेनु होस्', self.verses['3.10']['lits']['ne'])
        self.assertIn('इच्छापूर्ति करने वाली कामधेनु', self.verses['3.10']['lits']['hi'])

    def test_3_29_first_coordinated_member_is_bare(self):
        # The shared Nepali object marker is on अल्पज्ञहरूलाई, not on the
        # first member. Keep the established plural lexical form unchanged.
        rows = {r[1]: r for f in self.verses['3.29']['flow']
                for r in f.get('words', [])}
        self.assertEqual(rows['mandān'][2:], [
            'the dull-witted', 'मन्दबुद्धिहरू', 'मन्दबुद्धि'])
        self.assertIn('मन्दबुद्धि, अल्पज्ञहरूलाई', self.verses['3.29']['lits']['ne'])
        self.assertIn('मन्दबुद्धि अल्पज्ञों को', self.verses['3.29']['lits']['hi'])

    def test_2_52_coordinated_hearing_rows_match_the_literals(self):
        # Phase 2 (2027-01-02): Śaṅkara and Besant support indifference toward
        # both hearing classes; each row now reproduces its own literal phrase.
        rows = {r[1]: r for f in self.verses['2.52']['flow']
                for r in f.get('words', [])}
        self.assertEqual(rows['śrotavyasya'][2:], [
            'what is yet to be heard', 'सुनिन बाँकी', 'सुनने योग्य'])
        self.assertEqual(rows['śrutasya'][2:], [
            'what has been heard', 'सुनिएका', 'सुने हुए'])
        self.assertIn('what has been heard and what is yet to be heard',
                      self.verses['2.52']['lits']['en'])
        self.assertIn('सुनिएका र सुनिन बाँकी कुराहरूप्रति',
                      self.verses['2.52']['lits']['ne'])
        self.assertIn('सुने हुए और सुनने योग्य विषयों के प्रति',
                      self.verses['2.52']['lits']['hi'])

    def test_2_52_delusion_mire_matches_hindi_literal(self):
        # The literal and title both use मोह के दलदल; the row must not
        # introduce the disagreeing genitive form मोह की दलदल.
        rows = {r[1]: r for f in self.verses['2.52']['flow']
                for r in f.get('words', [])}
        self.assertEqual(rows['mohakalilam'][2:], [
            'mire of delusion', 'मोहको हिलो', 'मोह के दलदल (को)'])
        self.assertIn('मोहको हिलोभन्दा', self.verses['2.52']['lits']['ne'])
        self.assertIn('मोह के दलदल को', self.verses['2.52']['lits']['hi'])

    def test_13_30_nepali_compound_does_not_add_an_object_marker(self):
        # Phase 2 (2027-01-02): the Nepali literal is bare after अवस्थाहरू;
        # the Hindi literal retains its shared को marker.
        rows = {r[1]: r for f in self.verses['13.30']['flow']
                for r in f.get('words', [])}
        self.assertEqual(rows['bhūtapṛthagbhāvam'][2:], [
            'the manifold states of beings', 'प्राणीहरूका विविध अवस्थाहरू',
            'प्राणियों की विविध अवस्थाओं (को)'])
        self.assertIn('प्राणीहरूका विविध अवस्थाहरू एकै',
                      self.verses['13.30']['lits']['ne'])
        self.assertIn('प्राणियों की विविध अवस्थाओं को',
                      self.verses['13.30']['lits']['hi'])

    def test_hindi_genitive_helpers_follow_their_literals(self):
        # Phase 2 (2027-01-02): these are literal-alignment corrections, not
        # a new grammar rule; the established 5.27 नासिका के pin is retained.
        rows13 = {r[1]: r for f in self.verses['6.13']['flow']
                  for r in f.get('words', [])}
        self.assertEqual(rows13['nāsikāgram'][2:], [
            'the tip of the nose', 'नासिकाको अग्रभाग (मा)',
            'नासिका के अग्र भाग (पर)'])
        self.assertIn('अपनी नासिका के अग्र भाग पर',
                      self.verses['6.13']['lits']['hi'])
        rows18 = {r[1]: r for f in self.verses['18.36']['flow']
                  for r in f.get('words', [])}
        self.assertEqual(rows18['duḥkhāntam'][2:], [
            'the end of suffering', 'दुःखको अन्त्य (मा)', 'दुःख के अन्त (तक)'])
        self.assertIn('दुःख के अन्त तक', self.verses['18.36']['lits']['hi'])

    def test_ch8_being_and_time_rows_match_the_literals(self):
        # Phase 2 (2027-01-02): remove helpers absent from each own literal;
        # retain the Hindi madbhāvam marker, which is explicitly present.
        rows05 = {r[1]: r for f in self.verses['8.05']['flow']
                  for r in f.get('words', [])}
        self.assertEqual(rows05['madbhāvam'][2:], [
            'my being', 'मेरो भाव', 'मेरी अवस्था (को)'])
        self.assertIn('मेरो भाव प्राप्त', self.verses['8.05']['lits']['ne'])
        self.assertIn('मेरी अवस्था को', self.verses['8.05']['lits']['hi'])
        for ref in ('8.07', '8.27'):
            rows = {r[1]: r for f in self.verses[ref]['flow']
                    for r in f.get('words', [])}
            with self.subTest(verse=ref):
                self.assertEqual(rows['kāleṣu'][2:], [
                    'times', 'समयमा', 'समय'])
                self.assertIn('सबै समयमा', self.verses[ref]['lits']['ne'])
                self.assertIn('सब समय', self.verses[ref]['lits']['hi'])

    def test_case_relations_read_as_the_literals_do(self):
        expected = {
            ('3.05', 'prakṛti', 0): ['of nature (prakṛti)', 'प्रकृति (बाट)', 'प्रकृति (से)'],
            ('3.12', 'yajña', 0): ['by sacrifice', 'यज्ञ (ले)', 'यज्ञ (से)'],
            ('3.16', 'indriya', 0): ['in the senses', 'इन्द्रिय (मा)', 'इन्द्रियों (में)'],
            ('3.17', 'ātma', 0): ['in the Self', 'आत्मा (मा)', 'आत्मा (में)'],
            ('3.17', 'ātma', 1): ['with the Self', 'आत्मा (मा)', 'आत्मा (में)'],
            ('4.02', 'paramparā', 0): ['in succession', 'परम्परा (बाट)', 'परम्परा (से)'],
            ('4.13', 'guṇa', 0): ['of qualities', 'गुण र', 'गुण और'],
            ('4.23', 'jñānāvasthita-cetasaḥ', 0): [
                'of one whose mind/intellect is established in knowledge',
                'ज्ञानमा स्थित मन भएको',
                'ज्ञान में स्थित मन वाला',
            ],
            ('4.41', 'yoga', 0): ['by yoga', 'योगद्वारा', 'योग (द्वारा)'],
            ('4.42', 'ajñāna', 0): ['ignorance', 'अज्ञान (बाट)', 'अज्ञान (से)'],
            ('5.18', 'vidyā', 0): ['learning', 'विद्या र', 'विद्या और'],
        }
        for (verse_id, form, occurrence), expected_gloss in expected.items():
            rows = [r for f in self.verses[verse_id]['flow'] for r in f.get('words', []) if r[1] == form]
            with self.subTest(verse=verse_id, form=form, occurrence=occurrence):
                self.assertEqual(rows[occurrence][2:], expected_gloss)

    def test_4_06_manifest_wording_across_languages(self):
        verse = self.verses['4.06']
        self.assertIn('manifest myself', verse['lits']['en'])
        self.assertIn('म प्रकट हुन्छु', verse['lits']['ne'])
        self.assertIn('मैं प्रकट होता हूँ', verse['lits']['hi'])
        self.assertIn('brought my own prakṛti under control', verse['lits']['en'])
        self.assertIn('प्रकृतिलाई वशमा राखेर', verse['lits']['ne'])
        self.assertIn('प्रकृति को वश में करके', verse['lits']['hi'])
        row = next(r for f in verse['flow'] for r in f['words'] if r[0] == 'सम्भवामि')
        self.assertEqual(row[2:], ['I manifest', 'म प्रकट हुन्छु', 'मैं प्रकट होता हूँ'])

    def test_4_38_reflexive_and_time_meanings(self):
        self.assertIn('by himself', self.verses['4.38']['lits']['en'])
        self.assertIn('समय के साथ', self.verses['4.38']['lits']['hi'])

    def test_4_41_uses_atmastha_not_self_control(self):
        self.assertIn('आत्मस्थ व्यक्तिलाई', self.verses['4.41']['lits']['ne'])
        self.assertIn('आत्मस्थ पुरुष को', self.verses['4.41']['lits']['hi'])
        self.assertEqual(
            next(r for f in self.verses['4.41']['flow'] for r in f['words'] if r[0] == 'आत्मवन्तम्')[3:5],
            ['आत्मस्थ (व्यक्तिलाई)', 'आत्मस्थ (पुरुष को)'],
        )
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
