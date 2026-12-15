"""Regression pins for the independent, chapter-order title audit."""
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "source"))
from check_study_structure import TITLE_AUDIT_POINTER, main as study_structure_main


# The verdict ledger records the title at review and its proposed/applied
# replacement. Pin all three localized strings actually shipped in canonical
# JSON so later edits cannot silently undo a reviewed correction.
CORRECTED_TITLES = {
    "1.01–1.03": {
        "en": "On the field of dharma: Dhṛtarāṣṭra asks; Duryodhana observes the Pāṇḍava army",
        "ne": "धर्मक्षेत्रमा धृतराष्ट्रको प्रश्न; दुर्योधनले पाण्डव सेनालाई नियाल्छन्",
        "hi": "धर्मक्षेत्र में धृतराष्ट्र का प्रश्न; दुर्योधन पांडव सेना का निरीक्षण करते हैं",
    },
    "1.37": {
        "en": "We should not kill our own kin",
        "ne": "आफ्ना नातेदारलाई मार्नु हुँदैन",
        "hi": "अपने कुटुंबियों को नहीं मारना चाहिए",
    },
    "1.45–1.47": {
        "en": "A great sin; better killed unarmed; Arjuna lays down his bow in grief",
        "ne": "महापाप; निःशस्त्र मारिनु नै बेस; अर्जुन शोकमा धनुष राख्छन्",
        "hi": "महापाप; निहत्थे मारा जाना बेहतर; अर्जुन शोक में धनुष रख देते हैं",
    },
    "2.04–2.06": {
        "en": "Arjuna cannot bring himself to fight",
        "ne": "अर्जुन युद्ध गर्न सक्दैनन्",
        "hi": "अर्जुन युद्ध नहीं कर पाते",
    },
    "2.22–2.25": {
        "en": "Bodies change; the Self remains untouched",
        "ne": "शरीर फेरिए पनि आत्मा अविकारी रहन्छ",
        "hi": "शरीर बदलते हैं, आत्मा अविकारी रहती है",
    },
    # 2.60 is the senses carrying off the mind; the mind carrying away
    # understanding belongs to 2.67, not this verse.
    "2.60": {
        "en": "Turbulent senses carry away even the striving mind",
        "ne": "चञ्चल इन्द्रियले प्रयत्नशीलको मन पनि तान्छन्",
        "hi": "चंचल इंद्रियाँ प्रयत्नशील का मन भी हर लेती हैं",
    },
    "3.16": {
        "en": "Who does not follow the wheel lives in vain",
        "ne": "यो चक्र अनुसरण नगर्ने व्यर्थ बाँच्छ",
        "hi": "चक्र का अनुसरण न करने वाला व्यर्थ जीता है",
    },
    "3.32": {
        "en": "Those who find fault and do not follow are lost",
        "ne": "दोष देखेर पालन नगर्ने नष्ट हुन्छन्",
        "hi": "दोष निकालकर न मानने वाले नष्ट होते हैं",
    },
    "4.06–4.10": {
        "en": "My divine birth and action: knowing them frees",
        "ne": "मेरो दिव्य जन्म र कर्म जान्दा मुक्ति",
        "hi": "मेरे दिव्य जन्म और कर्म जानने से मुक्ति",
    },
    "5.17": {
        "en": "Intellect, self and refuge all in that",
        "ne": "बुद्धि, आत्मा र शरण सबै त्यसैमा",
        "hi": "बुद्धि, आत्मा और शरण सब उसी में",
    },
    "5.22": {
        "en": "Contact-born pleasures are sources of sorrow",
        "ne": "सम्पर्कजन्य भोग दुःखका स्रोत हुन्",
        "hi": "संपर्कजन्य भोग दुःख के स्रोत हैं",
    },
    "6.29–6.32": {
        "en": "See one Self in all; share their joy and pain",
        "ne": "सबैमा एउटै आत्मा देख, सुख-दुःख आफ्नै मान",
        "hi": "सबमें एक आत्मा देखो, सुख-दुःख अपना जानो",
    },
    "7.01–7.03": {
        "en": "Hear knowledge and realization; few know me truly",
        "ne": "ज्ञान र विज्ञान सुन; मलाई यथार्थ जान्ने विरलै",
        "hi": "ज्ञान और विज्ञान सुनो; मुझे यथार्थ जानने वाले विरले",
    },
    "9.25": {
        "en": "Each reaches the object they worship",
        "ne": "जसलाई पुज्यो, त्यही पाउँछ",
        "hi": "जिसे पूजे, उसी को पाता है",
    },
    "9.30": {
        "en": "Even a grave sinner, if wholly devoted, is righteous",
        "ne": "एकनिष्ठ भक्त भए अति दुराचारी पनि साधु मानिन्छ",
        "hi": "अनन्य भक्त हो तो अति दुराचारी भी साधु माना जाए",
    },
    "9.32": {
        "en": "All who take refuge reach the supreme goal",
        "ne": "मेरो शरण लिने सबै परम गति पाउँछन्",
        "hi": "मेरी शरण लेने वाले सब परम गति पाते हैं",
    },
    "12.17–12.20": {
        "en": "Even-minded, faithful devotees are exceedingly dear",
        "ne": "समभावी, श्रद्धालु भक्त अत्यन्त प्रिय छन्",
        "hi": "समभावी और श्रद्धालु भक्त अत्यन्त प्रिय हैं",
    },
    "13.29–13.34": {
        "en": "Nature acts; the Self illumines all, discernment frees",
        "ne": "प्रकृतिले कर्म गर्छ; आत्मा सबैलाई प्रकाशित गर्छ, विवेकले मुक्ति दिन्छ",
        "hi": "प्रकृति कर्म करती है; आत्मा सबको प्रकाशित करता है, विवेक मुक्ति देता है",
    },
    "14.24": {
        "en": "Even in pleasure and pain; clod, stone and gold alike",
        "ne": "सुख-दुःख, माटो-ढुङ्गा-सुनमा समान",
        "hi": "सुख-दुःख, मिट्टी-पत्थर-सोने में समान",
    },
    "18.18–18.22": {
        "en": "Knowledge sees unity, multiplicity, or one fragment as all",
        "ne": "ज्ञानले एकत्व, अनेकत्व वा एउटै अंशलाई सम्पूर्ण ठान्छ",
        "hi": "ज्ञान एकत्व, अनेकता या एक अंश को ही पूर्ण मानता है",
    },
    "18.72–18.73": {
        "en": "Kṛṣṇa asks; Arjuna answers, ready to act",
        "ne": "कृष्ण सोध्नुहुन्छ; अर्जुन कर्म गर्न तत्पर भएर उत्तर दिन्छन्",
        "hi": "कृष्ण पूछते हैं; अर्जुन कर्म करने को तत्पर होकर उत्तर देते हैं",
    },
    "18.17": {
        "en": "Ego-free, he neither kills nor is bound",
        "ne": "अहङ्कारमुक्त, मारे पनि न मार्ने, न बाँधिने",
        "hi": "अहंकार-मुक्त, मारकर भी न मारता, न बँधता",
    },
}

