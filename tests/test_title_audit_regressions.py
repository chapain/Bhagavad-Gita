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
CORRECTED_TITLES = {'1.01–1.03': {'en': 'On the field of dharma: Dhṛtarāṣṭra asks; Duryodhana observes the Pāṇḍava '
                     'army',
               'ne': 'धर्मक्षेत्रमा धृतराष्ट्रको प्रश्न; दुर्योधनले पाण्डव सेनालाई नियाल्छन्',
               'hi': 'धर्मक्षेत्र में धृतराष्ट्र का प्रश्न; दुर्योधन पांडव सेना का निरीक्षण करते '
                     'हैं'},
 '1.37': {'en': 'We should not kill our own kin',
          'ne': 'आफ्ना नातेदारलाई मार्नु हुँदैन',
          'hi': 'अपने कुटुंबियों को नहीं मारना चाहिए'},
 '1.45–1.47': {'en': 'A great sin; better killed unarmed; Arjuna lays down his bow in grief',
               'ne': 'महापाप; निःशस्त्र मारिनु नै बेस; अर्जुन शोकमा धनुष राख्छन्',
               'hi': 'महापाप; निहत्थे मारा जाना बेहतर; अर्जुन शोक में धनुष रख देते हैं'},
 '2.04–2.06': {'en': 'Arjuna cannot bring himself to fight',
               'ne': 'अर्जुन युद्ध गर्न सक्दैनन्',
               'hi': 'अर्जुन युद्ध नहीं कर पाते'},
 '2.22–2.25': {'en': 'Bodies change; the Self remains untouched',
               'ne': 'शरीर फेरिए पनि आत्मा अविकारी रहन्छ',
               'hi': 'शरीर बदलते हैं, आत्मा अविकारी रहती है'},
 '2.60': {'en': 'Turbulent senses carry away even the striving mind',
          'ne': 'चञ्चल इन्द्रियले प्रयत्नशीलको मन पनि तान्छन्',
          'hi': 'चंचल इंद्रियाँ प्रयत्नशील का मन भी हर लेती हैं'},
 '3.16': {'en': 'Who does not follow the wheel lives in vain',
          'ne': 'यो चक्र अनुसरण नगर्ने व्यर्थ बाँच्छ',
          'hi': 'चक्र का अनुसरण न करने वाला व्यर्थ जीता है'},
 '3.32': {'en': 'Those who find fault and do not follow are lost',
          'ne': 'दोष देखेर पालन नगर्ने नष्ट हुन्छन्',
          'hi': 'दोष निकालकर न मानने वाले नष्ट होते हैं'},
 '4.06–4.10': {'en': 'My divine birth and action: knowing them frees',
               'ne': 'मेरो दिव्य जन्म र कर्म जान्दा मुक्ति',
               'hi': 'मेरे दिव्य जन्म और कर्म जानने से मुक्ति'},
 '5.17': {'en': 'Intellect, self and refuge all in that',
          'ne': 'बुद्धि, आत्मा र शरण सबै त्यसैमा',
          'hi': 'बुद्धि, आत्मा और शरण सब उसी में'},
 '5.22': {'en': 'Contact-born pleasures are sources of sorrow',
          'ne': 'सम्पर्कजन्य भोग दुःखका स्रोत हुन्',
          'hi': 'संपर्कजन्य भोग दुःख के स्रोत हैं'},
 '6.29–6.32': {'en': 'See one Self in all; feel their joy and sorrow as your own',
               'ne': 'सबैमा एउटै आत्मा देख; सबैको सुख-दुःख आफ्नै मान',
               'hi': 'सबमें एक ही आत्मा देखो; सबका सुख-दुःख अपना मानो'},
 '7.01–7.03': {'en': 'Hear knowledge and realization; few know me truly',
               'ne': 'ज्ञान र विज्ञान सुन; मलाई यथार्थ जान्ने विरलै',
               'hi': 'ज्ञान और विज्ञान सुनो; मुझे यथार्थ जानने वाले विरले'},
 '9.25': {'en': 'Each reaches the object they worship',
          'ne': 'जसलाई पुज्यो, त्यही पाउँछ',
          'hi': 'जिसे पूजे, उसी को पाता है'},
 '9.30': {'en': 'Even a grave sinner devoted to me is deemed a saint',
          'ne': 'एकनिष्ठ भक्त भए अति दुराचारी पनि साधु मानिन्छ',
          'hi': 'अनन्य भक्त हो तो अति दुराचारी भी साधु माना जाए'},
 '9.32': {'en': 'All who take refuge reach the supreme goal',
          'ne': 'मेरो शरण लिने सबै परम गति पाउँछन्',
          'hi': 'मेरी शरण लेने वाले सब परम गति पाते हैं'},
 '12.17–12.20': {'en': 'Even-minded, faithful devotees are exceedingly dear',
                 'ne': 'समभावी, श्रद्धालु भक्त अत्यन्त प्रिय छन्',
                 'hi': 'समभावी और श्रद्धालु भक्त अत्यन्त प्रिय हैं'},
 '13.29–13.34': {'en': 'Nature acts; the Self illumines all, discernment frees',
                 'ne': 'प्रकृतिले कर्म गर्छ; आत्मा सबैलाई प्रकाशित गर्छ, विवेकले मुक्ति दिन्छ',
                 'hi': 'प्रकृति कर्म करती है; आत्मा सबको प्रकाशित करता है, विवेक मुक्ति देता है'},
 '14.24': {'en': 'Even in pleasure and pain; clod, stone and gold alike',
           'ne': 'सुख-दुःख, माटो-ढुङ्गा-सुनमा समान',
           'hi': 'सुख-दुःख, मिट्टी-पत्थर-सोने में समान'},
 '18.72–18.73': {'en': 'Kṛṣṇa asks; Arjuna answers, ready to act',
                 'ne': 'कृष्ण सोध्नुहुन्छ; अर्जुन कर्म गर्न तत्पर भएर उत्तर दिन्छन्',
                 'hi': 'कृष्ण पूछते हैं; अर्जुन कर्म करने को तत्पर होकर उत्तर देते हैं'},
 '18.17': {'en': 'Ego-free, he neither kills nor is bound',
           'ne': 'अहङ्कारमुक्त, मारे पनि न मार्ने, न बाँधिने',
           'hi': 'अहंकार-मुक्त, मारकर भी न मारता, न बँधता'},
 '18.19–18.22': {'en': 'Threefold knowledge: unity, diversity, or a part mistaken for the whole',
                 'ne': 'त्रिविध ज्ञान: एकत्व, अनेकत्व वा अंशलाई सम्पूर्ण ठान्नु',
                 'hi': 'त्रिविध ज्ञान: एकत्व, अनेकता या अंश को ही पूर्ण मानना'}}

