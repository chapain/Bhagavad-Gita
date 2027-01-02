"""Examples of supplied compound relationships, not new Sanskrit words."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verse(chapter, number):
    data = json.loads((ROOT / f'source/ch{chapter}.json').read_text())
    return next(v for t in data['themes'] for p in t['parts']
                for v in p['sutras'] if v['n'] == number)


def row(chapter, number, sanskrit):
    v = verse(chapter, number)
    return next(w for f in v['flow'] for w in f['words'] if w[0] == sanskrit)


class PadachhedaReadingReview(unittest.TestCase):
    def test_138_family_destruction_is_cause(self):
        # kulakṣayakṛtaṃ (kulakṣaya + kṛtam) is a single compound row.
        self.assertEqual(row(1, '1.38', 'कुलक्षयकृतम्')[3:], ['कुलविनाशका', 'कुलविनाश का'])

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
        self.assertEqual(row(6, '6.08', 'विज्ञान')[3:], ['साक्षात्कार (मा)', 'साक्षात्कार (में)'])
        self.assertEqual(row(6, '6.08', 'तृप्तात्मा')[2:],
                         ['whose self is content', 'जसको आत्मा तृप्त छ', 'जिसका आत्मा तृप्त है'])

    def test_624_desires_arise_from_intention(self):
        self.assertEqual(row(6, '6.24', 'सङ्कल्प')[3:], ['सङ्कल्प (बाट)', 'संकल्प (से)'])


class ChaptersSevenToNineReview(unittest.TestCase):
    def test_727_arising_from_desire_and_aversion(self):
        self.assertEqual(row(7, '7.27', 'इच्छा')[3:], ['इच्छा (र)', 'इच्छा (और)'])
        self.assertEqual(row(7, '7.27', 'द्वेष')[3:], ['द्वेष (बाट)', 'द्वेष (से)'])

    def test_729_freedom_from_old_age_and_death(self):
        self.assertEqual(row(7, '7.29', 'जरा')[3:], ['बुढ्यौली (र)', 'बुढ़ापे (और)'])
        self.assertEqual(row(7, '7.29', 'मरण')[3:], ['मृत्यु (बाट)', 'मृत्यु (से)'])

    def test_816_up_to_world_of_brahma_not_from(self):
        self.assertEqual(row(8, '8.16', 'आ')[2:], ['up to', 'सम्म', 'तक'])
        self.assertEqual(row(8, '8.16', 'ब्रह्मभुवनात्')[2:],
                         ['the world of Brahmā', 'ब्रह्मलोक', 'ब्रह्म-लोक'])

    def test_820_beyond_the_unmanifest_comparative(self):
        self.assertEqual(row(8, '8.20', 'अव्यक्तात्')[2:],
                         ['than the unmanifest', 'अव्यक्तभन्दा', 'अव्यक्त से'])

    def test_928_bahuvrihi_fruits_of_good_and_evil(self):
        self.assertEqual(row(9, '9.28', 'शुभाशुभफलैः')[2:],
                         ['bearing good and evil fruit', 'शुभ-अशुभ फल दिने', 'शुभ-अशुभ फल वाले'])


class ChaptersTenToTwelveReview(unittest.TestCase):
    def test_1039_without_me_not_without_by_me(self):
        self.assertEqual(row(10, '10.39', 'विना')[2:], ['without', 'बिना', 'बिना'])
        self.assertEqual(row(10, '10.39', 'मया')[2:], ['me', 'म', 'मेरे'])

    def test_1102_origin_and_dissolution(self):
        self.assertEqual(row(11, '11.02', 'भव')[2:],
                         ['the origin', 'उत्पत्ति (र)', 'उत्पत्ति (और)'])

    def test_1215_freed_from_joy_anger_fear_and_anxiety(self):
        self.assertEqual(row(12, '12.15', 'भय')[3:], ['भय (र)', 'भय (और)'])
        self.assertEqual(row(12, '12.15', 'उद्वेगैः')[2:],
                         ['and anxiety', 'उद्वेगहरूबाट', 'उद्वेगों से'])

    def test_1219_equal_in_blame_and_praise(self):
        self.assertEqual(row(12, '12.19', 'निन्दा')[3:], ['निन्दा (र)', 'निन्दा (और)'])
        self.assertEqual(row(12, '12.19', 'स्तुतिः')[3:], ['स्तुति (मा)', 'स्तुति (में)'])


class ChaptersThirteenToFifteenReview(unittest.TestCase):
    def test_1321_births_in_good_and_evil_wombs(self):
        self.assertEqual(row(13, '13.21', 'सत्')[3:], ['असल (र)', 'शुभ (और)'])
        self.assertEqual(row(13, '13.21', 'योनि')[3:], ['योनि (मा)', 'योनियों (में)'])

    def test_1319_coordinated_pairs_share_one_marker(self):
        # Phase 2 (2027-01-02): the first pair's shared marker belongs on
        # ubhau; the second pair has no NE object marker and shares HI को.
        expected = {
            'प्रकृतिम्': ['प्रकृति', 'प्रकृति'],
            'पुरुषम्': ['पुरुष', 'पुरुष'],
            'उभौ': ['दुवै (लाई)', 'दोनों (को)'],
            'विकारान्': ['विकारहरू', 'विकारों'],
            'गुणान्': ['गुणहरू', 'गुणों (को)'],
        }
        for sanskrit, glosses in expected.items():
            with self.subTest(sanskrit=sanskrit):
                self.assertEqual(row(13, '13.19', sanskrit)[3:], glosses)

    def test_1417_and_1419_ablative_and_comparative(self):
        self.assertEqual(row(14, '14.17', 'तमसः')[2:],
                         ['from tamas', 'तमबाट', 'तम से'])
        words_1419 = [w for f in verse(14, '14.19')['flow'] for w in f['words'] if w[0] == 'गुणेभ्यः']
        self.assertEqual(words_1419[1][2:], ['than the guṇas', 'गुणहरूभन्दा', 'गुणों से'])

    def test_1501_and_1503_bahuvrihi_and_axe_of_detachment(self):
        self.assertEqual(row(15, '15.01', 'मूलम्')[2:],
                         ['with root', 'जरा (र)', 'जड़ (और)'])
        self.assertEqual(row(15, '15.01', 'शाखम्')[3:],
                         ['हाँगा भएको', 'शाखाओं वाला'])
        self.assertEqual(row(15, '15.03', 'असङ्ग')[2:],
                         ['of detachment', 'अनासक्ति (को)', 'अनासक्ति (की)'])


class ChaptersSixteenToEighteenReview(unittest.TestCase):
    def test_1610_and_1622_pride_arrogance_and_gates_of_darkness(self):
        self.assertEqual(row(16, '16.10', 'मान')[3:], ['मान (र)', 'मान (और)'])
        self.assertEqual(row(16, '16.10', 'मद')[2:],
                         ['and arrogance', 'अहंकार (ले)', 'अहंकार (से)'])
        self.assertEqual(row(16, '16.22', 'तमोद्वारैः')[2:],
                         ['the gates of darkness', 'अन्धकारका ढोकाहरूबाट', 'अन्धकार के द्वारों से'])

    def test_1714_and_1718_compound_relations(self):
        self.assertEqual(row(17, '17.14', 'प्राज्ञ')[2:],
                         ['and the wise', 'ज्ञानीहरू (को)', 'ज्ञानियों (की)'])
        self.assertEqual(row(17, '17.18', 'सत्कार')[2:],
                         ['for honour', 'सम्मान', 'सम्मान'])
        self.assertEqual(row(17, '17.18', 'मान')[3:], ['मान (र)', 'मान (और)'])

    def test_1830_1855_and_1866_grammar_clarity(self):
        self.assertEqual(row(18, '18.30', 'भयाभये')[2:],
                         ['fear and fearlessness', 'भय र अभय', 'भय और अभय'])
        self.assertEqual(row(18, '18.55', 'तत्')[2:],
                         ['after that', 'त्यस', 'उसके'])
        self.assertEqual(row(18, '18.66', 'मा')[2:], ['do not', 'न', 'मत'])
        self.assertEqual(row(18, '18.66', 'शुचः')[2:], ['grieve', 'शोक गर', 'शोक कर'])