FOLLOWUP_TITLE_REVISIONS = {
    "1.14–1.19": {
        "en": "The Pāṇḍava conches shatter Kaurava hearts",
        "ne": "पाण्डवहरूको शङ्खनादले कौरवहरूको हृदय चिरियो",
        "hi": "पांडवों का शंखनाद कौरवों के हृदय विदीर्ण करता है",
    },
    "2.07–2.10": {
        "en": "Arjuna takes refuge as Kṛṣṇa’s disciple; Kṛṣṇa begins to teach",
        "ne": "अर्जुन शिष्य बनेर कृष्णको शरणमा पर्छन्; कृष्णले उपदेश दिन थाल्नुहुन्छ",
        "hi": "अर्जुन शिष्य बनकर कृष्ण की शरण लेते हैं; कृष्ण उपदेश देने लगते हैं",
    },
    "2.14–2.15": {
        "en": "Endure pleasure and pain; the steady are fit for immortality",
        "ne": "क्षणिक सुख-दुःख सहन गर; सुख-दुःखमा सम रहने धीर अमरत्वका लागि योग्य हुन्छ",
        "hi": "क्षणिक सुख-दुःख सहो; सम रहने वाला धीर अमरत्व के योग्य",
    },
    "2.42–2.46": {
        "en": "Rise beyond desire for Vedic rewards",
        "ne": "वेदमा बताइएका फलको लोभभन्दा माथि उठ",
        "hi": "वेदों में बताए गए कर्मफलों के लोभ से ऊपर उठो",
    },
    "2.51–2.53": {
        "en": "Renounce action’s fruits; cross delusion and stand firm in samādhi",
        "ne": "कर्मफल त्याग; मोह पार गर, बुद्धिलाई समाधिमा स्थिर राख",
        "hi": "कर्मफल त्यागो; मोह पार कर बुद्धि को समाधि में स्थिर रखो",
    },
    "3.33–3.35": {
        "en": "Nature, attraction and aversion; follow your own dharma",
        "ne": "प्रकृति, राग र द्वेष; आफ्नै स्वधर्ममा चल",
        "hi": "प्रकृति, राग और द्वेष; अपने स्वधर्म पर चलो",
    },
    "4.19–4.23": {
        "en": "Actions free of attachment dissolve",
        "ne": "आसक्तिरहित कर्म विलीन हुन्छ",
        "hi": "आसक्तिरहित कर्म विलीन हो जाते हैं",
    },
    "4.33–4.36": {
        "en": "The sacrifice of knowledge; learn from seers of truth",
        "ne": "ज्ञानयज्ञ; तत्त्वदर्शीहरूबाट सिक",
        "hi": "ज्ञानयज्ञ; तत्त्वदर्शियों से सीखो",
    },
    "6.24–6.28": {
        "en": "Abandon desire; return the wandering mind; find joy in Brahman",
        "ne": "कामना त्याग; भड्किने मन फर्काऊ; ब्रह्ममा आनन्द पाऊ",
        "hi": "कामना त्यागो; भटकते मन को लौटाओ; ब्रह्म में आनंद पाओ",
    },
    "6.35–6.36": {
        "en": "Practice and dispassion steady the mind; self-mastery makes yoga possible",
        "ne": "अभ्यास र वैराग्यले मन वशमा आउँछ; आत्मसंयमले योग सम्भव हुन्छ",
        "hi": "अभ्यास और वैराग्य से मन वश में आता है; आत्मसंयम से योग संभव है",
    },
    "7.12–7.15": {
        "en": "My guṇas delude; those who take refuge in me cross māyā",
        "ne": "तीन गुणले जगत् मोहित; मेरो शरण परे माया तरिन्छ",
        "hi": "तीन गुणों से जगत मोहित; मेरी शरण लेने वाले माया को पार करते हैं",
    },
    "7.24–7.27": {
        "en": "Veiled by yoga-māyā, I know all beings; the deluded do not know me",
        "ne": "योगमायाले छोपिए पनि म सबै प्राणीलाई जान्दछु; मोहितहरूले मलाई चिन्दैनन्",
        "hi": "योगमाया से ढका होने पर भी मैं सभी प्राणियों को जानता हूँ; मोहित मुझे नहीं जानते",
    },
    "10.08–10.11": {
        "en": "To the devoted I give wisdom; my lamp dispels darkness",
        "ne": "भक्तलाई बुद्धियोग दिन्छु; ज्ञानको दीपले अन्धकार हटाउँछु",
        "hi": "भक्तों को बुद्धियोग देता हूँ; ज्ञानदीप से अंधकार मिटाता हूँ",
    },
    "10.39–10.42": {
        "en": "One seed, endless glories; I sustain the world with one part",
        "ne": "एउटै बीज, अनन्त विभूति; आफ्नै एक अंशले जगत् धान्छु",
        "hi": "एक बीज, अनंत विभूतियाँ; अपने एक अंश से जगत को धारण करता हूँ",
    },
    "11.41–11.44": {
        "en": "Arjuna asks forgiveness for his familiarity",
        "ne": "मित्र ठानेर गरेको असावधानीका लागि अर्जुन क्षमा माग्छन्",
        "hi": "अर्जुन अपने घनिष्ठ व्यवहार के लिए क्षमा माँगते हैं",
    },
    "12.03–12.05": {
        "en": "The unmanifest path also leads to me, but is harder",
        "ne": "अव्यक्तको उपासनाबाट पनि मलाई प्राप्त गर्न सकिन्छ, तर त्यो कठिन छ",
        "hi": "अव्यक्त की उपासना से भी मुझे पाया जा सकता है, पर यह कठिन है",
    },
    "12.06–12.08": {
        "en": "Offer your work and fix your mind on me",
        "ne": "कर्म अर्पण गर र मन ममा लगाऊ",
        "hi": "कर्म अर्पित करो और मन मुझमें लगाओ",
    },
    "12.13–12.16": {
        "en": "My dear devotee: friendly, compassionate and steady",
        "ne": "मलाई प्रिय भक्त: मैत्रीपूर्ण, करुणामय र स्थिर",
        "hi": "मेरे प्रिय भक्त: मैत्रीपूर्ण, करुणामय और स्थिर",
    },
    "13.01–13.06": {
        "en": "The body is the field; I am the knower in every field",
        "ne": "यो शरीर क्षेत्र हो; म सबै क्षेत्रमा क्षेत्रज्ञ हुँ",
        "hi": "यह शरीर क्षेत्र है; मैं सभी क्षेत्रों में क्षेत्रज्ञ हूँ",
    },
    "14.01–14.04": {
        "en": "Supreme knowledge: great Brahman is the womb; I give the seed",
        "ne": "परम ज्ञान: महद्ब्रह्म गर्भ हो; म बीज रोप्छु",
        "hi": "परम ज्ञान: महद्ब्रह्म गर्भ है; मैं बीज डालता हूँ",
    },
    "18.01–18.06": {
        "en": "Arjuna asks about sannyāsa and tyāga; Kṛṣṇa says never abandon purifying acts",
        "ne": "अर्जुनले संन्यास र त्यागबारे सोध्छन्; कृष्णले शुद्ध पार्ने कर्म कहिल्यै नत्याग्न भन्नुहुन्छ",
        "hi": "अर्जुन संन्यास और त्याग के बारे में पूछते हैं; कृष्ण कहते हैं कि शुद्ध करने वाले कर्म कभी न छोड़ें",
    },
    "18.61–18.63": {
        "en": "The Lord in every heart: take refuge in him, then choose",
        "ne": "सबैको हृदयमा प्रभु: उहाँको शरण पर, सोचेर निर्णय गर",
        "hi": "सबके हृदय में प्रभु: उनकी शरण लो, सोचो और फिर चुनो",
    },
    "18.74–18.78": {
        "en": "Sañjaya rejoices: where Kṛṣṇa and Arjuna stand, victory abides",
        "ne": "सञ्जय हर्षित हुन्छन्: जहाँ कृष्ण र अर्जुन छन्, त्यहाँ विजय हुन्छ",
        "hi": "संजय हर्षित होते हैं: जहाँ कृष्ण और अर्जुन हैं, वहाँ विजय है",
    },
}