FOLLOWUP_TITLE_REVISIONS = {'1.14–1.19': {'en': 'The Pāṇḍava conches shatter Kaurava hearts',
               'ne': 'पाण्डवहरूको शङ्खनादले कौरवहरूको हृदय चिरिदिन्छ',
               'hi': 'पांडवों का शंखनाद कौरवों के हृदय विदीर्ण करता है'},
 '2.07–2.10': {'en': 'Arjuna takes refuge as Kṛṣṇa’s disciple; Kṛṣṇa begins to teach',
               'ne': 'अर्जुन शिष्य बनेर कृष्णको शरणमा पर्छन्; कृष्णले उपदेश दिन थाल्नुहुन्छ',
               'hi': 'अर्जुन शिष्य बनकर कृष्ण की शरण लेते हैं; कृष्ण उपदेश देने लगते हैं'},
 '2.14–2.15': {'en': 'Endure pleasure and pain; the steady are fit for immortality',
               'ne': 'क्षणिक सुख-दुःख सहन गर; धीर अमरत्वका लागि योग्य',
               'hi': 'क्षणिक सुख-दुःख सहो; धीर अमरत्व के योग्य'},
 '2.42–2.46': {'en': 'Rise beyond desire for Vedic rewards',
               'ne': 'वेदमा बताइएका फलको लोभभन्दा माथि उठ',
               'hi': 'वेदों में बताए गए फलों के लोभ से ऊपर उठो'},
 '2.51–2.53': {'en': 'Renounce action’s fruits; cross delusion and stand firm in samādhi',
               'ne': 'कर्मफल त्याग; मोह पार गर, बुद्धिलाई समाधिमा स्थिर राख',
               'hi': 'कर्मफल त्यागो; मोह पार कर बुद्धि को समाधि में स्थिर रखो'},
 '3.33–3.35': {'en': 'Nature, attraction and aversion; follow your own dharma',
               'ne': 'प्रकृति, राग र द्वेष; आफ्नै स्वधर्ममा चल',
               'hi': 'प्रकृति, राग और द्वेष; अपने स्वधर्म पर चलो'},
 '4.19–4.23': {'en': 'Actions free of attachment dissolve',
               'ne': 'आसक्तिरहित कर्म विलीन हुन्छ',
               'hi': 'आसक्तिरहित कर्म विलीन हो जाते हैं'},
 '4.33–4.36': {'en': 'The sacrifice of knowledge; learn from seers of truth',
               'ne': 'ज्ञानयज्ञ; तत्त्वदर्शीहरूबाट सिक',
               'hi': 'ज्ञानयज्ञ; तत्त्वदर्शियों से सीखो'},
 '6.24–6.28': {'en': 'Abandon desire; return the wandering mind; find joy in Brahman',
               'ne': 'कामना त्याग; भड्किने मन फर्काऊ; ब्रह्ममा आनन्द पाऊ',
               'hi': 'कामना त्यागो; भटकते मन को लौटाओ; ब्रह्म में आनंद पाओ'},
 '6.35–6.36': {'en': 'Practice and dispassion steady the mind; self-mastery makes yoga possible',
               'ne': 'अभ्यास र वैराग्यले मन वशमा आउँछ; आत्मसंयमले योग सम्भव हुन्छ',
               'hi': 'अभ्यास और वैराग्य से मन वश में आता है; आत्मसंयम से योग संभव है'},
 '7.12–7.15': {'en': 'My guṇas delude; refuge crosses māyā, but evildoers turn away',
               'ne': 'तीन गुणले मोहित जगत्; शरण पर्नेले माया तर्छन्, दुष्कर्मी विमुख हुन्छन्',
               'hi': 'तीन गुणों से जगत मोहित; शरणागत माया तरते हैं, दुष्कर्मी विमुख रहते हैं'},
 '7.24–7.27': {'en': 'My supreme nature is veiled by yoga-māyā; the deluded do not know me',
               'ne': 'योगमायाले मेरो परम स्वरूप छोप्छ; मोहितहरूले मलाई चिन्दैनन्',
               'hi': 'योगमाया मेरे परम स्वरूप को ढकती है; मोहित मुझे नहीं जानते'},
 '10.08–10.11': {'en': 'To the devoted I give wisdom; my lamp dispels darkness',
                 'ne': 'भक्तलाई बुद्धियोग दिन्छु; ज्ञानको दीपले अन्धकार हटाउँछु',
                 'hi': 'भक्तों को बुद्धियोग देता हूँ; ज्ञानदीप से अंधकार मिटाता हूँ'},
 '10.39–10.42': {'en': 'One seed, endless glories; I sustain the world with one part',
                 'ne': 'एउटै बीज, अनन्त विभूति; आफ्नै एक अंशले जगत् धान्छु',
                 'hi': 'एक बीज, अनंत विभूतियाँ; अपने एक अंश से जगत को धारण करता हूँ'},
 '11.41–11.44': {'en': 'Arjuna asks forgiveness for joking and acting too familiarly with Kṛṣṇa',
                 'ne': 'मित्र ठानेर गरेका ठट्टा र घनिष्ठ व्यवहारका लागि अर्जुन क्षमा माग्छन्',
                 'hi': 'मित्र समझकर किए मज़ाक और घनिष्ठ व्यवहार के लिए अर्जुन क्षमा माँगते हैं'},
 '12.03–12.05': {'en': 'The unmanifest path also leads to me, but is harder',
                 'ne': 'अव्यक्तको उपासनाबाट पनि मलाई प्राप्त गर्न सकिन्छ, तर त्यो कठिन छ',
                 'hi': 'अव्यक्त की उपासना से भी मुझे पाया जा सकता है, पर यह कठिन है'},
 '12.06–12.08': {'en': 'Offer your work and fix your mind on me',
                 'ne': 'कर्म अर्पण गर र मन ममा लगाऊ',
                 'hi': 'कर्म अर्पित करो और मन मुझमें लगाओ'},
 '12.13–12.16': {'en': 'My dear devotee: friendly, compassionate and steady',
                 'ne': 'मलाई प्रिय भक्त: मैत्रीपूर्ण, करुणामय र स्थिर',
                 'hi': 'मेरे प्रिय भक्त: मैत्रीपूर्ण, करुणामय और स्थिर'},
 '13.01–13.06': {'en': 'The body is the field; I am the knower in every field',
                 'ne': 'यो शरीर क्षेत्र हो; म सबै क्षेत्रमा क्षेत्रज्ञ हुँ',
                 'hi': 'यह शरीर क्षेत्र है; मैं सभी क्षेत्रों में क्षेत्रज्ञ हूँ'},
 '14.01–14.04': {'en': 'Supreme knowledge: great Brahman is the womb; I give the seed',
                 'ne': 'परम ज्ञान: महद्ब्रह्म गर्भ हो; म बीज रोप्छु',
                 'hi': 'परम ज्ञान: महद्ब्रह्म गर्भ है; मैं बीज डालता हूँ'},
 '18.01–18.06': {'en': 'Arjuna asks about sannyāsa and tyāga; Kṛṣṇa says never abandon purifying '
                       'acts',
                 'ne': 'अर्जुनले संन्यास र त्यागबारे सोध्छन्; कृष्णले शुद्ध पार्ने कर्म कहिल्यै '
                       'नत्याग्न भन्नुहुन्छ',
                 'hi': 'अर्जुन संन्यास और त्याग के बारे में पूछते हैं; कृष्ण कहते हैं कि शुद्ध '
                       'करने वाले कर्म कभी न छोड़ें'},
 '18.61–18.63': {'en': 'The Lord in every heart: take refuge in him, then choose',
                 'ne': 'सबैको हृदयमा प्रभु: उहाँको शरण पर, सोचेर निर्णय गर',
                 'hi': 'सबके हृदय में प्रभु: उनकी शरण लो, सोचो और फिर चुनो'},
 '18.74–18.78': {'en': 'Sañjaya rejoices: where Kṛṣṇa and Arjuna stand, victory abides',
                 'ne': 'सञ्जय हर्षित हुन्छन्: जहाँ कृष्ण र अर्जुन छन्, त्यहाँ विजय हुन्छ',
                 'hi': 'संजय हर्षित होते हैं: जहाँ कृष्ण और अर्जुन हैं, वहाँ विजय है'}}


