"""Regression checks for the incrementally reviewed anvaya display."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AnvayaTests(unittest.TestCase):
    def test_replacement_reference_has_all_canonical_verse_ids(self):
        text = (ROOT / 'docs/reference/anvaya-draft.txt').read_text(encoding='utf-8-sig')
        ids = [(int(c), int(v)) for c, v in re.findall(r'(?m)^(\d+)\.(\d+)\s*$', text)]
        expected = []
        for num in range(1, 19):
            chapter = json.loads((ROOT / f'source/ch{num}.json').read_text(encoding='utf-8'))
            expected.extend((num, int(v['n'].split('.')[1])) for t in chapter['themes']
                            for p in t['parts'] for v in p['sutras'])
        self.assertEqual(ids, expected)
        # Numbering alone does not validate Sanskrit or authorize publication.

    def test_reviewed_first_verse_and_unreviewed_verse(self):
        chapter = json.loads((ROOT / 'source/ch1.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(verses[0]['anvaya'],
                         'धृतराष्ट्र उवाच — सञ्जय! धर्मक्षेत्रे कुरुक्षेत्रे युयुत्सवः समवेताः मामकाः पाण्डवाः च एव किम् अकुर्वत?')
        self.assertEqual(verses[0]['anvaya_iast'],
                         'dhṛtarāṣṭra uvāca — sañjaya! dharmakṣetre kurukṣetre yuyutsavaḥ samavetāḥ māmakāḥ pāṇḍavāḥ ca eva kim akurvata?')
        self.assertEqual(verses[1]['anvaya'],
                         'सञ्जय उवाच — तदा राजा दुर्योधनः तु व्यूढं पाण्डवानीकं दृष्ट्वा आचार्यम् उपसङ्गम्य वचनम् अब्रवीत्।')
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 47)
        self.assertLess(verses[20]['anvaya'].index('आह'), verses[20]['anvaya'].index('अर्जुन उवाच'))
        self.assertLess(verses[27]['anvaya'].index('अब्रवीत्'), verses[27]['anvaya'].index('अर्जुन उवाच'))
        self.assertIn('महत्पापं', verses[44]['anvaya'])
        self.assertIn('संख्ये', verses[46]['anvaya'])

    def test_chapter_two_keeps_each_verse_and_its_own_words(self):
        chapter = json.loads((ROOT / 'source/ch2.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 72)
        self.assertNotIn('कामात्मानः', verses[41]['anvaya'])
        self.assertIn('कामात्मानः', verses[42]['anvaya'])
        self.assertNotIn('प्रवदन्ति', verses[42]['anvaya'])
        self.assertIn('आत्मना आत्मनि एव', verses[54]['anvaya'])
        self.assertIn('परन्तप!', verses[8]['anvaya'])
        self.assertIn('आधिपत्यम्', verses[7]['anvaya'])
        self.assertIn('इव', verses[66]['anvaya'])
        self.assertIn('यद्वत्', verses[69]['anvaya'])

    def test_chapter_three_draft_corrections(self):
        chapter = json.loads((ROOT / 'source/ch3.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 43)
        self.assertIn('सन्न्यसनात्', verses[3]['anvaya'])
        self.assertIn('प्रसिध्येत्', verses[7]['anvaya'])
        self.assertIn('परं श्रेयः', verses[10]['anvaya'])
        self.assertNotIn('सन्ति', verses[26]['anvaya'])
        self.assertIn('चेत्', verses[23]['anvaya'])
        self.assertEqual(verses[37]['anvaya'].count('यथा'), 2)
        self.assertIn('आवृतः', verses[37]['anvaya'])

    def test_chapter_four_draft_corrections(self):
        chapter = json.loads((ROOT / 'source/ch4.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 42)
        self.assertIn('भक्तः मे सखा च असि इति', verses[2]['anvaya'])
        self.assertEqual(verses[5]['anvaya'].count('अपि'), 2)
        self.assertIn('ज्ञानावस्थितचेतसः', verses[22]['anvaya'])
        self.assertIn('ब्रह्म अर्पणं, ब्रह्म हविः', verses[23]['anvaya'])
        self.assertIn('brahma arpaṇaṃ, brahma haviḥ', verses[23]['anvaya_iast'])
        self.assertNotIn('सन्ति', verses[27]['anvaya'])

    def test_chapter_five_draft_corrections(self):
        chapter = json.loads((ROOT / 'source/ch5.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 29)
        self.assertEqual(verses[0]['anvaya'].count('शंससि'), 1)
        self.assertIn('इव', verses[9]['anvaya'])
        self.assertIn('अक्षयं', verses[20]['anvaya'])
        self.assertEqual(verses[23]['anvaya'].count('यः'), 2)
        self.assertEqual(verses[26]['anvaya'].count('कृत्वा'), 2)

    def test_chapter_six_draft_corrections(self):
        chapter = json.loads((ROOT / 'source/ch6.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(len([v for v in verses if 'anvaya' in v]), 47)
        self.assertIn('असंन्यस्तसङ्कल्पः कश्चन', verses[1]['anvaya'])
        self.assertEqual(verses[5]['anvaya'].count('एव'), 2)
        self.assertIn('एकाकी', verses[9]['anvaya'])
        self.assertIn('स्वं नासिकाग्रं', verses[12]['anvaya'])
        self.assertEqual(verses[20]['anvaya'].count('यत्र'), 1)
        self.assertIn('एतत् हि', verses[41]['anvaya'])
        self.assertIn('सः', verses[43]['anvaya'])

    def test_chapters_seven_and_eight_draft_corrections(self):
        def verses(num):
            chapter = json.loads((ROOT / f'source/ch{num}.json').read_text(encoding='utf-8'))
            return [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        seven, eight = verses(7), verses(8)
        self.assertEqual(sum('anvaya' in v for v in seven), 30)
        self.assertEqual(sum('anvaya' in v for v in eight), 28)
        self.assertIn('तस्य आराधनम्', seven[21]['anvaya'])
        self.assertIn('न अन्यगामिना', eight[7]['anvaya'])
        self.assertIn('आ ब्रह्मभुवनात्', eight[15]['anvaya'])
        self.assertIn('रात्र्यागमे', eight[17]['anvaya'])
        self.assertIn('तु अनन्यया', eight[21]['anvaya'])

    def test_chapters_nine_and_ten_draft_corrections(self):
        def verses(num):
            chapter = json.loads((ROOT / f'source/ch{num}.json').read_text(encoding='utf-8'))
            return [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        nine, ten = verses(9), verses(10)
        self.assertEqual(sum('anvaya' in v for v in nine), 34)
        self.assertEqual(sum('anvaya' in v for v in ten), 42)
        self.assertIn('प्रभुः एव च', nine[23]['anvaya'])
        self.assertIn('येषां लोके इमाः', ten[5]['anvaya'])
        self.assertIn('आत्मविभूतयः', ten[18]['anvaya'])
        self.assertIn('तेजोंशसम्भवम्', ten[40]['anvaya'])

    def test_chapter_eleven_draft_corrections(self):
        chapter = json.loads((ROOT / 'source/ch11.json').read_text(encoding='utf-8'))
        verses = [v for t in chapter['themes'] for p in t['parts'] for v in p['sutras']]
        self.assertEqual(sum('anvaya' in v for v in verses), 55)
        self.assertEqual(verses[14]['anvaya'].count('सर्वान्'), 2)
        self.assertEqual(verses[23]['anvaya'].split().count('न'), 1)
        self.assertIn('च आश्वासयामास', verses[49]['anvaya'])
        self.assertIn('योधमुख्यैः', verses[25]['anvaya'])

    def test_chapters_twelve_and_thirteen_corrections(self):
        for chapter, total in [(12, 20), (13, 34)]:
            data = json.loads((ROOT / f'source/ch{chapter}.json').read_text(encoding='utf-8'))
            verses = [v for t in data['themes'] for p in t['parts'] for v in p['sutras']]
            self.assertEqual(sum('anvaya' in v for v in verses), total)
            if chapter == 12:
                self.assertIn('सन्न्यस्य', verses[5]['anvaya'])
            else:
                self.assertIn('सर्वतःपाणिपादं', verses[12]['anvaya'])
                self.assertIn('यावत् किञ्चित्', verses[25]['anvaya'])
                self.assertIn('समवस्थितम्', verses[27]['anvaya'])

    def test_complete_coverage_and_final_chapter_corrections(self):
        all_verses = []
        for chapter in range(1, 19):
            data = json.loads((ROOT / f'source/ch{chapter}.json').read_text(encoding='utf-8'))
            all_verses.extend(v for t in data['themes'] for p in t['parts'] for v in p['sutras'])
        self.assertEqual(len(all_verses), 700)
        self.assertTrue(all(v.get('anvaya') and v.get('anvaya_iast') for v in all_verses))
        by_id = {v['n']: v['anvaya'] for v in all_verses}
        self.assertIn('जघन्यगुणवृत्तिस्थाः', by_id['14.18'])
        self.assertNotIn('किम् इति आहुः', by_id['16.08'])
        self.assertIn('न उ इह', by_id['17.28'])
        self.assertIn('कृषिगौरक्ष्यवाणिज्यं', by_id['18.44'])
        self.assertIn('त्वम्', by_id['18.58'])
        self.assertIn('इमं परमं गुह्यम्', by_id['18.68'])

    def test_paninian_anvaya_fidelity_and_grammar_invariants(self):
        all_verses = []
        for chapter in range(1, 19):
            data = json.loads((ROOT / f'source/ch{chapter}.json').read_text(encoding='utf-8'))
            all_verses.extend(v for t in data['themes'] for p in t['parts'] for v in p['sutras'])
        by_id = {v['n']: v['anvaya'] for v in all_verses}
        # Key lexical & grammatical audit fixes
        self.assertIn('आधिपत्यम्', by_id['2.08'])
        self.assertIn('पूरुषः', by_id['3.19'])
        words = lambda txt: [re.sub(r'[।?!,;—]+', '', w) for w in txt.split()]
        self.assertEqual(words(by_id['3.22']).count('च'), 1)
        self.assertIn('वर्ते एव च', by_id['3.22'])
        self.assertIn('असंशयः', by_id['8.07'])
        self.assertIn('सर्वभूतानि', by_id['9.07'])
        self.assertIn('अविधिपूर्वकं यजन्ति', by_id['9.23'])
        self.assertNotIn('अस्ति', words(by_id['10.07']))
        self.assertNotIn('तत्', words(by_id['10.14']))
        self.assertIn('पिता इव पुत्रस्य, सखा इव सख्युः', by_id['11.44'])
        self.assertIn('ईदृक्', by_id['11.49'])
        self.assertIn('इति तथा उक्त्वा', by_id['11.50'])
        self.assertIn('श्रद्दधानाः', by_id['12.20'])
        self.assertIn('क्षेत्रज्ञं च अपि', by_id['13.02'])
        self.assertIn('अतितरन्ति एव', by_id['13.25'])
        self.assertIn('किमाचारः', by_id['14.21'])
        self.assertEqual(words(by_id['17.28']).count('तत्'), 1)
        self.assertIn('चेत् त्वम् अहङ्कारात्', by_id['18.58'])
        self.assertIn('शृणुयात् अपि', by_id['18.71'])
        self.assertIn('मोहः नष्टः, मया स्मृतिः लब्धा', by_id['18.73'])

        # Pāṇinian mo 'nusvāraḥ (8.3.23) & clause-initial enclitic invariants
        vowels = set('अआइईउऊऋॠऌएऐओऔॐ')
        strict_enclitics = {'हि', 'तु', 'च', 'वा', 'एव', 'इव', 'चेत्', 'स्म', 'ह', 'उ', 'वै', 'मे', 'नः', 'वः', 'त्वा', 'एनम्', 'एनं'}
        for v in all_verses:
            vr, anv = v['n'], v['anvaya']
            self.assertRegex(anv, r'[।?!]$', vr)
            toks = anv.split()
            for i, tk in enumerate(toks):
                m = re.match(r'^(.+?)([।?!,;—]*)$', tk)
                body, punct = m.group(1), m.group(2)
                nxt = toks[i + 1] if i + 1 < len(toks) else ''
                nxt0 = nxt[:1]
                if body.endswith('ं'):
                    self.assertNotIn(punct, ('।', '?', '!', ';'), f'{vr}: {tk}')
                    self.assertNotEqual(nxt, '—', f'{vr}: {tk} —')
                    self.assertNotIn(nxt0, vowels, f'{vr}: {tk} {nxt}')
            for clause in re.split(r'[।;?!—]+', anv):
                clause = clause.strip()
                if not clause:
                    continue
                first = re.sub(r'^[,]+|[,]+$', '', clause.split()[0])
                self.assertNotIn(first, strict_enclitics, f'{vr}: clause-initial {first!r} in {clause!r}')

    def test_reader_places_optional_unboxed_sanskrit_before_literal(self):
        reader = (ROOT / 'source/js/50-reader.js').read_text(encoding='utf-8')
        container = reader.index('class="m-verse-box-container"')
        anvaya = reader.index('s.anvaya ?', container)
        literal = reader.index('class="m-line lit"', anvaya)
        self.assertLess(container, anvaya)
        self.assertLess(anvaya, literal)
        self.assertIn('lang="sa"', reader[anvaya:literal])
        self.assertIn('esc(s.anvaya)', reader[anvaya:literal])
        self.assertIn("L('anvaya')", reader[anvaya:literal])
        self.assertIn("state.lang === 'en' && s.anvaya_iast", reader[anvaya:literal])
        self.assertIn('lang="sa-Latn"', reader[anvaya:literal])
        self.assertIn('esc(s.anvaya_iast)', reader[anvaya:literal])

    def test_heading_localized_and_speaker_kept(self):
        import sys
        sys.path.insert(0, str(ROOT / 'source'))
        from i18n_ui import UI
        self.assertEqual(UI['en']['anvaya'], 'Anvaya')
        self.assertEqual(UI['ne']['anvaya'], 'अन्वय')
        self.assertEqual(UI['hi']['anvaya'], 'अन्वय')
        for num in range(1, 19):
            chapter = json.loads((ROOT / f'source/ch{num}.json').read_text(encoding='utf-8'))
            for theme in chapter['themes']:
                for part in theme['parts']:
                    for verse in part['sutras']:
                        if 'anvaya' in verse:
                            for row in verse['flow']:
                                if row['k'] == 's':
                                    self.assertIn(row['d'].rstrip('। '), verse['anvaya'], verse['n'])


if __name__ == '__main__':
    unittest.main()
