"""Targeted regressions from the Sanskrit-first translation review."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def verse(chapter, number):
    data = json.loads((ROOT / f'source/ch{chapter}.json').read_text())
    return next(v for t in data['themes'] for p in t['parts']
                for v in p['sutras'] if v['n'] == number)

class TrilingualVerseReview(unittest.TestCase):
    def test_442_possessive_doubt_not_specific_doubt_about_self(self):
        v = verse(4, '4.42')
        self.assertIn('your doubt', v['lits']['en'])
        self.assertIn('आफ्नो', v['lits']['ne'])
        self.assertIn('अपने', v['lits']['hi'])
        self.assertNotIn('about the Self', v['lits']['en'])
        word = next(w for f in v['flow'] for w in f['words'] if w[0] == 'आत्मनः')
        self.assertEqual(word[2:], ['your', 'आफ्नो', 'अपना'])

    def test_641_long_years_not_countless(self):
        v = verse(6, '6.41')
        self.assertIn('many long years', v['lits']['en'])
        self.assertIn('धेरै वर्ष', v['lits']['ne'])
        self.assertIn('बहुत वर्षों', v['lits']['hi'])
        self.assertIn('लामो समय', v['paras']['ne'])
        self.assertIn('लंबे समय', v['paras']['hi'])

    def test_901_evil_not_just_sin(self):
        v = verse(9, '9.01')
        for lang, phrase in [('en', 'free from evil'), ('ne', 'अशुभबाट'), ('hi', 'अशुभ से')]:
            self.assertIn(phrase, v['paras'][lang])

    def test_810_vital_force_fixed_between_brows(self):
        v = verse(8, '8.10')
        for lang, phrase in [('en', 'vital breath between the brows'), ('ne', 'प्राण भौँको बीचमा'), ('hi', 'भौंहों के बीच प्राण')]:
            self.assertIn(phrase, v['paras'][lang])

    def test_916_sacrifice_and_fire_offering(self):
        v = verse(9, '9.16')
        self.assertIn('sacrifice', v['paras']['en'])
        self.assertIn('offered into it', v['paras']['en'])
        self.assertIn('यज्ञ', v['paras']['hi'])
        self.assertIn('आहुति', v['paras']['hi'])

    def test_1013_all_sages_and_only_narada_divine_sage(self):
        v = verse(10, '10.13')
        self.assertIn('All the sages', v['paras']['en'])
        self.assertIn('देवर्षि नारद', v['paras']['ne'])
        self.assertIn('सभी ऋषि', v['paras']['hi'])

    def test_1122_all_named_groups(self):
        v = verse(11, '11.22')
        for lang, phrases in [('en', ('ancestors', 'asuras', 'Aśvin')), ('ne', ('पितृ', 'असुर', 'अश्विनी')), ('hi', ('पितर', 'असुर', 'अश्विनी'))]:
            for phrase in phrases:
                self.assertIn(phrase, v['paras'][lang])

    def test_1214_intellect_and_1220_as_taught(self):
        self.assertIn('mind and intellect', verse(12, '12.14')['paras']['en'])
        self.assertIn('मन और बुद्धि', verse(12, '12.14')['paras']['hi'])
        v = verse(12, '12.20')
        for lang, phrase in [('en', 'as taught'), ('ne', 'बताएअनुसार'), ('hi', 'बताए अनुसार')]:
            self.assertIn(phrase, v['paras'][lang])

    def test_1309_equanimity_covers_welcome_and_unwelcome(self):
        v = verse(13, '13.09')
        for lang, phrase in [('en', 'welcome or unwelcome'), ('ne', 'इष्ट वा अनिष्ट'), ('hi', 'इष्ट या अनिष्ट')]:
            self.assertIn(phrase, v['paras'][lang])

    def test_1502_up_and_down_and_1504_ancient_course(self):
        p = verse(15, '15.02')['paras']
        for lang, phrase in [('en', 'upward and downward'), ('ne', 'माथि र तल'), ('hi', 'ऊपर और नीचे')]:
            self.assertIn(phrase, p[lang])
        p = verse(15, '15.04')['paras']
        for lang, phrase in [('en', 'ancient course'), ('ne', 'पुरातन प्रवाह'), ('hi', 'पुरातन प्रवाह')]:
            self.assertIn(phrase, p[lang])
        self.assertIn('I take refuge', p['en'])

    def test_1510_deluded_do_not_see_him(self):
        p = verse(15, '15.10')['paras']
        self.assertIn('उसलाई', p['ne'])
        self.assertIn('उसे नहीं देखते', p['hi'])

    def test_1704_yakshas_and_1715_no_distress(self):
        p = verse(17, '17.04')['paras']
        for lang, phrase in [('en', 'yakṣas'), ('ne', 'यक्ष'), ('hi', 'यक्ष')]:
            self.assertIn(phrase, p[lang])
        p = verse(17, '17.15')['paras']
        for lang, phrase in [('en', 'do not disturb'), ('ne', 'उद्वेग नदिने'), ('hi', 'उद्वेग न दे')]:
            self.assertIn(phrase, p[lang])

    def test_1826_success_failure_not_just_victory(self):
        p = verse(18, '18.26')['paras']
        self.assertIn('सफलता वा असफलता', p['ne'])
        self.assertIn('सफलता या असफलता', p['hi'])

    def test_1865_devotee_and_1867_listening(self):
        self.assertIn('my devotee', verse(18, '18.65')['paras']['en'])
        p = verse(18, '18.67')['paras']
        self.assertIn('unwilling to listen', p['en'])
        self.assertIn('भक्तिरहित', p['ne'])
        self.assertIn('सुन्न नचाहने', p['ne'])