OWNER_REVIEWED_THEME_TITLES = {'1.10–1.11': {'en': 'Duryodhana compares army strength and orders Bhīṣma protected',
               'ne': 'दुर्योधन दुवै सेनाको बल तुलना गर्छन् र भीष्मको रक्षा गर्न भन्छन्',
               'hi': 'दुर्योधन दोनों सेनाओं की शक्ति की तुलना कर भीष्म की रक्षा का आदेश देते हैं'},
 '8.01–8.04': {'en': 'Arjuna asks; Kṛṣṇa defines Brahman, the self, action, and other principles',
               'ne': 'अर्जुनका प्रश्न; कृष्ण ब्रह्म, अध्यात्म, कर्म र अन्य तत्त्वको अर्थ '
                     'बताउनुहुन्छ',
               'hi': 'अर्जुन के प्रश्न; कृष्ण ब्रह्म, अध्यात्म, कर्म और अन्य तत्त्वों का अर्थ '
                     'बताते हैं'},
 '9.01–9.03': {'en': 'Royal knowledge and secret: without faith, one cannot reach me',
               'ne': 'राजविद्या र राजगुह्य: श्रद्धाविना मलाई प्राप्त गर्न सकिँदैन',
               'hi': 'राजविद्या और राजगुह्य: श्रद्धा बिना मुझ तक नहीं पहुँचा जा सकता'},
 '9.04–9.06': {'en': 'All beings rest in me; I am not confined to them',
               'ne': 'सबै प्राणी ममा छन्, तर म तिनमा सीमित छैन',
               'hi': 'सब प्राणी मुझमें स्थित हैं, पर मैं उनमें सीमित नहीं हूँ'},
 '9.07–9.10': {'en': 'At dissolution beings return to my nature; under my direction, nature '
                     'creates anew',
               'ne': 'प्रलयमा प्राणी मेरो प्रकृतिमा लीन; मेरै अध्यक्षतामा प्रकृतिले फेरि सृष्टि '
                     'गर्छ',
               'hi': 'प्रलय में प्राणी मेरी प्रकृति में लीन; मेरी अध्यक्षता में प्रकृति फिर सृष्टि '
                     'करती है'},
 '9.26–9.29': {'en': 'I accept a leaf offered with devotion; offer all your acts to me',
               'ne': 'भक्तिले चढाएको पात पनि स्वीकार्छु; सबै कर्म मलाई अर्पण गर',
               'hi': 'भक्ति से अर्पित पत्ता भी स्वीकारता हूँ; सब कर्म मुझे अर्पित करो'},
 '10.01–10.03': {'en': 'Hear my supreme word: I am unborn and beginningless',
                 'ne': 'मेरो परम वचन सुन: म अजन्मा र अनादि हुँ',
                 'hi': 'मेरा परम वचन सुनो: मैं अजन्मा और अनादि हूँ'},
 '10.19–10.23': {'en': 'My chief glories: from the Self within to Meru',
                 'ne': 'प्रमुख विभूतिहरू: अन्तरात्मादेखि मेरुसम्म',
                 'hi': 'मेरी प्रमुख विभूतियाँ: अंतरात्मा से मेरु तक'},
 '10.27–10.31': {'en': 'Among beings and the powers of nature, I am the foremost',
                 'ne': 'प्राणी र प्रकृतिका शक्तिहरूमध्ये म नै श्रेष्ठ हुँ',
                 'hi': 'प्राणियों और प्रकृति की शक्तियों में मैं ही श्रेष्ठ हूँ'},
 '17.08–17.10': {'en': 'Threefold food: nourishing, spicy, or stale',
                 'ne': 'त्रिविध आहार: पोषक, तीखो वा बासी',
                 'hi': 'त्रिविध आहार: पोषक, तीखा या बासी'},
 '17.11–17.13': {'en': 'Threefold sacrifice: duty, reward-seeking, or disregard for rule',
                 'ne': 'त्रिविध यज्ञ: कर्तव्य, फलाकाङ्क्षा वा विधिविहीनता',
                 'hi': 'त्रिविध यज्ञ: कर्तव्य, फलाकांक्षा या विधिहीनता'},
 '17.17–17.19': {'en': 'Three guṇa-based kinds of austerity: without desire for reward, for '
                       'display, or harmful',
                 'ne': 'गुणअनुसार तपका तीन प्रकार: फलको इच्छाविना, देखावाका लागि वा हानिकारक',
                 'hi': 'गुणों के अनुसार तप के तीन प्रकार: फल की इच्छा से रहित, दिखावे के लिए या '
                       'हानिकारक'},
 '17.20–17.22': {'en': 'Threefold giving: without expected return, for reward, or in contempt',
                 'ne': 'त्रिविध दान: प्रतिफलको अपेक्षाविना, फलको आशाले वा तिरस्कारपूर्वक',
                 'hi': 'त्रिविध दान: प्रतिफल की अपेक्षा बिना, फल की इच्छा से या तिरस्कारपूर्वक'},
 '18.23–18.25': {'en': 'Threefold action: duty, desire, or delusion',
                 'ne': 'त्रिविध कर्म: कर्तव्य, कामना वा मोह',
                 'hi': 'त्रिविध कर्म: कर्तव्य, कामना या मोह'},
 '18.26–18.28': {'en': 'Threefold agent: detached, attached, or heedless',
                 'ne': 'त्रिविध कर्ता: अनासक्त, आसक्त वा प्रमादी',
                 'hi': 'त्रिविध कर्ता: अनासक्त, आसक्त या प्रमादी'},
 '18.29–18.32': {'en': 'Threefold intellect: clear, clouded, or inverted',
                 'ne': 'त्रिविध बुद्धि: स्पष्ट, भ्रमित वा उल्टो',
                 'hi': 'त्रिविध बुद्धि: स्पष्ट, भ्रमित या उलटी'},
 '18.33–18.35': {'en': 'Threefold resolve: steady in yoga, fruit-bound, or deluded',
                 'ne': 'त्रिविध धृति: योगमा स्थिर, फलमा आसक्त वा मोहग्रस्त',
                 'hi': 'त्रिविध धृति: योग में स्थिर, फल में आसक्त या मोहग्रस्त'},
 '18.36–18.39': {'en': 'Threefold happiness: poison to nectar, nectar to poison, or delusion',
                 'ne': 'त्रिविध सुख: विषबाट अमृत, अमृतबाट विष, वा मोह',
                 'hi': 'त्रिविध सुख: विष से अमृत, अमृत से विष, या मोह'},
 '4.13–4.14': {'en': 'I formed the fourfold order by qualities and action, yet remain unbound',
               'ne': 'गुण र कर्मअनुसार चार वर्ण रचेँ, तर म अलिप्त छु',
               'hi': 'गुण और कर्म के अनुसार चार वर्ण रचे, फिर भी मैं अलिप्त हूँ'},
 '7.12–7.15': {'en': 'My guṇas delude; refuge crosses māyā, but evildoers turn away',
               'ne': 'तीन गुणले मोहित जगत्; शरण पर्नेले माया तर्छन्, दुष्कर्मी विमुख हुन्छन्',
               'hi': 'तीन गुणों से जगत मोहित; शरणागत माया तरते हैं, दुष्कर्मी विमुख रहते हैं'},
 '9.13–9.15': {'en': 'Great souls worship me; others worship me in many ways',
               'ne': 'महात्माहरू मेरो भजन गर्छन्; अरूले पनि अनेक रूपमा मलाई पुज्छन्',
               'hi': 'महात्मा मेरा भजन करते हैं; दूसरे भी अनेक रूपों में मेरी उपासना करते हैं'},
 '11.41–11.44': {'en': 'Arjuna asks forgiveness for joking and acting too familiarly with Kṛṣṇa',
                 'ne': 'मित्र ठानेर गरेका ठट्टा र घनिष्ठ व्यवहारका लागि अर्जुन क्षमा माग्छन्',
                 'hi': 'मित्र समझकर किए मज़ाक और घनिष्ठ व्यवहार के लिए अर्जुन क्षमा माँगते हैं'},
 '13.26–13.28': {'en': 'All beings arise from field-knower union; see the imperishable in all',
                 'ne': 'क्षेत्र र क्षेत्रज्ञको संयोगबाट सबै प्राणी उत्पन्न हुन्छन्; सबैमा '
                       'अविनाशीलाई देख',
                 'hi': 'क्षेत्र और क्षेत्रज्ञ के संयोग से सब प्राणी उत्पन्न होते हैं; सबमें '
                       'अविनाशी को देखो'},
 '16.06–16.10': {'en': 'The demoniac view denies truth and breeds destructive conduct',
                 'ne': 'आसुरी दृष्टिले सत्य नकार्छ र विनाशकारी आचरण जन्माउँछ',
                 'hi': 'आसुरी दृष्टि सत्य को नकारती है और विनाशकारी आचरण को जन्म देती है'},
 '17.14–17.16': {'en': 'Three forms of austerity: bodily, verbal, and mental',
                 'ne': 'तपका तीन रूप: शारीरिक, वाचिक र मानसिक',
                 'hi': 'तप के तीन रूप: शारीरिक, वाचिक और मानसिक'},
 '18.18–18.18': {'en': 'Action: three prompting factors and three components',
                 'ne': 'कर्म: यसका तीन प्रेरक तत्त्व र तीन घटक',
                 'hi': 'कर्म: इसके तीन प्रेरक तत्त्व और तीन घटक'},
 '18.19–18.22': {'en': 'Threefold knowledge: unity, diversity, or a part mistaken for the whole',
                 'ne': 'त्रिविध ज्ञान: एकत्व, अनेकत्व वा अंशलाई सम्पूर्ण ठान्नु',
                 'hi': 'त्रिविध ज्ञान: एकत्व, अनेकता या अंश को ही पूर्ण मानना'},
 '18.40–18.44': {'en': 'Duties of the four orders arise from their nature and qualities',
                 'ne': 'चार वर्णका कर्तव्य तिनको स्वभाव र गुणअनुसार हुन्छन्',
                 'hi': 'चार वर्णों के कर्तव्य उनके स्वभाव और गुणों के अनुसार होते हैं'}}


