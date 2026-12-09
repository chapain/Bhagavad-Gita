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
