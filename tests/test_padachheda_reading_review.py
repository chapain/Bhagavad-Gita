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


class ChaptersFourToSixReview(unittest.TestCase):
    def test_442_doubt_born_of_ignorance(self):
        self.assertEqual(row(4, '4.42', 'अज्ञान')[2:],
                         ['ignorance', 'अज्ञान (बाट)', 'अज्ञान (से)'])
        self.assertEqual(row(4, '4.42', 'सम्भूतम्')[2:],
                         ['born of', 'जन्मेको', 'उत्पन्न'])

    def test_523_before_release_not_from_release(self):
        self.assertEqual(row(5, '5.23', 'प्राक्')[2:], ['before', 'पहिले', 'पहले'])
        self.assertEqual(row(5, '5.23', 'विमोक्षणात्')[2:], ['release', 'मुक्ति', 'मुक्ति'])

    def test_608_contented_by_knowledge_and_realization(self):
        self.assertEqual(row(6, '6.08', 'विज्ञान')[3:], ['साक्षात्कार (ले)', 'साक्षात्कार (से)'])
        self.assertEqual(row(6, '6.08', 'तृप्तात्मा')[2:],
                         ['whose self is content', 'जसको आत्मा तृप्त छ', 'जिसका आत्मा तृप्त है'])

    def test_624_desires_arise_from_intention(self):
        self.assertEqual(row(6, '6.24', 'सङ्कल्प')[3:], ['सङ्कल्प (बाट)', 'संकल्प (से)'])