# Full trilingual parity review, 2026-12-12. Corrections are pinned independently
# from source and also recorded in the audit ledger.
TRILINGUAL_PARITY_REVISIONS = {'1.10–1.11': {'en': 'Duryodhana compares army strength and orders Bhīṣma protected',
               'ne': 'दुर्योधन दुवै सेनाको बल तुलना गर्छन् र भीष्मको रक्षा गर्न भन्छन्',
               'hi': 'दुर्योधन दोनों सेनाओं की शक्ति की तुलना कर भीष्म की रक्षा का आदेश देते हैं'},
 '1.20–1.25': {'en': 'Arjuna asks whom he must fight; Kṛṣṇa halts before Bhīṣma and Droṇa',
               'ne': 'अर्जुन आफूले लड्नुपर्नेहरू हेर्न चाहन्छन्; कृष्ण भीष्म-द्रोणसामु रथ '
                     'रोक्नुहुन्छ',
               'hi': 'अर्जुन देखना चाहते हैं कि किससे लड़ना है; कृष्ण भीष्म-द्रोण के सामने रथ '
                     'रोकते हैं'},
 '2.14–2.15': {'en': 'Endure pleasure and pain; the steady are fit for immortality',
               'ne': 'क्षणिक सुख-दुःख सहन गर; धीर अमरत्वका लागि योग्य',
               'hi': 'क्षणिक सुख-दुःख सहो; धीर अमरत्व के योग्य'},
 '2.31–2.33': {'en': 'A kṣatriya’s duty; abandoning dharma brings sin',
               'ne': 'क्षत्रियको कर्तव्य र धर्म छाड्दाको पाप',
               'hi': 'क्षत्रिय का कर्तव्य और धर्म छोड़ने का पाप'},
 '2.42–2.46': {'en': 'Rise beyond desire for Vedic rewards',
               'ne': 'वेदमा बताइएका फलको लोभभन्दा माथि उठ',
               'hi': 'वेदों में बताए गए फलों के लोभ से ऊपर उठो'},
 '3.14–3.16': {'en': 'The sacrifice wheel sustains life; those who ignore it live in vain',
               'ne': 'यज्ञचक्रले जीवन धान्छ—नमान्ने व्यर्थ बाँच्छ',
               'hi': 'यज्ञचक्र जीवन चलाता है—न मानने वाला व्यर्थ जीता है'},
 '3.31–3.32': {'en': 'Following this teaching frees; rejecting it brings ruin',
               'ne': 'यस उपदेशको पालनले मुक्ति; नमान्दा पतन',
               'hi': 'इस उपदेश के पालन से मुक्ति; न मानने से पतन'},
 '4.29–4.32': {'en': 'Breath and food restraint as sacrifice; all sacrifices arise from action',
               'ne': 'प्राण र आहारसंयमको यज्ञ; सबै यज्ञ कर्मबाट उत्पन्न हुन्छन्',
               'hi': 'प्राण और आहार-संयम के यज्ञ; सब यज्ञ कर्म से उत्पन्न होते हैं'},
 '5.01–5.05': {'en': 'Sannyāsa or karma-yoga? Both lead to the highest good',
               'ne': 'संन्यास कि कर्मयोग? दुवैले परम कल्याणमा पुर्\u200dयाउँछन्',
               'hi': 'संन्यास या कर्मयोग? दोनों परम कल्याण तक पहुँचाते हैं'},
 '5.24–5.26': {'en': 'Inner light, welfare of all, and Brahman-nirvāṇa',
               'ne': 'भित्री प्रकाश, लोकहित र ब्रह्मनिर्वाण',
               'hi': 'भीतरी प्रकाश, लोकहित और ब्रह्मनिर्वाण'},
 '6.07–6.09': {'en': 'Self-mastery: equal in joy and pain, clod, stone, gold, friend, foe',
               'ne': 'आत्मजयीको समदृष्टि: सुख-दुःख, माटो-ढुङ्गा-सुन र मित्र-शत्रुमा समान',
               'hi': 'आत्मजयी की समदृष्टि: सुख-दुःख, मिट्टी-पत्थर-सोना और मित्र-शत्रु में सम'},
 '6.10–6.15': {'en': 'Meditation: solitude, posture, focus, and supreme peace',
               'ne': 'ध्यानको विधि: एकान्त, आसन, एकाग्रता र परम शान्ति',
               'hi': 'ध्यान की विधि: एकांत, आसन, एकाग्रता और परम शांति'},
 '7.08–7.11': {'en': 'Taste in water, sun and moon’s light, all beings’ eternal seed, desire '
                     'aligned with dharma',
               'ne': 'जलमा रस, सूर्य-चन्द्रमा प्रभा, सबै प्राणीको सनातन बीज र धर्मअनुकूल कामना',
               'hi': 'जल में रस, सूर्य-चंद्र में प्रभा, सब प्राणियों का सनातन बीज और धर्म के '
                     'अनुकूल कामना'},
 '7.12–7.15': {'en': 'My guṇas delude; refuge crosses māyā, but evildoers turn away',
               'ne': 'तीन गुणले मोहित जगत्; शरण पर्नेले माया तर्छन्, दुष्कर्मी विमुख हुन्छन्',
               'hi': 'तीन गुणों से जगत मोहित; शरणागत माया तरते हैं, दुष्कर्मी विमुख रहते हैं'},
 '7.16–7.19': {'en': 'Four kinds of devotees; the wise who know Vāsudeva is all are dearest to me',
               'ne': 'चार प्रकारका भक्त; वासुदेव नै सबै हुन् भनी जान्ने ज्ञानी मलाई अति प्रिय छन्',
               'hi': 'चार प्रकार के भक्त; वासुदेव ही सब हैं यह जानने वाले ज्ञानी मुझे अति प्रिय '
                     'हैं'},
 '7.28–7.30': {'en': 'Freed from duality’s delusion, the steadfast know me even at death',
               'ne': 'द्वन्द्वमोहबाट मुक्त दृढव्रतीले मृत्युकालमा पनि मलाई चिन्छन्',
               'hi': 'द्वंद्वमोह से मुक्त दृढ़व्रती मृत्यु के समय भी मुझे जानते हैं'},
 '8.01–8.04': {'en': 'Arjuna asks; Kṛṣṇa defines Brahman, the self, action, and other principles',
               'ne': 'अर्जुनका प्रश्न; कृष्ण ब्रह्म, अध्यात्म, कर्म र अन्य तत्त्वको अर्थ '
                     'बताउनुहुन्छ',
               'hi': 'अर्जुन के प्रश्न; कृष्ण ब्रह्म, अध्यात्म, कर्म और अन्य तत्त्वों का अर्थ '
                     'बताते हैं'},
 '9.22–9.25': {'en': 'I bear my devotees’ yoga-kṣema; each reaches whom they worship',
               'ne': 'म आफ्ना भक्तको योगक्षेम वहन गर्छु; जसलाई पुज्छन् उसैलाई पाउँछन्',
               'hi': 'मैं अपने भक्तों का योगक्षेम वहन करता हूँ; जिसे पूजते हैं उसे पाते हैं'},
 '10.24–10.26': {'en': 'Glories among priests, in Om, and in nature',
                 'ne': 'पुरोहित, ओम् र प्रकृतिमा विभूतिहरू',
                 'hi': 'पुरोहितों, ओम् और प्रकृति में विभूतियाँ'},
 '11.01–11.04': {'en': 'Arjuna asks to see the cosmic form',
                 'ne': 'अर्जुन विश्वरूप देखाउन आग्रह गर्छन्',
                 'hi': 'अर्जुन विश्वरूप दिखाने का अनुरोध करते हैं'},
 '11.41–11.44': {'en': 'Arjuna asks forgiveness for joking and acting too familiarly with Kṛṣṇa',
                 'ne': 'मित्र ठानेर गरेका ठट्टा र घनिष्ठ व्यवहारका लागि अर्जुन क्षमा माग्छन्',
                 'hi': 'मित्र समझकर किए मज़ाक और घनिष्ठ व्यवहार के लिए अर्जुन क्षमा माँगते हैं'},
 '13.07–13.11': {'en': 'Conduct and qualities declared to be knowledge',
                 'ne': 'ज्ञान भनिएका आचरण र गुणहरू',
                 'hi': 'ज्ञान कहलाने वाले आचरण और गुण'},
 '13.24–13.25': {'en': 'Paths to realize the Self; faithful listening leads beyond death',
                 'ne': 'आत्मदर्शनका मार्ग—श्रद्धापूर्वक सुन्दा पनि मृत्यु पार हुन्छ',
                 'hi': 'आत्मदर्शन के मार्ग—श्रद्धापूर्वक सुनने पर भी मृत्यु पार होती है'},
 '13.26–13.28': {'en': 'All beings arise from field-knower union; see the imperishable in all',
                 'ne': 'क्षेत्र र क्षेत्रज्ञको संयोगबाट सबै प्राणी उत्पन्न हुन्छन्; सबैमा '
                       'अविनाशीलाई देख',
                 'hi': 'क्षेत्र और क्षेत्रज्ञ के संयोग से सब प्राणी उत्पन्न होते हैं; सबमें '
                       'अविनाशी को देखो'},
 '15.05–15.06': {'en': 'Freed from pride, delusion, and attachment, the wise reach the abode of no '
                       'return',
                 'ne': 'मान, मोह र आसक्तिबाट मुक्त ज्ञानी नफर्किने परमधाम पुग्छन्',
                 'hi': 'मान, मोह और आसक्ति से मुक्त ज्ञानी न लौटने वाला परमधाम पाते हैं'},
 '16.17–16.20': {'en': 'Showy sacrifice and hatred deepen the fall',
                 'ne': 'दम्भपूर्ण यज्ञ र द्वेषले अधोगति बढ्छ',
                 'hi': 'दंभपूर्ण यज्ञ और द्वेष अधोगति गहरा करते हैं'},
 '17.08–17.10': {'en': 'Threefold food: nourishing, spicy, or stale',
                 'ne': 'त्रिविध आहार: पोषक, तीखो वा बासी',
                 'hi': 'त्रिविध आहार: पोषक, तीखा या बासी'},
 '17.11–17.13': {'en': 'Threefold sacrifice: duty, reward-seeking, or disregard for rule',
                 'ne': 'त्रिविध यज्ञ: कर्तव्य, फलाकाङ्क्षा वा विधिविहीनता',
                 'hi': 'त्रिविध यज्ञ: कर्तव्य, फलाकांक्षा या विधिहीनता'},
 '17.20–17.22': {'en': 'Threefold giving: without expected return, for reward, or in contempt',
                 'ne': 'त्रिविध दान: प्रतिफलको अपेक्षाविना, फलको आशाले वा तिरस्कारपूर्वक',
                 'hi': 'त्रिविध दान: प्रतिफल की अपेक्षा बिना, फल की इच्छा से या तिरस्कारपूर्वक'},
 '18.18–18.18': {'en': 'Action: three prompting factors and three components',
                 'ne': 'कर्म: यसका तीन प्रेरक तत्त्व र तीन घटक',
                 'hi': 'कर्म: इसके तीन प्रेरक तत्त्व और तीन घटक'},
 '18.26–18.28': {'en': 'Threefold agent: detached, attached, or heedless',
                 'ne': 'त्रिविध कर्ता: अनासक्त, आसक्त वा प्रमादी',
                 'hi': 'त्रिविध कर्ता: अनासक्त, आसक्त या प्रमादी'},
 '18.33–18.35': {'en': 'Threefold resolve: steady in yoga, fruit-bound, or deluded',
                 'ne': 'त्रिविध धृति: योगमा स्थिर, फलमा आसक्त वा मोहग्रस्त',
                 'hi': 'त्रिविध धृति: योग में स्थिर, फल में आसक्त या मोहग्रस्त'},
 '18.36–18.39': {'en': 'Threefold happiness: poison to nectar, nectar to poison, or delusion',
                 'ne': 'त्रिविध सुख: विषबाट अमृत, अमृतबाट विष, वा मोह',
                 'hi': 'त्रिविध सुख: विष से अमृत, अमृत से विष, या मोह'}}