ROW = re.compile(r"^\| (\d+\.\d{2})(?:–(\d+\.\d{2}))? \|")


def source_titles():
    """Map review IDs to current canonical title maps in Chapters 1–18."""
    out = {}
    for ch in range(1, 19):
        data = json.loads((ROOT / "source" / f"ch{ch}.json").read_text(encoding="utf-8"))
        for theme in data["themes"]:
            out[theme["range"]] = theme["titles"]
            for part in theme["parts"]:
                verse = part["sutras"][0]
                out[verse["n"]] = part["titles"]
    return out


class TitleAuditRegressionTests(unittest.TestCase):
    def test_corrected_canonical_titles_remain_pinned_in_all_languages(self):
        current = source_titles()
        self.assertEqual(len(CORRECTED_TITLES), 22)
        for ref, titles in CORRECTED_TITLES.items():
            with self.subTest(ref=ref):
                self.assertEqual(current.get(ref), titles)

    def test_followup_storyline_titles_remain_pinned_in_all_languages(self):
        current = source_titles()
        self.assertEqual(len(FOLLOWUP_TITLE_REVISIONS), 23)
        for ref, titles in FOLLOWUP_TITLE_REVISIONS.items():
            with self.subTest(ref=ref):
                self.assertEqual(current.get(ref), titles)

    def test_ledger_covers_every_theme_and_verse_title_through_all_chapters(self):
        ledger = (ROOT / "docs" / "title-audit.md").read_text(encoding="utf-8")
        current_chapter = None
        section = None
        found = {"theme": {}, "verse": {}}
        for line in ledger.splitlines():
            heading = re.match(r"^## Chapter (\d+) — ", line)
            if heading:
                current_chapter = int(heading.group(1))
                section = None
                continue
            if line.startswith("### Themes —"):
                section = "theme"
                continue
            if line.startswith("### Verse titles —"):
                section = "verse"
                continue
            if current_chapter is None or current_chapter > 18 or section is None:
                continue
            match = ROW.match(line)
            if not match:
                continue
            start, end = match.groups()
            ref = f"{start}–{end}" if end else start
            found[section].setdefault(ref, []).append(line)

        expected = {"theme": {}, "verse": {}}
        for ch in range(1, 19):
            data = json.loads((ROOT / "source" / f"ch{ch}.json").read_text(encoding="utf-8"))
            for theme in data["themes"]:
                expected["theme"][theme["range"]] = theme["titles"]
                for part in theme["parts"]:
                    expected["verse"][part["sutras"][0]["n"]] = part["titles"]

        self.assertEqual(len(expected["theme"]), 189)
        self.assertEqual(len(expected["verse"]), 700)
        self.assertEqual(set(found["theme"]), set(expected["theme"]))
        self.assertEqual(set(found["verse"]), set(expected["verse"]))
        for kind in ("theme", "verse"):
            for ref, titles in expected[kind].items():
                with self.subTest(kind=kind, ref=ref):
                    rows = found[kind][ref]
                    self.assertEqual(len(rows), 1, rows)
                    for lang, title in titles.items():
                        self.assertIn(f"{lang}: {title}", rows[0])

    def test_project_records_requested_endpoint_and_scope(self):
        project = (ROOT / "PROJECT.md").read_text(encoding="utf-8")
        self.assertIn("169/169 themes and 700/700 verse titles** (869 title records)", project)
        self.assertIn("Twenty-two title records were corrected, always after the relevant verdict table: sixteen in Chapters 1–9, one each in Chapters 12–14, and three in Chapter 18", project)
        self.assertIn("The expanded independent title audit is complete", project)

    def test_study_structure_cli_prints_nonblocking_ledger_pointer(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = study_structure_main()
        self.assertEqual(status, 0)
        self.assertIn(TITLE_AUDIT_POINTER, output.getvalue())
        self.assertIn("report-only", TITLE_AUDIT_POINTER)
        self.assertIn("docs/title-audit.md", TITLE_AUDIT_POINTER)
        self.assertIn("through Chapter 18", TITLE_AUDIT_POINTER)


if __name__ == "__main__":
    unittest.main()
