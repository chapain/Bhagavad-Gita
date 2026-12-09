"""Examples of supplied compound relationships, not new Sanskrit words."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def row(chapter, number, sanskrit):
    data = json.loads((ROOT / f'source/ch{chapter}.json').read_text())
    verse = next(v for t in data['themes'] for p in t['parts']
                 for v in p['sutras'] if v['n'] == number)
    return next(w for f in verse['flow'] for w in f['words'] if w[0] == sanskrit)


class PadachhedaReadingReview(unittest.TestCase):
    def test_138_family_destruction_is_cause(self):
        self.assertEqual(row(1, '1.38', 'कुलक्षय')[3:], ['कुलको विनाश (बाट)', 'कुल के विनाश (से)'])
        self.assertEqual(row(1, '1.38', 'कृतम्')[3:], ['भएको', 'उत्पन्न'])

    def test_305_born_from_nature(self):
        self.assertEqual(row(3, '3.05', 'प्रकृति')[3:], ['प्रकृति (बाट)', 'प्रकृति (से)'])

    def test_337_born_of_rajas_guna(self):
        self.assertEqual(row(3, '3.37', 'गुण')[3:], ['गुण (बाट)', 'गुण (से)'])

    def test_313_own_sake(self):
        self.assertEqual(row(3, '3.13', 'आत्म')[3:], ['आफ्नो', 'अपने'])