# Fresh trilingual verse-title parity review, 2026-12-12.
TRILINGUAL_PARITY_VERSE_REVISIONS = {'2.67': {'en': 'Wind-driven senses sweep away the mind’s wisdom',
          'ne': 'इन्द्रिय पछ्याउने मनले बुद्धि हावाले डुङ्गा बगाएझैँ बगाउँछ',
          'hi': 'इंद्रियों के पीछे मन बुद्धि को हवा से बहती नाव की तरह बहा लेता है'},
 '4.24': {'en': 'The ladle, oblation, fire and offerer are all Brahman',
          'ne': 'आहुति-साधन, हवि, अग्नि र आहुति दिने सबै ब्रह्म हुन्',
          'hi': 'आहुति का साधन, हवि, अग्नि और आहुति देने वाला सब ब्रह्म हैं'},
 '8.08': {'en': 'Practice and focused mind reach the supreme Person',
          'ne': 'अभ्यासयुक्त अविचल मनले चिन्तन गरी परम पुरुषलाई पाउँछ',
          'hi': 'अभ्यास से अविचल मन से चिंतन कर परम पुरुष को पाता है'},
 '9.15': {'en': 'Knowledge-sacrifice: worship as one, distinct and many',
          'ne': 'अरूले ज्ञानयज्ञद्वारा मलाई एक, पृथक् र अनेक रूपमा पुज्छन्',
          'hi': 'अन्य ज्ञानयज्ञ से मुझे एक, पृथक् और अनेक रूपों में पूजते हैं'},
 '9.30': {'en': 'Even a grave sinner devoted to me is deemed a saint',
          'ne': 'एकनिष्ठ भक्त भए अति दुराचारी पनि साधु मानिन्छ',
          'hi': 'अनन्य भक्त हो तो अति दुराचारी भी साधु माना जाए'},
 '11.27': {'en': 'Warriors rush into mouths; heads crushed by teeth',
           'ne': 'योद्धा तपाईंका मुखमा पस्छन्; कतिका शिर दाँतमा पिसिन्छन्',
           'hi': 'योद्धा आपके मुखों में जाते हैं; कुछ के सिर दाँतों में पिसते हैं'},
 '14.15': {'en': 'Rajas: rebirth among action-bound; tamas among deluded',
           'ne': 'रजमा मरे कर्मासक्तमा, तममा मरे मूढयोनिमा जन्म हुन्छ',
           'hi': 'रज में मरने पर कर्मासक्तों में, तम में मूढ़ योनि में जन्म होता है'},
 '14.18': {'en': 'Sāttvic rise; rājasic stay midway; tāmasic descend',
           'ne': 'सात्त्विक माथि, राजस बीचमा, तामस तल जान्छन्',
           'hi': 'सात्त्विक ऊपर, राजस बीच में, तामस नीचे जाता है'},
 '15.13': {'en': 'I sustain earth’s beings; as moon, nourish plants',
           'ne': 'पृथ्वीमा प्राणी धारण गर्छु र चन्द्र भई वनस्पति पोषण गर्छु',
           'hi': 'पृथ्वी में प्राणी थामता हूँ, चंद्र बन वनस्पति पोषता हूँ'},
 '16.10': {'en': 'Insatiable desire and hypocrisy drive impure resolves',
           'ne': 'अतृप्त काम र दम्भले उनीहरू अशुद्ध सङ्कल्प गर्छन्',
           'hi': 'अतृप्त काम और दम्भ से वे अशुद्ध संकल्प करते हैं'},
 '17.08': {'en': 'Sāttvic favor food that builds health and strength',
           'ne': 'सात्त्विकलाई आरोग्य र बल बढाउने आहार प्रिय',
           'hi': 'सात्त्विकों को आरोग्य और बल बढ़ाने वाला आहार प्रिय'},
 '17.20': {'en': 'Sāttvic gift: worthy, right time/place, no return',
           'ne': 'प्रतिफल नचाहेर उचित पात्र र कालमा दान सात्त्विक',
           'hi': 'प्रतिफल न चाह उचित पात्र और काल में दान सात्त्विक'},
 '17.22': {'en': 'Tāmasic gift: unworthy, wrong time/place, no respect',
           'ne': 'अयोग्यलाई गलत ठाउँ र समयमा, अनादरपूर्वक दिइएको दान तामस',
           'hi': 'अयोग्य पात्र को गलत स्थान और समय पर अनादरपूर्वक दिया दान तामस है'},
 '18.18': {'en': 'Action: three prompting factors and three constituents',
           'ne': 'कर्मका तीन प्रेरक तत्त्व र तीन घटक',
           'hi': 'कर्म के तीन प्रेरक तत्त्व और तीन घटक'},
 '18.32': {'en': 'Tāmasic intellect sees wrong as right, all reversed',
           'ne': 'तामस बुद्धिले अधर्मलाई धर्म र सबै उल्टो देख्छ',
           'hi': 'तामस बुद्धि अधर्म को धर्म और सब उल्टा देखती है'},
 '18.64': {'en': 'Hear again my deepest secret—you are dearly loved',
           'ne': 'मेरो परमगुह्य वचन फेरि सुन—तिमी मलाई अति प्रिय छौ',
           'hi': 'मेरा परमगुह्य वचन फिर सुन—तू मुझे अति प्रिय है'},
 '18.75': {'en': 'By Vyāsa’s grace I heard this secret yoga from Kṛṣṇa',
           'ne': 'व्यासकृपाले योगेश्वर कृष्णकै मुखबाट यो गुह्य योग सुनेँ',
           'hi': 'व्यासकृपा से योगेश्वर कृष्ण के मुख से यह गुह्य योग सुना'},
 '18.78': {'en': 'Kṛṣṇa and Arjuna: fortune, victory, glory, firm rule',
           'ne': 'जहाँ कृष्ण र अर्जुन छन्: श्री, विजय, विभूति र ध्रुव नीति',
           'hi': 'जहाँ कृष्ण और अर्जुन हैं: श्री, विजय, विभूति और अटल नीति'}}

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
    def test_contextual_word_gloss_repairs_remain_trilingual(self):
        expected = {
            "1.04": {
                "bhīma": ["Bhīma", "भीम", "भीम"],
                "samāḥ": ["equal to", "समान", "के समान"],
            },
            "1.07": {"bravīmi": ["I tell", "बताउँछु", "बताता हूँ"]},
            "1.21": {
                "senayoḥ": ["of the armies", "सेनाको", "सेनाओं के"],
                "ubhayoḥ": ["both", "दुवै", "दोनों"],
                "madhye": ["in the midst", "बीचमा", "बीच"],
            },
            "1.23": {
                "priya": ["to please", "खुसी पार्न", "प्रसन्न करने"],
                "cikīrṣavaḥ": ["desiring", "चाहनेहरू", "प्रसन्न करने के लिए"],
            },
            "1.24": {
                "senayoḥ": ["of the armies", "सेनाको", "सेनाओं के"],
                "ubhayoḥ": ["both", "दुवै", "दोनों"],
                "madhye": ["in the midst", "बीचमा", "बीच"],
            },
            "1.27": {
                "senayoḥ": ["in the armies", "सेनामा", "सेनाओं में"],
                "ubhayoḥ": ["both", "दुवै", "दोनों"],
            },
            "1.30": {"avasthātum": ["to stand", "उभिरहन (उभिन)", "खड़ा रह"]},
            "1.33": {
                "yeṣām": ["for whose", "जसका", "जिनके"],
                "arthe": ["sake", "लागि", "लिए"],
            },
            "1.46": {"pratīkāram": ["resistance", "प्रतिरोध", "प्रतिरोध"]},
            "2.10": {
                "senayoḥ": ["of the armies", "सेनाको", "सेनाओं के"],
                "ubhayoḥ": ["both", "दुवै", "दोनों"],
                "madhye": ["in the midst", "बीचमा", "बीच"],
            },
            "2.35": {"yeṣām": ["by whom", "जसले", "उनकी दृष्टि में"]},
            "2.47": {"bhūḥ": ["be", "बन", "बन"]},
            "3.01": {
                "te": ["by you", "तपाईंको", "आपकी"],  # bracketed दृष्टि removed 2026-12-31: it duplicated matā's gloss
                "matā": ["considered", "दृष्टिमा", "मानते हैं"],
            },
            "3.22": {"me": ["for me", "मेरा निम्ति", "मेरे लिए"]},
            "3.28": {"matvā": ["having understood", "जान्ने", "जानने वाला"]},
            "3.39": {"duṣpūreṇa": ["hard to satisfy", "सन्तुष्ट गर्न गाह्रो", "तृप्त करना कठिन"]},
            "4.02": {
                "imam": ["this", "यो", "यह"],
                "rājarṣayaḥ": ["the royal sages", "राजर्षिहरू (ले)", "राजर्षियों (ने)"],
                "saḥ": ["that", "त्यही", "वह"],
                "kālena": ["in the course of time", "समयको क्रम (मा)", "काल के क्रम (में)"],
                "iha": ["here", "यहाँ", "यहाँ"],
                "mahatā": ["long", "लामो", "दीर्घ"],
                "naṣṭaḥ": ["lost (was)", "नष्ट (भयो)", "लुप्त (हो गया)"],
            },
            "4.06": {"adhiṣṭhāya": ["having controlled", "वशमा राखेर", "वश में करके"]},
            "4.38": {"pavitram": ["purifying", "पवित्र गर्ने", "पवित्र करने वाला"]},
            "5.15": {"tena": ["thereby", "त्यसैले", "इसी से"]},
            "6.14": {"matparaḥ": ["devoted to me", "मप्रति समर्पित", "मेरे प्रति समर्पित"]},
            "6.43": {"buddhisaṁyogam": ["connection with the intellect", "बुद्धिसँगको सम्बन्ध", "बुद्धि से जुड़ाव"]},
            "7.24": {"vyaktim": ["manifest form", "व्यक्त रूप", "व्यक्त रूप"],
                     "āpannam": ["having assumed", "धारण गरेको", "धारण किया हुआ"]},
            "8.17": {"sahasrayugaparyantam": ["lasting a thousand yugas", "हजार युगसम्म रहने", "हज़ार युगों तक रहने वाला"]},
            "9.08": {"avaṣṭabhya": ["controlling", "नियन्त्रणमा राखेर", "वश में करके"]},
            "9.21": {"kāmakāmāḥ": ["seeking pleasures", "भोग चाहने", "भोग चाहने वाले"]},
            "10.32": {"sargāṇām": ["of creations", "सृष्टिहरूका", "सृष्टियों का"]},
            "11.15": {"bhūtaviśeṣasaṅghān": ["the hosts of various beings", "विविध प्राणीहरूका समूहहरू (लाई)", "विविध प्राणियों के समूहों (को)"]},
            "11.55": {"matparamaḥ": ["holding me as the supreme goal", "मलाई परम लक्ष्य मान्ने", "मुझे परम लक्ष्य मानने वाला"]},
            "13.07": {"adambhitvam": ["absence of pretension", "दम्भको अभाव", "दम्भ का अभाव"]},
            "13.17": {"jñānagamyam": ["attainable through knowledge", "ज्ञानद्वारा प्राप्त गर्न सकिने", "ज्ञान से प्राप्त होने योग्य"]},
            "15.02": {"viṣayapravālāḥ": ["with sense-objects as shoots", "विषयहरू टुसा भएका", "विषय-रूपी अंकुरों वाले"]},
            "15.09": {"adhiṣṭhāya": ["presiding over", "अधिकार गरेर", "अधिकार रखकर"]},
            "15.11": {"akṛtātmānaḥ": ["the undisciplined", "आत्मसंयम नगरेका", "आत्म-संयम न करने वाले"]},
            "15.15": {"apohanam": ["forgetting", "विस्मृति", "विस्मरण"]},
            "18.02": {"kāmyānām": ["desire-motivated", "कामनाप्रेरित", "कामना-प्रेरित"]},
            "18.17": {
                "ahaṁkṛtaḥ": ["egoistic", "अहंकारयुक्त", "अहंकारयुक्त"],
                "bhāvaḥ": ["notion", "धारणा", "धारणा"],
            },
            "18.42": {"vijñānam": ["realization", "अनुभूति", "अनुभूति"]},
            "18.43": {
                "īśvarabhāvaḥ": ["capacity to govern", "शासन गर्ने सामर्थ्य", "शासन करने का सामर्थ्य"]
            },
            "18.48": {"sahajam": ["natural", "स्वाभाविक", "स्वाभाविक"]},
            "18.75": {"yogeśvarāt": ["from the Lord of yoga", "योगेश्वरबाट", "योगेश्वर से"]},
            "18.78": {"nītiḥ": ["prudence", "सुनीति", "सुनीति"]},
            "9.29": {"me": ["to me", "मलाई", "मुझे"]},
            "12.02": {"me": ["by me", "मद्वारा", "मेरे द्वारा"]},
        }
        for ref, expected_rows in expected.items():
            chapter = int(ref.split(".")[0])
            data = json.loads((ROOT / "source" / f"ch{chapter}.json").read_text(encoding="utf-8"))
            verse = next(v for theme in data["themes"] for part in theme["parts"]
                         for v in part["sutras"] if v["n"] == ref)
            words = {row[1]: row[2:] for phrase in verse["flow"]
                     for row in phrase.get("words", [])}
            with self.subTest(verse=ref):
                for token, glosses in expected_rows.items():
                    self.assertEqual(words[token], glosses)

    def test_401_title_preserves_the_three_step_transmission_in_all_languages(self):
        expected = {
            "en": "I taught Vivasvān; he taught Manu, who taught Ikṣvāku",
            "ne": "मैले विवस्वान्‌लाई उपदेश दिएको थिएँ; उनले मनुलाई र मनुले इक्ष्वाकुलाई",
            "hi": "मैंने विवस्वान् को उपदेश दिया था; उन्होंने मनु को और मनु ने इक्ष्वाकु को",
        }
        self.assertEqual(source_titles()["4.01"], expected)
        data = json.loads((ROOT / "source" / "ch4.json").read_text(encoding="utf-8"))
        verse = next(v for t in data["themes"] for p in t["parts"]
                     for v in p["sutras"] if v["n"] == "4.01")
        iast = verse["t"]
        self.assertIn("vivasvate", iast)
        self.assertIn("vivasvānmanave prāha", iast)
        self.assertIn("manurikṣvākave", iast)
        flow = next(v["flow"] for t in data["themes"] for p in t["parts"]
                    for v in p["sutras"] if v["n"] == "4.01")
        words = {word[1]: word[2:] for phrase in flow for word in phrase.get("words", [])}
        expected_glosses = {
            "śrībhagavān": ["the Blessed Lord", "श्रीभगवान्ले", "श्रीभगवान् ने"],
            "uvāca": ["said", "भन्नुभयो", "कहा"],
            "vivasvate": ["to Vivasvān (the sun-god)", "विवस्वान्‌लाई", "विवस्वान् को"],
            "proktavān": ["declared", "उपदेश दिएँ", "उपदेश दिया"],
            "aham": ["I", "मैले", "मैंने"],
            "avyayam": ["imperishable", "अविनाशी", "अविनाशी"],
            "vivasvān": ["Vivasvān", "विवस्वान् (ले)", "विवस्वान् (ने)"],
            "manave": ["to Manu", "मनुलाई", "मनु को"],
            "prāha": ["communicated (it)", "भने", "बताया"],
            "manuḥ": ["Manu", "मनु (ले)", "मनु (ने)"],
            "ikṣvākave": ["to Ikṣvāku", "इक्ष्वाकुलाई", "इक्ष्वाकु को"],
            "abravīt": ["proclaimed (it)", "घोषणा गरे", "कहा"],
        }
        for token, glosses in expected_glosses.items():
            with self.subTest(token=token):
                self.assertEqual(words[token], glosses)

    def test_1871_and_1872_titles_preserve_the_sanskrit_qualifiers(self):
        current = source_titles()
        self.assertEqual(current["18.71"], {
            "en": "Faithful listener, no envy: freed to righteous worlds",
            "ne": "श्रद्धाले, दोष नलगाई सुन्ने व्यक्ति मुक्त भई पुण्यकर्मीहरूका शुभ लोकमा पुग्छ",
            "hi": "श्रद्धा से, दोष न निकालकर सुनने वाला मुक्त होकर पुण्यकर्मियों के शुभ लोकों को पाता है",
        })
        self.assertEqual(current["18.72"], {
            "en": "Did you listen with focus? Is your delusion gone?",
            "ne": "एकाग्र चित्तले सुन्यौ? अज्ञानजन्य मोह हट्यो?",
            "hi": "एकाग्र चित्त से सुना? क्या अज्ञानजन्य मोह मिटा?",
        })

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

    def test_owner_reviewed_theme_titles_remain_pinned_in_all_languages(self):
        current = source_titles()
        self.assertEqual(len(OWNER_REVIEWED_THEME_TITLES), 28)
        for ref, titles in OWNER_REVIEWED_THEME_TITLES.items():
            with self.subTest(ref=ref):
                self.assertEqual(current.get(ref), titles)

    def test_trilingual_theme_parity_revisions_remain_pinned(self):
        current = source_titles()
        self.assertEqual(len(TRILINGUAL_PARITY_REVISIONS), 33)
        for ref, titles in TRILINGUAL_PARITY_REVISIONS.items():
            with self.subTest(ref=ref):
                self.assertEqual(current.get(ref), titles)

    def test_trilingual_verse_parity_revisions_remain_pinned(self):
        current = source_titles()
        self.assertEqual(len(TRILINGUAL_PARITY_VERSE_REVISIONS), 18)
        for ref, titles in TRILINGUAL_PARITY_VERSE_REVISIONS.items():
            with self.subTest(ref=ref):
                self.assertEqual(current.get(ref), titles)

    def test_chapter_9_cosmic_support_boundary_is_explicit(self):
        data = json.loads((ROOT / "source" / "ch9.json").read_text(encoding="utf-8"))
        self.assertEqual(data["themes"][1]["range"], "9.04–9.06")
        self.assertEqual(data["themes"][2]["range"], "9.07–9.10")
        verses = lambda theme: [s["n"] for part in theme["parts"] for s in part["sutras"]]
        self.assertEqual(verses(data["themes"][1]), ["9.04", "9.05", "9.06"])
        self.assertEqual(verses(data["themes"][2]), ["9.07", "9.08", "9.09", "9.10"])

    def test_chapter_18_action_framework_is_split_from_knowledge_classification(self):
        data = json.loads((ROOT / "source" / "ch18.json").read_text(encoding="utf-8"))
        framework, knowledge = data["themes"][3:5]
        self.assertEqual(framework["range"], "18.18–18.18")
        self.assertEqual(knowledge["range"], "18.19–18.22")
        self.assertEqual([p["range"] for p in framework["parts"]], ["18.18–18.18"])
        self.assertEqual([p["range"] for p in knowledge["parts"]], [f"18.{v:02d}–18.{v:02d}" for v in range(19, 23)])
        self.assertEqual(framework["titles"]["ne"], "कर्म: यसका तीन प्रेरक तत्त्व र तीन घटक")
        self.assertEqual(framework["titles"]["hi"], "कर्म: इसके तीन प्रेरक तत्त्व और तीन घटक")
        part = framework["parts"][0]
        self.assertEqual(part["titles"]["en"], "Action: three prompting factors and three constituents")
        self.assertEqual(part["titles"]["ne"], "कर्मका तीन प्रेरक तत्त्व र तीन घटक")
        self.assertEqual(part["titles"]["hi"], "कर्म के तीन प्रेरक तत्त्व और तीन घटक")
        self.assertIn("factors that prompt action", framework["descs"]["en"])
        self.assertIn("three constituents", framework["descs"]["en"])
        verse = part["sutras"][0]
        self.assertTrue(verse["lits"]["en"].endswith("the threefold aggregate of action."))
        self.assertIn("कर्मको त्रिविध समुच्चय", verse["lits"]["ne"])
        self.assertIn("कर्म का त्रिविध समुच्चय", verse["lits"]["hi"])
        self.assertIn("कर्मका तीन घटक हुन्", verse["paras"]["ne"])
        self.assertIn("कर्म के तीन घटक हैं", verse["paras"]["hi"])
        final_word = next(w for row in verse["flow"] for w in row.get("words", [])
                          if w[0] == "कर्मसंग्रहः")
        self.assertEqual(final_word[2:], ["the aggregate of action", "कर्मको समुच्चय", "कर्म का समुच्चय"])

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

        self.assertEqual(len(expected["theme"]), 190)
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
        self.assertIn("The current approved map has 190 themes after separating Chapter 18’s 18.18 action framework from the 18.19–18.22 knowledge classification.", project)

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
