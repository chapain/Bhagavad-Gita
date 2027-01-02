#!/usr/bin/env python3
"""tests/test_translation_fidelity.py — whole-book audits driven from the rows.

The owner's standard: "not just name presence or whatever — check through all 700
verses and make sure the translation represents the Sanskrit verse, not less not
more." Three classes are mechanically checkable without a reader:

    A. nothing added        a literal (or paraphrase) names something no word row
                            accounts for — the "more" half of the standard.
    B. cross-language lag   one language renders a verse less completely than both
                            the others, or than its own literal. This is the class
                            that catches 12.03 (Hindi paraphrase ending
                            "…कभी न बदलने वाला," with अचलम् and ध्रुवम् dropped)
                            with no human reading.
    C. parity               negation, number, name and vocative must survive in
                            every literal, not only the one an editor was reading.

Every check reads `flow[].words[]` first and the verse text (`v['d']`) never.
That is not style: the avagraha in 3.07's `नियम्यारभतेऽर्जुन` elides the initial
अ, so `'अर्जुन' in v['d']` is False while the row reads अर्जुन — the trap that
hid F12 from the first whole-book pass.

**What these checks cannot do.** They count tokens; they do not read. A pass says
a string did not lose a negation *marker*, not that the clause still means the
same thing. Where a language carries a negation inside a lexicon word (अचल =
not-moving, निर्दोष = fault-less) the counter accepts the lexical form listed in
NEGATION_LEXICON; adding to that list is a reading decision and needs the same
evidence as any verdict. Where a check is still too noisy to be green, its
findings are locked in a baseline below with the reason, so that a NEW hit is red
even while the old ones are still owed a verdict. A baseline may shrink freely.
Growing one needs a row in docs/semantic-audit.md first.
"""
import collections
import json
import re
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = list(range(1, 19))
LANGUAGES = ("en", "ne", "hi")
GLOSS = {"en": 2, "ne": 3, "hi": 4}   # row index of each language's gloss


def all_verses():
    out = []
    for number in CHAPTERS:
        chapter = json.loads((ROOT / "source" / f"ch{number}.json").read_text())
        for theme in chapter["themes"]:
            for part in theme["parts"]:
                out.extend(part["sutras"])
    return out


def rows_of(verse):
    return [row for item in verse["flow"] for row in item["words"]]


def load_verse(number):
    for verse in all_verses():
        if verse["n"] == number:
            return verse
    raise AssertionError(number)


# --------------------------------------------------------------- tokenising

def deva_word(word):
    """Python's \\b does not bound Devanagari: न in नियम्य is not the negator."""
    return r"(?<![\u0900-\u097F])" + re.escape(word) + r"(?![\u0900-\u097F])"


EN_WORD = re.compile(r"[A-Za-zāīūṛṝḷṃḥśṣṭḍṇñĀĪŪ’']+")
SENTENCE = re.compile(r"(?<=[.!?])\s+|—|;|:")

EN_STOP = set("""
a an the of to in on at by for with from into onto as than then that this these
those it its his her their our your my me him them us we you they he she i
is are was were be been being am do does did has have had shall will would
can could may might must not no nor or and but so if when where which who whom
whose what how why there here now also even very own same such both each other
others all any some one more most only just yet still again once
""".split())


def deva_tokens(text):
    if not text:
        return []
    return [p for p in re.split(r"[\s,;:!?।“”\"()—–\-.]+", text) if p]


# ------------------------------------------------------------- A: nothing added

# Words the English may use without a row of their own: the syntactic glue of the
# sentence. A person, a place, a scripture or an epithet is not glue.
GLUE = EN_STOP | set("""
lord god gods self one's oneself himself herself itself themselves ourselves
o how nothing none neither without cannot nor
""".split())

def name_key(word):
    """One key for a name however the sentence inflects it: Pāṇḍu / Pāṇḍu's /
    Pāṇḍavas / Pāṇḍavas' fold together by dropping the possessive and a plural
    -s. Diacritics are kept, so Bhīma and Bhīṣma never fold together."""
    key = word.lower().strip("’'")
    key = re.sub(r"’s$|'s$|’$|'$", "", key)
    if key.endswith("s") and len(key) > 3:
        key = key[:-1]
    return key


def capitalised_names(text):
    """Capitalised words that are not sentence-initial and not glue."""
    out = set()
    for sentence in SENTENCE.split(text or ""):
        for word in EN_WORD.findall(sentence)[1:]:
            if word[0].isupper() and word.lower() not in GLUE:
                out.add(word)
    return out


def row_vocabulary(verses, languages):
    """Every name the rows of these verses spell, folded by name_key."""
    return {name_key(w) for verse in verses for row in rows_of(verse)
            for lang in languages for w in EN_WORD.findall(row[GLOSS[lang]])}


# A proper name in an English *literal* that appears in no row of its own verse.
# The literal is the semantic standard, so each of these was read against its
# rows. Every one is reachable from a row under another spelling or a compound
# split across rows; none is a finding. A name NOT in this list is a finding.
LITERAL_NAME_BASELINE = {
    ("1.12", "Bhīṣma"),         # कुरुवृद्धः पितामहः row, "grandsire of the Kurus"
    ("1.20", "Dhārtarāṣṭras"),  # धार्तराष्ट्रान् row
    ("1.20", "Pāṇḍava"),        # कपिध्वजः row: the ape-bannered Pāṇḍava
    ("1.21", "Acyuta"),         # अच्युत row is the same address
    ("2.02", "Āryan"),          # आर्य row ("noble"); the reading keeps the name
    ("2.72", "Brāhmī"),         # ब्राह्मी स्थितिः row
    ("8.16", "Kaunteya"),       # कौन्तेय row
    ("10.28", "Kāmadhuk"),      # कामधुक् row, the cow of wishes
    ("10.37", "Uśanā"),         # उशना row
    ("11.35", "Arjuna"),        # अर्जुन row
    ("11.48", "Vedas"),         # वेद row
    ("11.55", "Pāṇḍava"),       # पाण्डव row
}

# A proper name in an English *paraphrase* that is in neither the verse's literal
# nor any row of its whole chapter: the paraphrase explaining by naming. Reported
# to the owner as the "more" list, not rewritten here. A new one is red, and
# clearing one from this set is how it gets fixed.
PARAPHRASE_NAME_BASELINE = {
    ("1.01", "Kurukṣetra"),   # the plain name of the field, for a reader new to it
    ("1.16", "Endless"),      # conch names spelled out one by one from
    ("1.16", "Sweet"),        # अनन्तविजय, सुघोष, मणिपुष्पक
    ("1.16", "Toned"),
    ("1.16", "Jewel"),
    ("1.16", "Blossom"),
    ("1.20", "Hanumān"),      # कपिध्वज "ape-bannered" named in the paraphrase
    ("3.10", "Creator"),      # प्रजापतिः row = "the Lord of creatures"
    ("3.15", "Absolute"),     # ब्रह्म glossed "Brahman" — an interpretive noun
    ("4.01", "King"),         # विवस्वान् row = "Vivasvān"; "king" is a gloss
    ("4.25", "Absolute"),     # as 3.15
    ("8.01", "Kṛṣṇa"),        # the addressee named where the literal keeps "O Lord"
    ("8.11", "Vedic"),        # वेद row
    ("9.20", "Vedic"),        # वेद row
    ("10.23", "Kubera"),      # धनेश row = "the lord of wealth"
    ("10.25", "Himalaya"),    # हिमालय row in the Nepali/Hindi, not the English
    ("12.01", "Absolute"),    # ब्रह्म — interpretive noun, as 3.15
    ("12.05", "Absolute"),    # as 12.01
    ("13.23", "Person"),      # पुरुष glossed "person"; capitalised by the sentence
    ("13.26", "Arjuna"),      # the literal drops an address the paraphrase keeps
    ("15.18", "Puruṣottama"),  # पुरुषोत्तम row
    ("15.19", "Arjuna"),      # as 13.26
    ("15.20", "Arjuna"),      # as 13.26
    ("16.05", "Arjuna"),      # as 13.26
    ("16.22", "Arjuna"),      # as 13.26
    ("18.13", "Vedānta"),     # वेदान्त row
    ("6.44", "Vedic"),        # वेद row (chapter 6 has none); शब्दब्रह्म is the
                              # word-Brahman, and "the Vedic word" names it plainly
}


# ------------------------------------------------- D: term substitution (data)
#
# `term (explanation)` exemptions — read on 2026-11-12, each against its verse.
# None of them substitutes a doctrinal word for a gloss of it; the parenthesis
# there is a name-pair or an additive note, which is what the entry says.
TERM_PAIR_EXEMPT = {
    # a name and the name it glosses: the literal uses one of the two, and
    # neither is a claim the verse does not make. Recompute with
    # python3 -m unittest and add a reading here — never a regex.
    ("1.15", "वृकोदरः"),   # "Vṛkodara (Bhīma)" — the literal says Bhīma
    ("1.20", "पाण्डवः"),   # "the son of Pāṇḍu (Arjuna)" — the literal says "the
                            # Pāṇḍava", the verse's own word; naming Arjuna is a
                            # reader's help, not the verse's claim
    ("2.09", "गुडाकेशः"),  # "Guḍākeśa (Arjuna)" — the literal names him as
                            # Arjuna, the pair's own second member
    ("3.05", "प्रकृति"),   # "of nature (prakṛti)" — the literal says prakṛti
    ("3.10", "पतिः"),      # "the Lord (Prajāpati)" — the literal says Prajāpati
    ("15.01", "अश्वत्थम्"),  # "the sacred fig (world-tree)" — the literal says aśvattha
    # "(repeated: each his own)" — the second पृथक् row carries a note on the
    # repetition; the literal says "each his own", the note's content
    ("1.18", "पृथक्"),
}

# An explanation that describes the text rather than explaining the word: a note
# to the reader, so the literal is not required to echo it. Read 2026-11-12.
TERM_NOTE_NOT_EXPLANATION = {
    ("1.18", "पृथक्"),    # "(repeated: each his own)" — a note on the repetition
    ("1.20", "पाण्डवः"),  # "(Arjuna)" — the literal keeps "the Pāṇḍava"
    ("15.01", "अश्वत्थम्"),  # "(world-tree)" — a name for the tree; the literal
                              # keeps aśvattha, the verse's own word
}

# A row whose term the literal omits because the literal is rendering the
# Sanskrit's own compound: अनार्यजुष्टम् is "practised by the un-Āryan", and the
# English literal reads "unworthy of an Āryan" — जुष्टम् ("resorted to, practised
# by") is carried by "unworthy of", not by a separate word. The Nepali and Hindi
# carry it twice over (आर्य-अयोग्य, अभ्यास गरिएको / सेवित); the English is the
# one that compresses, and its compression was read here. 2026-11-22: the Hindi
# अनार्य-अयोग्य was corrected to आर्य-अयोग्य; the former inverted the sense.
TERM_IN_COMPOUND = {("2.02", "जुष्टम्")}

# Rows whose own head gloss the English literal does not carry, measured over all
# 9,389 rows on 2026-11-12. Every one was read as synonymy (see the census test);
# the exact number is pinned so any rewrite that moves it is red and has to be
# read. It may fall as the house normalises a gloss, never rise silently.
# Reviewed 2026-11-20: 3.26 encourage, 4.10 absorbed, and both
# external/outside in 5.27 now appear in the literal as well as the rows.
# 2.07 adds weakness and defect; 18.38 adds इव; 2.08 and 2.65 align
# further literal alignment carries according to, compassion, agitated, grieving,
# abstaining, embodied and speech; synonyms change other rows (1018 → 1007).
# Reviewed 2026-11-22 against Besant's public-domain 1896 translation, five rows
# moved into their own literal (1007 → 1002), each read first: 2.02 कश्मलम्
# "faintness" → the literal's "dejection"; 2.32 सुखिनः "happy" and लभन्ते
# "they obtain" → "Happy … obtain"; 2.44 विधीयते "is established" → "is
# established" (was "arise"); 3.02 इव "indeed" → "as if" (matches "seem").
# Chapter 6 read the same day (1002 → 994): 6.08 समलोष्ट/तृप्तात्मा, 6.22
# स्थितः/गुरुणा/विचाल्यते (the 6.23 clause taken out of 6.22), 6.23 निश्चयेन,
# 6.46 तपस्विभ्यः/कर्मिभ्यः now carry their own gloss; 6.21's rewrite first
# *raised* its miss from 2 to 4 and was refined before this number was set.
# Chapters 3–5 read the same day (994 → 992): 3.32 सर्वज्ञानविमूढान्
# "deluded in all knowledge" ("deprived of all wisdom" was a substitution; the
# ज्ञान row now travels into the literal with it). No row was added or removed
# for the 3.31, 3.24, 4.15, 5.11 or 5.14 literal repairs, and none moved.
# 5.14 was then reverted: "गर्छे" is the book's feminine agreement for
# प्रकृति (see 9.10), so it was never a defect.
# Chapters 7–10 read the same day (992 → 991): 8.19 अवशः "helpless". The
# 7.21, 9.01, 9.11, 9.27 and 10.13 repairs moved no row, and again the miss
# list was diffed before and after to confirm it.
# 2026-11-22: the 11.26 boundary repair carries सह "together" into
# the English literal (991 → 990); a before/after miss-list diff found no
# other changes. The entry into the mouths belongs to 11.27, not 11.26.
# 2026-11-22 word-row follow-up: 2.57 द्वेष्टि is "hates" in the row
# and literal, replacing "reviles" / "recoils". At 2.69 "awake" is now
# explicit; the lexical census counts it for both जागर्ति and जाग्रति even
# though the second clause uses "waking". No other misses moved (990 → 987).
# Batch 1: 2.16 अन्तः now glosses contextual truth rather than end; 3.26
# explicitly includes the wise person and all actions (987 → 984). The
# 3.26 action wording also mechanically matches समाचरन् across clauses,
# rather than recording a further independent repair. Later changes net to
# zero through 8.10 (including synonym and compound-token false matches);
# 6.13 straight and 7.23 indeed then removed two misses (984 → 982).
# 15.14 lit.en aligned पचामि from "I cook" to "I digest" (matching row gloss; 960 → 959).
# 7.22 ईहते row aligned from "he seeks" to "he engages in" (matching lit.en; 959 → 958).
# 2.29 कश्चित् now uses "someone" in both the row and literal (958 → 957).
# 11.02 भव row aligned from "of coming into being" to "the origin" (matching lit.en; 957 → 956).
# 18.55 तदनन्तरम् stem तत् glossed "after that" before अनन्तरम् "immediately" (956 → 957).
# 1.29 जायते lit.en aligned from "runs through my body" to "arises in my body" (matching row gloss; 957 → 956).
# 18.06 कर्तव्यानि row and lit.en aligned to "must be performed as duty" (955 → 954).
# 2026-12-12: 1.22's "great enterprise" became "undertaking" to remove
# unsupported "great"; the reviewed synonym no longer matches the English row
# token "enterprise" (954 → 955). The completed literal review then aligned
# wording in 2.34–2.35 and 18.68, removed "state" from English 8.06 at
# the user's request (Nepali/Hindi later retain भाव), and clarified 2.42–2.43
# (955 → 951).
# 4.06 sambhavāmi row/literal now share "manifest" (951 → 950).
# 3.41: the padaccheda now separates हि from प्रजहि; its "indeed" gloss has
# no separate English-literal token, so the measured ceiling increases by one.
# 2026-12-12, Chapters 7–9: contextual gloss revisions in 7.24, 8.17, 9.08,
# and 9.21 were reread against their literals; the measured whole-book census
# is now 954. This remains a lexical-overlap measure, not a verdict on accuracy.
# Chapters 13–15 revisions in 13.17 and 15.15 use more precise English senses
# than the existing literal wording; reread the changed rows, measured 956.
# Chapters 16–18 gloss repairs were reread against the literals; the measured
# whole-book row-to-literal lexical-overlap census is now 957.
# Source cross-check follow-up: 4.06 now says "having brought under control"
# and 18.17/18.43 literals echo their corrected row senses (957 → 958).
# 2026-12-12, anvaya-order checks in 2.08 and 3.02 brought "sovereignty" and
# "that" into literal alignment; 3.10 "wishes" is a semantic match for literal
# "desires" but the lexical-overlap counter does not recognize it, while 1.40's
# contextual "when destroyed" no longer overlaps literal "destruction". The
# net measured census after those changes is unchanged at 958.
# 2026-12-27: 2.03 gamaḥ now says “yield to,” matching the English literal's
# “Yield”; the measured ceiling is 957 (958 → 957).
# 2026-12-27 Chapter 4 review and literal/paraphrase alignment: the 4.08
# literal now shares “manifest” with sambhavāmi, and both 4.09 literals carry
# “attain” for the two eti rows. The measured ceiling is therefore 955
# (958 → 955 after the aligned literal edits); the 4.11 favour wording remains
# aligned and does not change the count. The later approved 4.02 and 4.03
# literal alignments removed two row/literal overlaps (955 → 953); the
# remaining Chapter 4 consistency edits do not move the measured census.
# The requested 4.23 compound merge removes the old gata row's unmatched
# "gone/freed" gloss; the other revised glosses are carried by the literal.
# Expected census: 953 → 952 (the deferred test run must confirm this).
# Latest Chapter 4 corrections: the 4.23 English literal now carries
# "performs actions" for ācarataḥ, removing that row's unmatched gloss;
# 4.22's gain/chance overlap shifts without changing the net count.
# Measured census: 952 → 951.
# Chapter 4 readability-helper cleanup (pilot): seven English glosses now
# carry the literal's own word outside the bracket (e.g. gatiḥ "course",
# bhujaḥ "tasting", bahuvidhāḥ "manifold", tamaḥ "most sinful"), so their
# terms reach the literal. Measured census: 951 → 944.
# Chapter 1 rollout (277 gloss cells aligned to their literals): six more
# English glosses now carry the literal's own word (e.g. yuyutsavaḥ
# "eager for battle", ghoṣaḥ "uproar", adharmaḥ "adharma (irreligion)").
# Measured census: 944 → 938.
# Chapter 2 rollout (315 gloss cells aligned to their literals): two
# more English glosses now carry the literal's own word (vacaḥ "words" at
# 2.10, dharmasya "dharma" at 2.40). Measured census: 938 → 936.
# 6.11 (2026-12-30): the English literal was corrected to "layered with kusa
# grass, a deer-skin and cloth, one above the other", which now carries the
# uttaram row's own gloss "layered"; that row stops being uncarried.
# Measured census: 935 → 934.
# Śaṅkara backfill 2.62 (2026-12-31): dhyāyataḥ gloss "of one brooding" →
# "of one contemplating" now carries the literal's own "Contemplating"
# (2.63/2.66 gloss alignments were already carried / stemless, so the
# census does not move for them). Measured census: 933 → 932.
# Full-book pass (PR #308): merging the bare दुः prefix row into दुष्पूरेण
# (3.39) and दुर् into दुरासदम् (3.43) removes two prefix rows the census
# had counted as carried; the merged rows read 'hard to satisfy' /
# 'hard to overcome' and sum to their literals. Measured census: 929 → 927.
# Chapter 6 word-row/literal coherence pass (2026-12-31): 42 English rows
# now carry their literal's own word (e.g. anāśritaḥ, saṅkalpa, uddharet,
# samabuddhiḥ, rahasi, kiñcit); no row became uncarried. Measured census:
# 897 → 855.
# Chapter 7 word-row/literal coherence pass (2026-12-31): 21 English rows
# now carry their literal's own word (e.g. śṛṇu "listen", anyat "nothing
# else", sāttvikāḥ/rājasāḥ/tāmasāḥ, iti "thinking", antavat); no row became
# uncarried. Measured census: 855 → 834.
# Chapter 8 word-row/literal coherence pass (2026-12-31): 8 English rows
# now carry their literal's own word (e.g. sadā "ever", smaran "remembers",
# janma "rebirth", mate "held to be"); no row became uncarried.
# Measured census: 834 → 826.
# Chapter 9 word-row/literal coherence pass (2026-12-31): 7 English rows
# now carry their literal's own word (e.g. anasūyave "finds no fault",
# mahān "vast", yānti "return", vedyam "object of knowledge"); no row
# became uncarried. Measured census: 826 → 819.
# Chapter 10 word-row/literal coherence pass (2026-12-31): 7 English rows
# now carry their literal's own word (e.g. abhāvaḥ "death", tṛptiḥ
# "satiated", udbhavaḥ "birth", nītiḥ "policy", bahunā "detailed
# knowledge"); no row became uncarried. Measured census: 819 → 812.
# Chapter 11 word-row/literal coherence pass (2026-12-31): 5 English rows
# now carry their literal's own word (asat "non-being", garīyān "most
# venerable", abhyadhikaḥ "surpass", prasannena "by my grace",
# tejomayam "luminous"); no row became uncarried. Measured: 812 → 807.
# Chapter 6 witness-directed literal pass (2027-01-02): 6.43 now carries
# the pinned buddhisaṁyogam gloss "connection with the intellect" in the
# literal; its row left the measured uncarried set. Measured: 797 → 796.
ROW_LITERAL_CENSUS = 796


def _fold_diacritics(word):
    """`Guḍākeśa` and `Gudākeśa` fold together; `Bhīma` and `Bhīṣma` do not."""
    folded = unicodedata.normalize("NFD", word.lower())
    return "".join(ch for ch in folded if not unicodedata.combining(ch))


SKT_CASE_ENDINGS = ("bhyām", "bhyas", "bhyaḥ", "ānām", "eṣu", "asya", "āya",
                    "ena", "āt", "āḥ", "aiḥ", "oḥ", "ām", "au", "ī", "ū", "ā",
                    "aḥ", "am", "as", "e", "i", "u", "a")


def _sanskrit_head(iast):
    """One key per Sanskrit word across its case forms: the stem with the ending
    stripped. Deliberately crude — a long ending is tried before a short one, and
    a stem shorter than three characters is left whole."""
    word = (iast or "").strip().replace("’", "'")
    for ending in SKT_CASE_ENDINGS:
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[:-len(ending)]
    return word


# -------------------------------------------------- B: cross-language lag

def items(text):
    """Clause/item count of a rendering; a dash-bounded list counts item by item."""
    body = (text or "").strip().strip("“”\"' ")
    body = re.sub(r"[—–]", "|", body)
    return len([p for p in re.split(r"[,;:।?!|]", body) if p.strip()])


def end_kind(text):
    body = (text or "").strip().rstrip("”\"’'")
    if not body:
        return "empty"
    if body[-1] in ".!?।":
        return "end"
    if body[-1] in ",;":
        return "comma"
    if body[-1] in "—–-":
        return "dash"
    return "other"


def truncated_lanes(verse, kind):
    """One lane stops mid-phrase, while the same lane's own literal and both
    sibling renderings all end a sentence. That is 12.03 exactly: the Hindi
    paraphrase ended "…कभी न बदलने वाला," where its literal ended
    "…नित्य — की पूजा करते हैं," plus a full stop."""
    bad = []
    for lang in LANGUAGES:
        if end_kind(verse[kind][lang]) not in ("comma", "dash", "other"):
            continue
        siblings = [end_kind(verse[kind][o]) for o in LANGUAGES if o != lang]
        if all(s == "end" for s in siblings) and end_kind(verse["lits"][lang]) == "end":
            bad.append((verse["n"], kind, lang, end_kind(verse[kind][lang])))
    return bad


def item_ratio(verse, lang, kind="paras"):
    literal = items(verse["lits"][lang])
    return items(verse[kind][lang]) / literal if literal else 1.0


# Lag floor: a paraphrase that keeps under this share of its own literal's clause
# items, where both sibling paraphrases keep at least twice as much, is lagging.
LAG_FLOOR = 0.4
# Locked lag findings. Each is a paraphrase that compresses hard on purpose; the
# English lane does this most, because English has no -कर clause chains. Locked so
# a NEW gap is red while these stay a known, reported set. Clearing one from the
# list is how it gets tightened.
LAG_BASELINE = {
    ("2.51", "hi"),   # one long Hindi sentence for three clauses; all content kept
    ("3.06", "en"),   # "keeps the hands idle but lets the mind dwell on pleasures"
    ("3.21", "en"),   # two English sentences for four clauses
    ("3.28", "en"),   # guṇas/actions compressed to one clause
    ("3.31", "en"),
    ("3.35", "en"),
    ("3.36", "en"),
    ("4.31", "en"),
    ("5.05", "en"),   # sāṅkhya/yoga named by their sense, not by the word
    ("5.22", "en"),
    ("6.06", "en"),
    ("8.05", "en"),
    ("10.27", "en"),
    ("10.39", "en"),
    ("11.20", "en"),
    ("18.71", "en"),
}


# ------------------------------------------------------------- C: parity

NE_STANDING = {"न", "नै", "बिना", "रहित", "छैन", "छैनन्", "कहिल्यै", "नहुने",
               "हुन्न", "अभाव", "नपर्ने", "नगरी", "नगरे", "नदेखे", "नभई", "नभए", "होइन", "होइनन्"}
NE_SUFFIX = ("दैन", "दैनन्", "दिनँ", "दिनुहुन्न", "एन", "एनन्", "इनँ", "इनन्",
             "्यैन", "छैन", "छैनँ", "नहुन्", "नपरोस्", "नहोस्",
             # the second-person and simple-past endings the list above misses:
             # पाउनेछैनौ (2.38), पर्नेछैनौ (4.35), थिएनौ (2.12), लडेनौ (2.33).
             # Each is a one-token closed form, not a stem; all four were read.
             "छैनौ", "एनौ", "ेनौ")
# The closed class of Devanagari negative VERB forms the suffix scan above cannot
# reach. A Nepali negative verb does not carry a negative participle; it changes
# stem and ending (गर्दिनँ, देख्दैनन्, लडेनौ, सक्दैनौ) or is a prohibitive/optative
# with a fused न (नगर, नसोचोस्). Listed whole, token-exact, never as a suffix: a
# `न…` prefix rule was tried and threw 644 false hits (नगरा "kettledrum",
# नमस्कार, नरक, नित्य …), which is why this is a list and not a pattern.
#
# Every entry below occurs in this corpus (700 verses × literal + paraphrase) and
# was read in its sentence before it was listed. The count is deliberately small:
# each form earns its place by clearing a locked baseline pair, and the verse it
# clears is named beside it.
NE_NEG_VERB = {
    "होइन",            # copular negative — "the childish, NOT the wise" (5.04)
    "होइनन्",          # its plural (2.04, 18.40)
    "चाहन्नँ",         # "I do not wish" (1.32, 1.35)
    "सक्दैनौ",         # "you cannot" (11.08, 12.09)
    "जान्दैनौ",        # "you do not know" (4.05)
    "नजान्ने",         # "how should we not know" (1.39)
    "नगर",             # prohibitive "do not do" — शोक नगर (16.05, 18.66)
    "नगरेँ",           # "if I did not act" (3.24)
    "लागिनँ",           # "if I did not engage" (3.23)
    "नगरोस्",          # "let him not unsettle" (3.29)
    "नसोचोस्",         # "let him not think" (6.25)
    "नपारोस्",         # "let him not create" (3.26)
    "नसुन्यौ",         # "if you do not listen" (18.58)
    "नचाहेको",         # "what you do not wish" (18.60)
    "नजाने",           # "a mind that goes nowhere else" (8.08)
    "नहोऊ",           # "do not be" (11.34)
}
HI_STANDING = {"न", "नहीं", "मत", "बिना", "विना", "बगैर", "रहित", "कभी",
               "कदापि", "अभाव", "निर्"}
EN_NEGATION = re.compile(
    r"\b(not|no|never|nothing|none|neither|nor|without|cannot|nowhere)\b|n’t\b|n't\b",
    re.I)

# Devanagari words whose negation is lexical: the marker lives inside the word, so
# a literal using one negates without a न token. Each was read before it was
# listed; this is a reading decision, not a token trick.
NEGATION_LEXICON = (
    "अचल", "अच्युत", "अक्षर", "अक्षय", "अनन्त", "अनश्वर", "अविनाशी", "अव्यक्त",
    "अनिर्देश्य", "अचिन्त्य", "अनित्य", "असम्भव", "अभय", "अमृत", "असत्", "अनृत",
    "निर्दोष", "निर्भय", "निर्मल", "निराकार", "निरन्तर", "निर्विकार", "निर्विकल्प",
    "निर्लिप्त", "निष्काम", "निष्पाप", "निःसन्देह", "निःशुल्क", "अनासक्त",
)

# Sanskrit rows that carry the negation explicitly (a separate न/मा row). The
# house style puts the negator in its own row, so these are the verses where every
# literal is obliged to negate.
NEGATOR_ROWS = {"न", "मा", "नैव", "न हि", "न च"}

# Sanskrit rows that themselves carry a negated word or privative prefix. Their
# glosses name the negation, and every literal must too — but the token may be
# inside the Devanagari word, so NEGATION_LEXICON is what makes the check fair.
NEGATED_ROWS = set(NEGATION_LEXICON) | {"अपर्याप्त", "अपराध", "अशुभ", "असुर",
                                        "अज्ञान", "अन्धकार", "अमङ्गल"}

# Locked literal-negation findings: verse, language. Every remaining pair was read
# in this pass and the reason it stays is written beside it. A pair whose lane now
# negates is caught by test_every_negation_baseline_row_is_still_real and must be
# dropped, not explained away.
#
# What this list used to hold, and no longer does: seventeen pairs were locked
# only because `negation_count` could not read a Nepali negative VERB (चाहन्नँ
# "I do not wish", नगर "do not", सक्दैनौ "you cannot"). The closed list
# NE_NEG_VERB above now reads those forms token-exactly, and each of the
# seventeen was cleared by reading its three literals. 26 pairs → 6.
NEGATION_BASELINE_ROWS = {
    # English renders न as a lexical negative the counter does not list:
    ("12.07", "en"),   # "I swiftly become the deliverer" — न चिरात् "not after long"
    ("14.23", "en"),   # "unshaken by the guṇas" for न विचाल्यते
    ("16.03", "en"),   # "freedom from malice" for नातिमानिता; ने/हि use -रहितता
    ("16.03", "ne"),   # द्वेषरहितता / अभिमानरहितता: the negation is inside -रहित
    # Hindi renders the same verse's नातिमानिता with a privative अ-
    ("16.03", "hi"),
    ("12.07", "hi"),   # न चिरात् = "शीघ्र ही" — a positive idiom, same clause kept
}

NEGATION_BASELINE_TWO_LANE = {
    ("14.23", "en"),   # "not is shaken" said as "unshaken"/"unconcerned"
}

NUMBER_FORMS = {
    "two": ("दुई", "दुवै", "दो", "दोनों"),
    "three": ("तीन", "तीनों", "तीनै"),
    "four": ("चार",), "five": ("पाँच", "पांच"), "six": ("छह", "छः"),
    "seven": ("सात",), "eight": ("आठ",), "nine": ("नौ",), "ten": ("दस",),
    "twelve": ("बाह्र", "बारह"), "fourteen": ("चौध", "चौदह"),
    "hundred": ("सय", "सौ"),
    "thousand": ("हजार", "हज़ार", "सहस्र", "हजारौं", "हजारों"),
}

# Locked number findings. The defect this rule is built to catch is 16.21's
# "three" (काम, क्रोध, लोभ) going missing; every entry below is instead a
# rendering effect the audit read and accepted, where the number is still
# carried in the language the sentence actually uses:
#   * the numeral lives inside the word the row itself gives (चतुर्भुज "four-armed",
#     अश्विनौ "the two Aśvins" said as अश्विनीकुमार, षण्मासाः "six months")
#   * "of the two" is already implied by a dual/collective the strict numeral
#     forms above do not list (दुवै/दोनों vs दुई/दो).
# A new pair is red; removing a pair is how it gets tightened.
NUMBER_BASELINE = {
    "3.34", "8.24", "8.25", "11.06", "11.46", "13.05", "18.70",
}

# The Devanagari address rules. Two honest limits, both measured, both locked:
#
#  1. A row glosses a word, a literal renders a phrase. भूतेश is हे भूतेश in the
#     row and "देवताका स्वामी" in the Nepali sentence; अप्रतिमप्रभाव is
#     "अतुल प्रभाव भएका" and not the compound. The address is in the literal, the
#     *word* is not — so a strict substring test flags the paraphrase that is
#     right. Those verses are locked here.
#  2. The Nepali rows spell the address in its Sanskrit form (हे परन्तप) while
#     the Nepali literal uses the natural form (शत्रुतापक since PR #98 on
#     2026-11-23; शत्रुतापन before it). Same address, two spellings; also
#     locked.
#
# The rule that found F12-F16 and 3.07 is the English one below, which compares
# the row's own English address, and it is green with an 11-entry baseline of
# rows whose English gloss is a translation rather than an epithet.
VOCATIVE_BASELINE = {
    "1.03", "1.18", "1.24", "2.03", "2.04", "2.09", "2.10", "2.15",
    "3.28", "3.43", "4.02", "4.05", "4.33", "4.35", "6.02", "7.27", "9.03",
    "10.14", "10.15", "10.17", "10.40", "11.25", "11.31", "11.37", "11.40",
    "11.43", "11.46", "11.55", "14.22", "16.05", "18.41",
}

# English addresses whose row's English gloss is a translation rather than an
# epithet ("O infallible one"), so a plain substring test is the wrong test.
EN_VOCATIVE_BASELINE = {
    ("1.21", "अच्युत"), ("2.04", "अरिसूदन"), ("3.28", "बाहो"),
    ("3.41", "ऋषभ"), ("6.43", "कुरुनन्दन"), ("8.16", "कौन्तेय"),
    ("11.37", "जगन्निवास"), ("11.45", "जगन्निवास"), ("11.46", "सहस्रबाहो"),
    ("11.46", "विश्वमूर्ते"), ("11.55", "पाण्डव"),
}

def negation_count(text, lang):
    if lang == "en":
        return len(EN_NEGATION.findall(text or ""))
    total = 0
    for word in re.split(r"[\s,;:!?।“”\"()—–\-’']+", text or ""):
        if not word:
            continue
        if lang == "ne":
            if word in NE_STANDING or word in NE_NEG_VERB or word.endswith(NE_SUFFIX):
                total += 1
        else:
            if word in HI_STANDING or "नहीं" in word:
                total += 1
    for word in NEGATION_LEXICON:
        total += len(re.findall(deva_word(word), text or ""))
    return total


def vocative_rows(verse):
    return [row for row in rows_of(verse) if row[GLOSS["en"]].startswith("O ")]


def fold_deva(text):
    """Fold only the spellings the sources themselves mix."""
    return (text or "").replace("़", "").replace("न्त", "ंत").replace("न्द", "ंद")


def address_survives(core, literal):
    core = fold_deva(core.strip())
    literal = fold_deva(literal)
    if not core or core in literal:
        return True
    for token in deva_tokens(literal):
        if len(core) >= 5 and len(token) >= 5 and (
                token.startswith(core[:-1]) or core.startswith(token[:-1])):
            return True
    return False


class LiteralBlindnessAudit(unittest.TestCase):
    def test_no_literal_adds_blindness_without_a_blindness_row(self):
        # Screen all 700 for actual blindness, not अन्धकार (darkness).
        blind = {"en": re.compile(r"\bblind(?:ness|ed)?\b", re.I),
                 "ne": re.compile(r"अन्ध(?:ा|ो|ी|ापन)"),
                 "hi": re.compile(r"अंध(?:ा|े|ी|ापन)")}
        source_blind = re.compile(r"अन्ध|अंध|blind", re.I)
        for verse in all_verses():
            evidence = " ".join(" ".join(row[:3]) for row in rows_of(verse))
            for lang, pattern in blind.items():
                with self.subTest(verse=verse["n"], lang=lang):
                    if pattern.search(verse["lits"][lang]):
                        self.assertRegex(evidence, source_blind)


class IvaLiteralAudit(unittest.TestCase):
    def test_qualifiers_survive_in_reviewed_verses(self):
        # 1.30 and 3.02 express seeming; 18.38 compares happiness to poison.
        for ref, expected in {
            "1.30": {"en": "seems to reel", "ne": "रिँगाएझैँ", "hi": "मानो"},
            "3.02": {"en": "seem to confuse", "ne": "मानौँ", "hi": "मानो"},
            "18.38": {"en": "like poison", "ne": "विषझैँ", "hi": "विष के समान"},
        }.items():
            verse = load_verse(ref)
            self.assertIn("इव", [row[0] for row in rows_of(verse)])
            for lang, phrase in expected.items():
                with self.subTest(verse=ref, lang=lang):
                    self.assertIn(phrase, verse["lits"][lang])


class LiteralChapter2Regression(unittest.TestCase):
    def test_208_prosperity_and_both_attainments(self):
        v = load_verse("2.08")
        self.assertIn("ऋद्धम्", [r[0] for r in rows_of(v)])
        for lang, terms in {"en": ("prosperous", " and sovereignty"),
                            "ne": ("समृद्ध", " र देवताहरू"),
                            "hi": ("समृद्ध", " और देवताओं")}.items():
            for term in terms:
                with self.subTest(lang=lang, term=term):
                    self.assertIn(term, v["lits"][lang])

    def test_265_distinguishes_mind_and_intellect(self):
        v = load_verse("2.65")
        for term in ("mind", "intellect"):
            self.assertIn(term, v["lits"]["en"])

    def test_250_here_does_not_add_this_world(self):
        v = load_verse("2.50")
        self.assertIn("यहीँ सुकृत", v["lits"]["ne"])
        self.assertNotIn("यस लोकमा", v["lits"]["ne"])
        self.assertIn("यहीं सुकृत", v["lits"]["hi"])
        self.assertNotIn("इस लोक में", v["lits"]["hi"])

    def test_259_abstinence_is_from_sense_objects_not_food(self):
        v = load_verse("2.59")
        row = next(r for r in rows_of(v) if r[1] == "nirāhārasya")
        self.assertIn("sense objects", row[2])
        for lang, phrase in (("en", "abstains from sense objects"),
                             ("ne", "इन्द्रियविषयबाट विरत"),
                             ("hi", "इन्द्रिय-विषयों से विरत")):
            with self.subTest(lang=lang):
                self.assertIn(phrase, v["lits"][lang])
        self.assertNotIn("आहार", v["lits"]["ne"] + v["lits"]["hi"])

    def test_264_265_render_serenity_as_calm_not_cheerfulness(self):
        v64, v65 = load_verse("2.64"), load_verse("2.65")
        row64 = next(r for r in rows_of(v64) if r[1] == "prasādam")
        self.assertEqual(row64[3:5], ["चित्तको शान्ति", "चित्त की शान्ति"])
        row65 = next(r for r in rows_of(v65) if r[1] == "prasannacetasaḥ")
        self.assertEqual(row65[3:5], ["शान्तचित्तको", "शांतचित्त का"])
        self.assertIn("शान्तिमा", v65["lits"]["ne"])
        self.assertIn("शान्ति में", v65["lits"]["hi"])

    def test_263_memory_loss_leads_to_ruin_of_understanding(self):
        v = load_verse("2.63")
        self.assertIn("from loss of memory", v["lits"]["en"])
        self.assertIn("स्मृति गुम्नाले", v["lits"]["ne"])
        self.assertIn("स्मृति के लोप से", v["lits"]["hi"])

    def test_270_sage_attains_peace_rather_than_merely_remaining_at_peace(self):
        v = load_verse("2.70")
        self.assertIn("attains peace", v["lits"]["en"])
        self.assertIn("not the one who longs for desires", v["lits"]["en"])


class ParaphraseChapterOneTwoReview(unittest.TestCase):
    def test_113_keeps_sudden_sound_without_adding_together(self):
        p = load_verse("1.13")["paras"]
        self.assertIn("sudden", p["en"])
        self.assertIn("tumult", p["en"])
        self.assertNotIn("together", p["en"])
        self.assertNotIn("एकैपटक", p["ne"])
        self.assertNotIn("एक साथ", p["hi"])

    def test_107_keeps_the_twice_born_address(self):
        p = load_verse("1.07")["paras"]
        self.assertIn("twice-born", p["en"])
        self.assertIn("द्विजश्रेष्ठ", p["ne"])
        self.assertIn("द्विजश्रेष्ठ", p["hi"])

    def test_214_names_sense_object_contact_and_endurance(self):
        p = load_verse("2.14")["paras"]
        self.assertIn("senses meet their objects", p["en"])
        self.assertIn("इन्द्रियले विषय छुन्दा", p["ne"])
        self.assertIn("विषयों से इन्द्रियों का सामना", p["hi"])
        self.assertIn("meet them with endurance", p["en"])

    def test_217_preserves_inexhaustible_instead_of_changeless(self):
        p = load_verse("2.17")["paras"]
        self.assertIn("inexhaustible", p["en"])
        self.assertNotIn("changeless", p["en"])
        self.assertIn("अक्षय", p["ne"])
        self.assertIn("अक्षय", p["hi"])

    def test_246_preserves_the_well_comparison_and_knowing_brahmana(self):
        p = load_verse("2.46")["paras"]
        self.assertIn("well", p["en"])
        self.assertIn("discerning brāhmaṇa", p["en"])
        self.assertNotIn("no extra purpose", p["en"])
        self.assertIn("ब्राह्मण", p["ne"])
        self.assertIn("ब्राह्मण", p["hi"])

    def test_253_keeps_yoga_attainment_in_the_future(self):
        p = load_verse("2.53")["paras"]
        self.assertIn("will attain yoga", p["en"])
        self.assertIn("प्राप्त गर्नेछौ", p["ne"])
        self.assertIn("प्राप्त करेगा", p["hi"])

    def test_259_keeps_abstinence_and_taste_distinct_from_fast_and_craving(self):
        p = load_verse("2.59")["paras"]
        self.assertIn("sense objects", p["en"])
        self.assertIn("taste", p["en"])
        self.assertNotIn("craving", p["en"])
        self.assertIn("इन्द्रियविषय", p["ne"])
        self.assertIn("रस", p["ne"])
        self.assertIn("इन्द्रिय-विषय", p["hi"])
        self.assertTrue("रस" in p["hi"] or "स्वाद" in p["hi"])

    def test_263_preserves_the_two_memory_steps(self):
        p = load_verse("2.63")["paras"]
        self.assertIn("confusion of memory", p["en"])
        self.assertIn("with memory lost", p["en"])
        self.assertIn("स्मृतिमा भ्रम", p["ne"])
        self.assertIn("स्मृतिको नाश", p["ne"])
        self.assertIn("स्मृति में भ्रम", p["hi"])
        self.assertIn("स्मृति के नाश", p["hi"])

    def test_270_uses_waters_and_says_attains_peace(self):
        p = load_verse("2.70")["paras"]
        self.assertIn("waters", p["en"])
        self.assertIn("reaches peace", p["en"])
        self.assertNotIn("rivers", p["en"])
        self.assertIn("शान्ति पाउँछ", p["ne"])
        self.assertIn("शान्ति पाता है", p["hi"])


class Verse323Literal(unittest.TestCase):
    def test_independent_present_is_not_consequent(self):
        v = load_verse("3.23")
        self.assertIn("For people follow my path", v["lits"]["en"])
        self.assertNotIn("then people would follow", v["lits"]["en"])
        self.assertIn("अनुसरण गर्छन्", v["lits"]["ne"])
        self.assertIn("अनुसरण करते हैं", v["lits"]["hi"])


class LiteralReview1234(unittest.TestCase):
    def test_reviewed_corrections_in_each_language(self):
        expected = {
            "1.11": {"en": "according to your divisions", "ne": "विभागअनुसार", "hi": "विभाग के अनुसार"},
            "1.13": {"en": "suddenly", "ne": "अचानक", "hi": "अचानक"},
            "1.30": {"en": "slips", "ne": "चिप्लिँदैछ", "hi": "फिसलता"},
            "2.01": {"en": "To him", "ne": "उनलाई", "hi": "उसे"},
            "2.02": {"en": "not leading to heaven", "ne": "स्वर्ग नदिने", "hi": "स्वर्ग न देने"},
            "2.59": {"en": "abstains from sense objects", "ne": "इन्द्रियविषयबाट विरत", "hi": "इन्द्रिय-विषयों से विरत"},
            "3.04": {"en": "freedom from action", "ne": "कर्मरहित अवस्था", "hi": "कर्मरहित अवस्था"},
            "4.16": {"en": "from evil", "ne": "अशुभबाट", "hi": "अशुभ से"},
        }
        for ref, languages in expected.items():
            v = load_verse(ref)
            for lang, term in languages.items():
                with self.subTest(verse=ref, lang=lang):
                    self.assertIn(term, v["lits"][lang])
        self.assertNotIn("above all", load_verse("1.11")["lits"]["en"])
        self.assertNotIn(" होकर भी", load_verse("1.10")["lits"]["hi"])
        for lang in LANGUAGES:
            self.assertNotIn("(", load_verse("3.38")["lits"][lang])


class Verse207Literal(unittest.TestCase):
    def test_weakness_and_confusion_are_distinct_in_all_languages(self):
        verse = load_verse("2.07")
        self.assertEqual([row[0] for row in verse["flow"][0]["words"]],
                         ["कार्पण्य", "दोष", "उपहत", "स्वभावः"])
        # 2026-11-22: धर्म is rendered as कर्तव्य, without a duplicate
        # explanatory parenthetical; the owner's participial construction stays.
        self.assertIn("कायरतारूपी दोषले स्वभाव आहत भएको र कर्तव्यका बारेमा चित्त भ्रमित भएको म तपाईंलाई सोध्छु", verse["lits"]["ne"])
        # 2026-11-23: Arjuna addresses Kṛṣṇa as तपाईं, so imperatives must be
        # honorific (बताउनुहोस्/दिनुहोस्), not तिमी-level (बताऊ/देऊ).
        self.assertIn("बताउनुहोस्", verse["lits"]["ne"])
        self.assertIn("दिनुहोस्", verse["lits"]["ne"])
        self.assertNotIn("बताऊ", verse["lits"]["ne"])
        self.assertNotIn("देऊ", verse["lits"]["ne"])
        for lang, weakness, defect, mind in (
            ("en", "weakness", "defect", "mind is confused about duty"),
            ("ne", "कायरता", "दोष", "चित्त भ्रमित"),
            ("hi", "कायरता", "दोष", "चित्त भ्रमित"),
        ):
            with self.subTest(lang=lang):
                literal = verse["lits"][lang]
                self.assertIn(weakness, literal)
                self.assertIn(defect, literal)
                self.assertIn(mind, literal)


class HonorificAgreement(unittest.TestCase):
    """2026-11-23: a word gloss must carry the same honorific level as the
    literal it explains. PR #100 set the direction at 2.07 (भन→भन्नुहोस्,
    सिकाऊ→सिकाउनुहोस्, बताऊ→बताउनुहोस्); this locks the rest of the book.

    Reading all 700 verses against their literals found two shapes:

      * a plain past where the literal is honorific — 2.09 बभूव "भयो" against
        "मौन भए", and 1.26/11.13 अपश्यत् "देख्यो" against "देखे". The
        padachheda then shows a different verb form than the literal.
      * a bare imperative or pronoun where the addressee is honoured — 1.07
        निबोध "जान" and ते "तिमीलाई", 1.11 भवन्तः "तिमीहरू", 3.02 वद "भन",
        5.01 ब्रूहि "भन". The corpus already honours these addressees
        elsewhere (1.03 पश्य=हेर्नुहोस्, 10.18 कथय=भन्नुहोस्, 11.04
        दर्शय=देखाउनुहोस्, 11.46 भव=हुनुहोस्, 1.08/10.12 भवान्=तपाईं).

    Deliberately untouched: उवाच=भने (a reporting verb keeps its base form
    even where the literal says भन्नुभयो), the तिमी forms of Kṛṣṇa→Arjuna,
    and the Sanskrit-singular → Nepali-plural present at 4.23, 5.14 and 5.15
    (हुन्छ/गर्छ against हुन्छन्/गर्छन्), which is number agreement, not
    honorific level."""

    CHANGED = {
        "1.07": [("निबोध", "जान्नुहोस्"), ("ते", "तपाईंलाई")],
        "1.11": [("भवन्तः", "तपाईंहरू")],
        "1.26": [("अपश्यत्", "देखे")],
        "2.09": [("बभूव", "भए")],
        "3.02": [("वद", "भन्नुहोस्")],
        "5.01": [("ब्रूहि", "भन्नुहोस्")],
        "11.13": [("अपश्यत्", "देखे")],
    }

    PLAIN_TO_HON = {
        "भयो": "भए", "देख्यो": "देखे", "गर्यो": "गरे", "आयो": "आए",
        "भन्यो": "भने",
        "जान": "जान्नुहोस्", "भन": "भन्नुहोस्", "हेर": "हेर्नुहोस्",
        "गर": "गर्नुहोस्", "सुन": "सुन्नुहोस्", "उठ": "उठ्नुहोस्",
        "होऊ": "होउनुहोस्", "जाऊ": "जाउनुहोस्", "राख": "राख्नुहोस्",
        "दे": "दिनुहोस्", "बन": "बन्नुहोस्",
        "तिमीलाई": "तपाईंलाई", "तिमीहरू": "तपाईंहरू",
        "तिमी": "तपाईं", "तिम्रो": "तपाईंको",
    }

    def test_reviewed_glosses_carry_the_literal_honorific(self):
        for number, rows in self.CHANGED.items():
            verse = load_verse(number)
            for deva, gloss in rows:
                with self.subTest(verse=number, word=deva):
                    row = next(r for r in rows_of(verse) if r[0] == deva)
                    self.assertEqual(row[3], gloss)

    def test_no_plain_gloss_faces_an_honorific_literal(self):
        """Whole-book: if the literal honours the form, the gloss must too.

        Token-based, so जान inside जान्नुहोस् is not a match. Green across all
        700 verses on 2026-11-23; a new hit is a regression."""
        deva_word = re.compile(r"[\u0900-\u097F]+")
        hits = []
        for verse in all_verses():
            literal_tokens = set(deva_word.findall(verse["lits"]["ne"]))
            for row in rows_of(verse):
                for token in set(deva_word.findall(row[3])):
                    hon = self.PLAIN_TO_HON.get(token)
                    if hon and hon in literal_tokens and token not in literal_tokens:
                        hits.append((verse["n"], row[0], token, hon))
        self.assertEqual(hits, [], f"plain gloss against an honorific literal: {hits}")


class Verse126Survey(unittest.TestCase):
    """2026-11-23: स्थितान् is glossed उपस्थित, and the literal reads
    "उपस्थित देखे" rather than the colloquial "खडा देखे". अपश्यत् itself is
    only "देखे" — उपस्थित belongs to स्थितान्, a separate row, so the
    padachheda is स्थितान्(उपस्थित) … अपश्यत्(देखे)."""

    def test_sthitan_is_upasthit_and_apashyat_is_only_dekhe(self):
        verse = load_verse("1.26")
        rows = {row[0]: row for row in rows_of(verse)}
        self.assertEqual(rows["स्थितान्"][3], "उपस्थित")
        self.assertEqual(rows["अपश्यत्"][3], "देखे")
        self.assertIn("उपस्थित देखे", verse["lits"]["ne"])
        self.assertNotIn("खडा", verse["lits"]["ne"])


class Verse122And140Parity(unittest.TestCase):
    def test_war_undertaking_has_no_extra_great_in_any_literal(self):
        verse = load_verse("1.22")
        samudyama = next(row for row in rows_of(verse) if row[1] == "samudyame")
        self.assertEqual(samudyama[2:], ["in the enterprise", "अभियानमा (प्रयासमा)", "अभियान में (प्रयास में)"])
        self.assertIn("undertaking of war", verse["lits"]["en"])
        self.assertIn("युद्ध-अभियानमा", verse["lits"]["ne"])
        self.assertIn("युद्ध-अभियान में", verse["lits"]["hi"])
        self.assertNotIn("great enterprise", verse["lits"]["en"])
        self.assertNotIn("महायुद्ध", verse["lits"]["ne"])
        self.assertNotIn("महायुद्ध", verse["lits"]["hi"])

    def test_overwhelm_gloss_is_not_weakened_or_intensified(self):
        verse = load_verse("1.40")
        self.assertIn("adharma overwhelms the whole family", verse["lits"]["en"])
        self.assertIn("अधर्मले सम्पूर्ण कुललाई दबाउँछ", verse["lits"]["ne"])
        self.assertIn("अधर्म पूरे कुल को दबा लेता है", verse["lits"]["hi"])


class Verse233Literal(unittest.TestCase):
    """The Nepali literal follows the word-level gloss for अवाप्स्यसि."""

    def test_avapsyasi_and_sin_match_across_all_three_literals(self):
        verse = load_verse("2.33")
        rows = {row[0]: row for row in rows_of(verse)}
        self.assertEqual(rows["अवाप्स्यसि"][2:],
                         ["you will incur", "प्राप्त गर्नेछौ", "प्राप्त करेगा"])
        self.assertIn("you will incur sin", verse["lits"]["en"])
        self.assertIn("तिमीले पाप प्राप्त गर्नेछौ", verse["lits"]["ne"])
        self.assertIn("पाप प्राप्त करेगा", verse["lits"]["hi"])
        self.assertNotIn("पापमा फस्नेछौ", verse["lits"]["ne"])


class WholeBookFidelity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verses = all_verses()
        cls.chapters = {}
        for number in CHAPTERS:
            chapter = json.loads((ROOT / "source" / f"ch{number}.json").read_text())
            cls.chapters[number] = [v for theme in chapter["themes"]
                                    for part in theme["parts"] for v in part["sutras"]]

    def test_the_corpus_is_the_whole_book(self):
        self.assertEqual(len(self.verses), 700)
        self.assertEqual(len({v["n"] for v in self.verses}), 700)

    # ---------------------------------------------------------- A: nothing added

    def test_nothing_added_name_in_a_literal_comes_from_the_rows(self):
        """Every proper name an English literal speaks must be reachable from the
        verse's own rows. A literal that names a person, place or scripture the
        Sanskrit does not is adding, however true the statement may be."""
        hits = set()
        for verse in self.verses:
            row_words = row_vocabulary([verse], LANGUAGES)
            for word in capitalised_names(verse["lits"]["en"]):
                if name_key(word) in row_words:
                    continue
                hits.add((verse["n"], word))
        self.assertEqual(sorted(hits - LITERAL_NAME_BASELINE), [],
                         "a literal names something no word row accounts for")

    def test_nothing_added_name_in_a_paraphrase_is_in_the_literal_or_rows(self):
        """The paraphrase may not introduce a name its own literal keeps back.
        This is "no explanatory gloss inside something presenting as literal" in
        its checkable form. Findings are locked and reported, not silently kept."""
        hits = set()
        for verse in self.verses:
            chapter = verse["n"].split(".")[0]
            row_words = row_vocabulary(self.chapters[int(chapter)], LANGUAGES)
            literal = {name_key(w) for w in EN_WORD.findall(verse["lits"]["en"])}
            for word in capitalised_names(verse["paras"]["en"]):
                base = name_key(word)
                if base in literal or base in row_words:
                    continue
                hits.add((verse["n"], word))
        self.assertEqual(sorted(hits - PARAPHRASE_NAME_BASELINE), [],
                         "a paraphrase names something its literal and rows do not")

    def test_the_name_baselines_have_no_stale_rows(self):
        """An allowance must not outlive the string it allowed."""
        for number, word in LITERAL_NAME_BASELINE:
            literal = load_verse(number)["lits"]["en"]
            self.assertIn(name_key(word),
                          {name_key(w) for w in EN_WORD.findall(literal)},
                          f"{number} no longer says {word}")
        for number, word in PARAPHRASE_NAME_BASELINE:
            verse = load_verse(number)
            chapter = int(number.split(".")[0])
            row_words = row_vocabulary(self.chapters[chapter], LANGUAGES)
            literal = {name_key(w) for w in EN_WORD.findall(verse["lits"]["en"])}
            self.assertNotIn(name_key(word), literal)
            self.assertNotIn(name_key(word), row_words)

    def test_every_negation_baseline_row_is_still_real(self):
        """Each locked negation pair must still be a place where the rule fires.
        A stale pair would hide the next dropped negation."""
        for number, lang in NEGATION_BASELINE_ROWS:
            verse = load_verse(number)
            self.assertTrue(any(r[0].strip() in NEGATOR_ROWS for r in rows_of(verse)),
                            f"{number} no longer has a negator row")
            self.assertEqual(negation_count(verse["lits"][lang], lang), 0,
                             f"{number} {lang} now negates; drop the pair")
        for number, lang in NEGATION_BASELINE_TWO_LANE:
            verse = load_verse(number)
            counts = {l: (negation_count(verse["lits"][l], l),
                          negation_count(verse["paras"][l], l)) for l in LANGUAGES}
            self.assertEqual(counts[lang], (0, 0),
                             f"{number} {lang} negates now; drop the pair")
            self.assertTrue(all(min(counts[o]) >= 1 for o in LANGUAGES if o != lang),
                            f"{number} {lang}: a sibling stopped negating")

    def test_every_number_baseline_verse_still_has_a_row_numeral(self):
        for number in NUMBER_BASELINE:
            verse = load_verse(number)
            wanted = set()
            for row in rows_of(verse):
                gloss = row[GLOSS["en"]].lower()
                for word in NUMBER_FORMS:
                    if re.search(r"\b" + word + r"\b", gloss):
                        wanted.add(word)
            self.assertTrue(wanted, f"{number} has no numbered row; drop it")
            still_missing = any(
                not any(form in verse["lits"][lang] for form in NUMBER_FORMS[word])
                for word in wanted for lang in ("ne", "hi"))
            self.assertTrue(still_missing,
                            f"{number} now carries every numeral; drop it")

    def test_every_vocative_baseline_verse_still_has_an_address(self):
        for number in VOCATIVE_BASELINE:
            verse = load_verse(number)
            deva = [row for row in rows_of(verse)
                    for lang in ("ne", "hi") if row[GLOSS[lang]].startswith("हे ")]
            self.assertTrue(deva, f"{number} has no Devanagari address row; drop it")
        for number, sa in EN_VOCATIVE_BASELINE:
            verse = load_verse(number)
            self.assertIn(sa, [row[0] for row in rows_of(verse)],
                          f"{number} no longer carries the address {sa}")

    def test_the_exemptions_do_not_cover_the_names_they_must_not(self):
        """A guard on the baselines themselves: the glossary of the house style
        may not grow into a hole that hides an invented name."""
        self.assertLess(len(LITERAL_NAME_BASELINE), 20)
        self.assertLess(len(PARAPHRASE_NAME_BASELINE), 35)

    # ------------------------------------------------------ B: cross-language lag

    def test_lag_no_lane_stops_mid_phrase_where_siblings_end_a_sentence(self):
        """The 12.03 shape, run over all 700 verses and all three languages."""
        bad = []
        for verse in self.verses:
            for kind in ("lits", "paras"):
                bad.extend(truncated_lanes(verse, kind))
        self.assertEqual(bad, [],
                         "a rendering stops mid-phrase where its siblings do not")

    def test_lag_no_paraphrase_carries_far_less_than_its_literal(self):
        """A paraphrase carrying under LAG_FLOOR of its own literal's clause items,
        where both sibling paraphrases carry at least twice as much, renders less
        than the verse for the same passage."""
        lagging = set()
        for verse in self.verses:
            ratios = {lang: item_ratio(verse, lang) for lang in LANGUAGES}
            for lang in LANGUAGES:
                others = [ratios[o] for o in LANGUAGES if o != lang]
                if ratios[lang] < LAG_FLOOR and min(others) > 2 * ratios[lang]:
                    lagging.add((verse["n"], lang))
        self.assertEqual(sorted(lagging - LAG_BASELINE), [],
                         "one paraphrase is far shorter than its literal and both siblings")

    def test_lag_baseline_entries_are_still_lagging(self):
        """Removing a baseline row is how a paraphrase gets tightened; a stale row
        would hide a real one."""
        for number, lang in LAG_BASELINE:
            verse = load_verse(number)
            ratios = {l: item_ratio(verse, l) for l in LANGUAGES}
            others = [ratios[o] for o in LANGUAGES if o != lang]
            self.assertLess(ratios[lang], min(others),
                            f"{number} {lang} is no longer the short lane")

    # ----------------------------------------------------------------- C: parity

    def test_parity_negation_when_the_sanskrit_negates(self):
        """A verse with an explicit न/मा row must negate in all three literals:
        15.16's dropped negation, stated from the rows instead of from a banned
        reading."""
        missing = set()
        for verse in self.verses:
            rows = rows_of(verse)
            if not any(row[0].strip() in NEGATOR_ROWS for row in rows):
                continue
            for lang in LANGUAGES:
                if negation_count(verse["lits"][lang], lang) == 0:
                    missing.add((verse["n"], lang))
        self.assertEqual(sorted(missing - NEGATION_BASELINE_ROWS), [],
                         "the Sanskrit negates but a literal carries no negation")

    def test_parity_negation_where_two_lanes_negate(self):
        """When the Sanskrit row itself is a negator (न/मा/नैव) and both siblings
        negate in both their literal and their paraphrase, the third lane negating
        in neither has dropped the negation.

        The negator-row condition is what makes this a fidelity rule instead of a
        search for negative particles: without it, 15 verses flag where English
        merely lacks a "not" that Nepali happens to spell with a negative verb.
        With it the rule has six hits, all read, all a negation the language
        carries by other means."""
        missing = set()
        for verse in self.verses:
            if not any(row[0].strip() in NEGATOR_ROWS for row in rows_of(verse)):
                continue
            counts = {lang: (negation_count(verse["lits"][lang], lang),
                             negation_count(verse["paras"][lang], lang))
                      for lang in LANGUAGES}
            for lang in LANGUAGES:
                others = [counts[o] for o in LANGUAGES if o != lang]
                if counts[lang] == (0, 0) and all(min(o) >= 1 for o in others):
                    missing.add((verse["n"], lang))
        self.assertEqual(sorted(missing - NEGATION_BASELINE_TWO_LANE), [],
                         "one language negates nowhere while both others negate twice")

    def test_parity_numbers_in_the_literals(self):
        """A row that glosses a number obliges both Devanagari literals to carry
        that number. A paraphrase may compress it; a literal may not lose it.

        The unit is the verse, not the row: a verse may word the same number in two
        rows (सेनयोः "of the two armies" and उभयोः "of both"), and one rendering of
        "two" satisfies both."""
        missing = set()
        for verse in self.verses:
            wanted = set()
            for row in rows_of(verse):
                gloss = row[GLOSS["en"]].lower()
                for word in NUMBER_FORMS:
                    if re.search(r"\b" + word + r"\b", gloss) and not (
                            "one's" in gloss or "one who" in gloss or "no one" in gloss):
                        wanted.add(word)
            for word in wanted:
                for lang in ("ne", "hi"):
                    if not any(form in verse["lits"][lang] for form in NUMBER_FORMS[word]):
                        missing.add(verse["n"])
        self.assertEqual(sorted(missing - NUMBER_BASELINE), [],
                         "a number the row glosses is absent from a literal")

    def test_parity_every_english_vocative_row_reaches_the_literal(self):
        """F12-F16 as a live rule: an "O X" row must have its X in the English
        literal. Driven from rows, so 3.07's avagraha cannot hide its address."""
        missing = set()
        for verse in self.verses:
            literal = verse["lits"]["en"].lower()
            for row in vocative_rows(verse):
                core = re.sub(r"\s*\([^)]*\)", "", row[GLOSS["en"]])[2:].strip()
                if core and core.lower() not in literal:
                    missing.add((verse["n"], row[0]))
        self.assertEqual(sorted(missing - EN_VOCATIVE_BASELINE), [],
                         "an English address row is missing from its literal")

    def test_parity_every_devanagari_vocative_row_reaches_the_literal(self):
        """The same rule in ne/hi, against the row's own address rather than the
        Sanskrit stem: भूतेश is rendered प्राणीका स्रोत in the Nepali row."""
        missing = set()
        for verse in self.verses:
            for row in rows_of(verse):
                for lang in ("ne", "hi"):
                    gloss = row[GLOSS[lang]]
                    if not gloss.startswith("हे "):
                        continue
                    if not address_survives(gloss[3:], verse["lits"][lang]):
                        missing.add(verse["n"])
        self.assertEqual(sorted(missing - VOCATIVE_BASELINE), [],
                         "an address the row carries is missing from the literal")

    def test_the_vocative_rules_cannot_pass_vacuously(self):
        """If the rows stopped marking addresses, both vocative rules would pass
        while checking nothing."""
        addresses = [(verse["n"], row[0]) for verse in self.verses
                     for row in vocative_rows(verse)]
        self.assertGreaterEqual(len(addresses), 130)
        self.assertIn(("3.07", "अर्जुन"), addresses)
        self.assertNotIn("अर्जुन", load_verse("3.07")["d"])
        deva = [(verse["n"], lang) for verse in self.verses for row in rows_of(verse)
                for lang in ("ne", "hi") if row[GLOSS[lang]].startswith("हे ")]
        self.assertGreaterEqual(len(deva), 200)

    def test_nothing_added_no_lane_asserts_selfishness_the_sanskrit_lacks(self):
        """The owner's ruling, 2026-11-12: "we cannot add anything that's not
        there in the sanskrit."

        सङ्कल्प is resolve/planning — Śaṅkara: "expectation, anticipation, of
        results"; Sivananda: "the imagining faculty … that makes plans for the
        future". It is never *selfishness*, which no Sanskrit word in 6.02,
        4.19, 6.04, 6.24, 12.16 or 14.25 states. सर्वारम्भ is "undertakings",
        not "selfish undertakings". The old house gloss asserted the motive
        anyway; eighteen strings were corrected.

        The historical sweep removed unsupported selfishness in 3.15, 3.03,
        5.02 and 13.24. The later paraphrase review removed 3.09's exemption:
        the alternative to sacrificial action is not necessarily limited to
        explicitly selfish action. 18.02 has काम्यानाम् and expresses desire,
        not selfishness. See docs/paraphrase-review-2026-11.md."""
        hits = set()
        for verse in self.verses:
            for kind in ("lits", "paras"):
                for language in LANGUAGES:
                    text = verse[kind][language]
                    if ("selfish" in text) if language == "en" else ("स्वार्थ" in text):
                        hits.add((verse["n"], language))
        self.assertEqual(sorted(hits), [],
                         "a lane asserts a selfish motive no word of the verse states")
        # one consistent house gloss for सङ्कल्प, and the rows carry no motive
        for number in ("6.02", "4.19", "6.04", "6.24"):
            for row in rows_of(load_verse(number)):
                if row[0].startswith("सङ्कल्प"):
                    self.assertNotIn("selfish", row[2],
                                     f"{number} {row[0]} still glosses the motive")
        self.assertEqual([r[2] for r in rows_of(load_verse("4.19"))
                          if r[0] == "सङ्कल्प"], ["resolve"])
    def test_no_lane_is_written_in_the_other_language(self):
        """A real defect caught by eye, not by a check: 6.44's Hindi paraphrase
        was written in Nepali (`ऊ … अघि बढ्छ … पुग्छ`) while claiming the hi lane.
        It passed every gate — the overlap was 0.491 because a Nepali sentence
        shares little with a Hindi literal — and only the before/after dump for
        the commit message exposed it.

        The markers below are function words that are native to one language and
        do not occur in the other's Gītā register. Verified at zero hits across
        all 700 verses x 2 lanes x 2 languages before being pinned. They are a
        contamination net, not a language model: a short lane with no marker
        could still be wrong, and this test cannot see that."""
        nepali_markers = ("छ", "छन्", "हरू", "तिमी", "भए", "भयो", "गर्छ", "गर्नु",
                          "कोही", "उसले", "हुँदैन", "भन्नुभयो", "गरेर", "गर्दै",
                          "छैन", "सक्दैन", "हुँदै", "पर्छ", "दिन्छ", "भन्छ")
        hindi_markers = ("है", "हैं", "नहीं", "वाला", "वाले", "किन्तु", "हुआ",
                         "हुई", "गया", "गई", "था", "थी", "जिस", "उसी", "मुझे",
                         "करता", "करते", "होता", "होते", "और", "भी")

        def occurs(text, word):
            return re.search(r"(?<![\u0900-\u097F])" + re.escape(word) +
                             r"(?![\u0900-\u097F])", text) is not None

        for verse in self.verses:
            for kind in ("lits", "paras"):
                for word in nepali_markers:
                    self.assertFalse(occurs(verse[kind]["hi"], word),
                                     f"{verse['n']} {kind}.hi looks Nepali: {word}")
                for word in hindi_markers:
                    self.assertFalse(occurs(verse[kind]["ne"], word),
                                     f"{verse['n']} {kind}.ne looks Hindi: {word}")



    # ------------------------------------------------------ D: term substitution
    #
    # The class the semantic audit named and left open: a literal that replaces
    # the word its own row glosses with a different one. It carries no name, no
    # number and no negator, so every check above passes it. Both defects the
    # 2026-11-12 reading found belong here —
    #
    #   4.32  ब्रह्मणः  "of Brahman (the Vedas)"    -> literal "the scriptures"
    #   6.44  शब्दब्रह्म "the word-Brahman (Vedas)"  -> literal "the mere word of the Vedas"
    #
    # — and neither a token scan of the glosses nor a stemmed alignment recovers
    # them: "scripture" and "Veda" are both in the house vocabulary elsewhere, so
    # a book-wide vocabulary test licenses the very substitution it should catch.
    # What does recover them is the house's own mark of a *term*: a parenthetical.

    def test_a_gloss_term_with_an_explanation_reaches_its_literal(self):
        """A row gloss shaped `term (explanation)` names a term and explains it.

        The literal must carry the term. Carrying only the explanation is the
        4.32/6.44 defect: the translation has quietly swapped the word for a
        gloss of it. This rule is true of both known defects retrospectively
        ("of Brahman (the Vedas)" -> "the scriptures"; "the word-Brahman (Vedas)"
        -> "the mere word of the Vedas").

        **What it cannot see.** Only 68 of the 9,389 rows carry a parenthetical.
        A row glossed with a bare synonym — "duty" for धर्म, "nature" for
        प्रकृति — leaves no term mark and is invisible here. This check is a
        floor under the substitution class, not a proof of fidelity.
        """
        hits = []
        for verse in self.verses:
            for row in rows_of(verse):
                match = PARENTHETICAL.match(row[2] or "")
                if not match:
                    continue
                term = _en_gloss_stems(match.group(1))
                if not term:
                    continue
                if not _literal_has_any(verse["lits"]["en"], term):
                    hits.append((verse["n"], row[0], row[2]))
        # Each entry below was read against its verse on 2026-11-12. Every one is
        # a name-pair or an additive note, not a substitution of a doctrinal term;
        # the reason is in TERM_PAIR_EXEMPT so a new kind of hit is red.
        exempt = TERM_PAIR_EXEMPT | TERM_IN_COMPOUND
        self.assertEqual([h for h in hits if h[:2] not in exempt], [],
                         "a literal drops the term its own row glosses")

    def test_every_term_pair_exemption_is_still_a_real_pair(self):
        """The exemptions are read, not assumed: the row must still be shaped
        `term (explanation)` and the literal must still name the one the gloss
        explains — the pair itself, not the term the check wants."""
        for number, deva in sorted(TERM_PAIR_EXEMPT):
            verse = load_verse(number)
            rows = [r for r in rows_of(verse) if r[0] == deva]
            self.assertTrue(rows, f"{number} {deva} is no longer a row")
            gloss = rows[-1][2]
            match = PARENTHETICAL.match(gloss or "")
            self.assertIsNotNone(match, f"{number} {deva} lost its parenthetical")
            if (number, deva) in TERM_NOTE_NOT_EXPLANATION:
                continue
            # The exemption's own claim: the literal uses one of the pair.
            pair = _en_gloss_stems(match.group(1)) | _en_gloss_stems(match.group(2))
            self.assertTrue(_literal_has_any(verse["lits"]["en"], pair),
                            f"{number} {deva}: the literal uses neither half of the pair")

    def test_a_name_is_spelled_the_way_the_verses_rows_spell_it(self):
        """`Gudākeśa` in 1.24 against `Guḍākeśa` in that verse's own row and in
        three other verses (2.09, 10.20, 11.07). Devanagari गुडाकेश has the
        retroflex ḍ, so the row is right and 1.24's literal dropped it.

        The comparison is name-against-gloss, not name-against-IAST: a row's
        IAST is inflected (`guḍākeśena`, `guḍākeśaḥ`) while a literal's name is
        nominative, so the only fair check is whether the house writes *this*
        name this way anywhere in its own glosses. A spelling the glosses use is
        licensed; a respelling they never use is the finding.

        Deliberately narrow. It cannot see a name the rows never gloss in
        English (the whole of an addressee's IAST may be a bare word), it says
        nothing about whether the name is the right one, and case differences
        alone are the house's convention (`Kaunteya` in a literal, `kaunteya`
        in a gloss) rather than a disagreement. `Bharata` for भारत is licensed
        because the row that glosses it already writes "Bharata", and `Brāhmī`
        because `brāhmī` has no retroflex to lose — ṛ is inherent in ब्राह्मी.
        """
        # folded gloss spelling -> the exact spellings the house uses
        house = collections.defaultdict(set)
        for verse in self.verses:
            for row in rows_of(verse):
                for word in EN_WORD.findall(row[2] or ""):
                    if word[:1].isupper():
                        house[_fold_diacritics(word)].add(word)
        hits = []
        for verse in self.verses:
            local = collections.defaultdict(set)
            for row in rows_of(verse):
                for word in EN_WORD.findall(row[2] or ""):
                    if word[:1].isupper():
                        local[_fold_diacritics(word)].add(word)
            if not local:
                continue
            for word in EN_WORD.findall(verse["lits"]["en"]):
                word = word.strip("’'")
                if len(word) < 4 or not word[:1].isupper():
                    continue
                if word.lower() in EN_STOP or word in GLUE:
                    continue
                spellings = local.get(_fold_diacritics(word))
                if spellings and word not in spellings:
                    hits.append((verse["n"], word, sorted(spellings)))
        # 1.24 `Gudākeśa` was this check's only finding; it is corrected and a
        # revert is red, because the old spelling is not in the house's glosses.
        self.assertEqual(hits, [],
                         "a name is spelled differently from its own gloss")

    def test_the_one_two_four_literal_spells_gudakesa_with_the_retroflex(self):
        """1.24. The row is `guḍākeśena` and its gloss "by Guḍākeśa"; 2.09, 10.20
        and 11.07 spell the same name the same way. Devanagari गुडाकेश is
        retroflex ḍ, so the literal's `Gudākeśa` was the only dental spelling in
        the book — a letter short, not a different name. Pinned in all four lanes
        the name reaches."""
        verse = load_verse("1.24")
        self.assertIn("Guḍākeśa", verse["lits"]["en"])
        self.assertNotIn("Gudākeśa", verse["lits"]["en"])
        self.assertIn("गुडाकेश", verse["lits"]["ne"])
        self.assertIn("गुडाकेश", verse["lits"]["hi"])
        self.assertEqual([r[2] for r in rows_of(verse) if r[1] == "guḍākeśena"],
                         ["by Guḍākeśa (Arjuna)"])
        # and the spelling the rest of the book uses is the one now in 1.24
        for number in ("2.09", "10.20", "11.07"):
            rows = [r for r in rows_of(load_verse(number)) if "guḍākeś" in r[1]]
            self.assertTrue(rows, number)
            self.assertTrue(any("Guḍākeśa" in r[2] for r in rows), number)

    def test_the_row_to_literal_substitution_census_is_measured(self):
        """The census behind this class, kept honest and kept visible.

        For every row, does the English literal carry the row's own (bare) head
        gloss — or a head gloss the same Sanskrit word carries anywhere in the
        book? On 2026-11-12 that was **1,022 rows in 515 verses** that carry
        neither. All 1,022 are synonymy, not substitution: the literal renders
        दृष्ट्वा "having seen" as "seeing", युयुत्सवः "desiring to fight" as
        "eager for battle", अभिरक्षितम् "protected" as "guarded". None of them
        was edited, and none can be found by this rule — which is why the
        census is asserted as a *measured ceiling* rather than as zero.

        The check that does find substitution is the parenthetical one above:
        the house's own marker that a gloss is `term (explanation)`.

        **What this cannot see.** Everything a synonym can hide. If a literal
        swaps a word for a near-synonym the rows never pair it with, this number
        does not move and the parenthetical rule does not fire. That is exactly
        why the per-verse ledger, not this file, remains the fidelity record.
        """
        census = 0
        for verse in self.verses:
            carried = set()
            for word in EN_WORD.findall(verse["lits"]["en"]):
                carried |= _fold_en(word.lower().strip("’'"))
            for row in rows_of(verse):
                head = _en_gloss_stems(_row_term(row[2]))
                if not head:
                    continue
                if carried & head:
                    continue
                census += 1
        self.assertEqual(census, ROW_LITERAL_CENSUS,
                         "the row-to-literal substitution census moved; read the "
                         "new rows before changing this number")

class Verse229Reading(unittest.TestCase):
    def test_hearing_does_not_imply_nobody_knows(self):
        verse = load_verse("2.29")
        self.assertIn("someone does not know it even after hearing", verse["lits"]["en"])
        self.assertIn("कोही सुनेर पनि", verse["lits"]["ne"])
        self.assertIn("कोई सुनकर भी", verse["lits"]["hi"])
        self.assertEqual(verse["flow"][-1]["words"][-1][2], "someone")


if __name__ == "__main__":
    unittest.main()


# ------------------------- D: the term a gloss names, carried into the literal
#
# The class these four checks cover was the last mechanical hole the semantic
# audit named: a literal that *substitutes* the word its own row glosses. It uses
# no name, number or negator, so every other check in this file and in
# test_semantic_audit.py passed it. Both defects the 2026-11-12 sweep found by
# eye belong to it:
#
#   4.32  ब्रह्मणः  row "of Brahman (the Vedas)"
#                   literal "the scriptures"            — the gloss replaced its headword
#   6.44  शब्दब्रह्म row "the word-Brahman (Vedas)"
#                   literal "the mere word of the Vedas" — same substitution
#
# **What these checks can see.** A row whose gloss carries a parenthetical is a
# *term plus explanation* — the house's own mark for "this is the word, this is
# what it means". The literal must carry the term; carrying only the explanation
# is the defect. Retrospectively, that rule is true of 4.32 and 6.44.
#
# **What they cannot see.** A row glossed with a bare synonym ("duty" for धर्म)
# is invisible: nothing here knows that "duty" and "righteousness" are the same
# Sanskrit word, and the house uses both. A substitution expressed through a
# synonym pair the rows never record leaves no trace. Nothing here reads a verb,
# a case relation or a tense. This is a floor on substitution, not a proof of
# fidelity — the per-verse ledger is still the record.

PARENTHETICAL = re.compile(r"^(.*?)\s*\(([^)]*)\)\s*$")


def _en_gloss_stems(gloss_text):
    """Content-word stems of an English gloss."""
    out = set()
    for word in EN_WORD.findall(gloss_text or ""):
        low = word.lower().strip("’'")
        if low in EN_STOP or low in EN_NUMBER_WORDS:
            continue
        if len(low) <= 1:
            continue
        out.add(_en_stem(low))
    return out


# The numbers the book spells in words; a numeral is a class check of its own
# (test_parity_numbers_in_the_literals), so they are not "content" here.
EN_NUMBER_WORDS = set("""one two three four five six seven eight nine ten eleven
twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty
thirty forty fifty sixty seventy eighty ninety hundred thousand million
first second third fourth fifth sixth seventh eighth ninth tenth eleventh
twelfth half twice once""".split())

_EN_SUFFIX = ("ations", "ation", "ments", "ment", "nesses", "ness", "ingly", "ings",
              "ing", "ies", "ied", "ed", "es", "ly", "er", "ers", "est", "al",
              "ic", "ous", "ive", "ful", "less", "able", "ible", "ance", "ence",
              "ity", "ties", "s")


def _en_stem(word):
    """A small suffix stripper, not a stemmer.

    It is deliberately conservative: a stem that is too short merges unrelated
    words (guṇas/guṇa is wanted; "self"/"selves" is not). Where it under-strips,
    the effect is a duplicate hit, which the census read; where it over-strips,
    it could hide a substitution, so the minimum base is four characters.
    """
    for suffix in _EN_SUFFIX:
        if not word.endswith(suffix) or word.endswith(("ss", "ee", "ll")):
            continue
        base = word[:-len(suffix)]
        if len(base) >= 4:
            return base + ("y" if suffix in ("ies", "ied") else "")
    return word


def _fold_en(word):
    stems = {_en_stem(word)}
    stems |= {s[:-1] for s in list(stems) if len(s) > 4 and s.endswith("e")}
    return stems


def _loan_key(word):
    """One key for a Sanskrit loanword however the house writes it in English.

    `rajas` / `rajo` / `raja` fold together; so do `guṇa` / `guṇas` / `sattva` /
    `sattvic`, `veda` / `Vedas`, `prakṛti` / `prakṛtiḥ`. The fold is a consonant
    skeleton: diacritics off, the English suffix stripped, then the trailing
    vowel or sibilant off. It is deliberately narrow — `Bhīma` and `Bhīṣma` keep
    their different consonants, `Kaunteya` and `Kuntī` stay different words —
    because a fold wide enough to merge those would license any substitution.
    """
    stripped = _fold_diacritics(word).replace("ṃ", "m").replace("ḥ", "h")
    skeleton = _en_stem(stripped)
    return skeleton.rstrip("aeiouāīūsh").replace("ṃ", "m") or skeleton


def _literal_has_any(literal, words):
    """True when the literal carries one of these words, folded two ways: the
    English stem, and the loanword skeleton the glosses themselves use."""
    carried = set()
    for word in EN_WORD.findall(literal or ""):
        low = word.lower().strip("’'")
        carried |= _fold_en(low)
        carried.add(_loan_key(low))
    for stem in words:
        if stem in carried or _loan_key(stem) in carried:
            return True
    return False


# A row gloss's *head* is the words before its parenthetical; the parenthetical
# is the house explaining the term, not a second way to say it.
def _row_term(gloss):
    match = PARENTHETICAL.match(gloss or "")
    return (match.group(1) if match else gloss).strip()


class ChapterThreeToSixReviewRegressions(unittest.TestCase):
    def test_202_paraphrase_preserves_the_aryan_quality_and_three_consequences(self):
        p = load_verse("2.02")["paras"]
        self.assertIn("noble person", p["en"])
        self.assertIn("brings no heaven", p["en"])
        self.assertIn("dishonour", p["en"])
        self.assertIn("कुलीन व्यक्तिलाई", p["ne"])
        self.assertIn("स्वर्ग दिलाउँदैन", p["ne"])
        self.assertIn("बदनामी", p["ne"])
        self.assertIn("आर्य को", p["hi"])
        self.assertIn("स्वर्ग नहीं", p["hi"])
        self.assertIn("अपकीर्ति", p["hi"])

    def test_332_english_keeps_the_full_judgment_and_find_fault_clause(self):
        en = load_verse("3.32")["paras"]["en"]
        for phrase in ("find fault", "do not follow", "deluded in all knowledge",
                       "ruined", "without understanding"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, en)

    def test_339_retains_the_insatiable_fire_qualifier(self):
        p = load_verse("3.39")["paras"]
        self.assertIn("insatiable fire", p["en"])
        self.assertIn("तृप्त पार्नै नसकिने आगोजस्तै", p["ne"])
        self.assertIn("अतृप्त अग्नि", p["hi"])

    def test_342_hindi_keeps_all_four_levels_of_the_hierarchy(self):
        hi = load_verse("3.42")["paras"]["hi"]
        for phrase in ("इन्द्रियाँ श्रेष्ठ", "इन्द्रियों से ऊपर मन",
                       "मन से ऊपर बुद्धि", "बुद्धि से परे वह आत्मा"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, hi)

    def test_413_paraphrases_do_not_add_that_the_creator_stands_beyond_the_orders(self):
        p = load_verse("4.13")["paras"]
        self.assertIn("imperishable non-doer", p["en"])
        self.assertNotIn("beyond them all", p["en"])
        self.assertIn("अविनाशी अकर्ता", p["ne"])
        self.assertIn("अविनाशी अकर्ता", p["hi"])
        for lang in LANGUAGES:
            self.assertNotIn("सबैभन्दा पर", p[lang])
            self.assertNotIn("सबसे परे", p[lang])


class ChapterSevenToTwelveReviewRegressions(unittest.TestCase):
    def test_812_places_the_breath_at_the_head_instead_of_saying_it_rises(self):
        p = load_verse("8.12")["paras"]
        self.assertIn("fix the breath at the crown", p["en"])
        self.assertNotIn("breath rising", p["en"])
        self.assertIn("प्राणलाई शिरमा स्थिर राख", p["ne"])
        self.assertIn("प्राण को सिर पर स्थिर कर", p["hi"])

    def test_904_nepali_keeps_the_unmanifest_form_and_not_in_them_claim(self):
        ne = load_verse("9.04")["paras"]["ne"]
        self.assertIn("अप्रकट स्वरूप", ne)
        self.assertIn("म तिनीहरूमा अवस्थित छैन", ne)
        self.assertNotIn("सीमित छैन", ne)

    def test_1029_renders_samyamatam_as_those_who_restrain(self):
        v = load_verse("10.29")
        row = next(r for r in rows_of(v) if r[0] == "संयमताम्")
        self.assertEqual(row[2:], ["among those who restrain", "संयम गर्नेहरू (मा)",
                                   "संयम करने वालों (में)"])
        for lang, literal_phrase, para_phrase in (
            ("en", "among those who restrain", "among those who discipline"),
            ("ne", "संयम गर्नेहरूमा", "संयमको जिम्मा लिनेहरूमा यम"),
            ("hi", "संयम करने वालों में", "संयम करने वालों के यम"),
        ):
            with self.subTest(lang=lang):
                self.assertIn(literal_phrase, v["lits"][lang])
                self.assertIn(para_phrase, v["paras"][lang])

    def test_1205_does_not_add_an_absolute_to_the_unmanifest_goal(self):
        p = load_verse("12.05")["paras"]
        self.assertIn("unmanifest", p["en"])
        self.assertIn("अव्यक्त", p["ne"])
        self.assertIn("अव्यक्त", p["hi"])
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assertNotIn("Absolute", p[lang])
                self.assertNotIn("परमात्मा", p[lang])

    def test_1217_hindi_does_not_narrow_good_and_evil_to_actions(self):
        hi = load_verse("12.17")["paras"]["hi"]
        self.assertIn("शुभ-अशुभ दोनों का त्यागी", hi)
        self.assertNotIn("दोनों कर्म", hi)


class ChapterThirteenToEighteenReviewRegressions(unittest.TestCase):
    def test_1305_paraphrase_preserves_intellect_and_the_unmanifest(self):
        p = load_verse("13.05")["paras"]
        self.assertIn("intellect, the unmanifest", p["en"])
        self.assertNotIn("reasoning mind", p["en"])
        self.assertIn("बुद्धि, अव्यक्त", p["ne"])
        self.assertIn("बुद्धि, अव्यक्त", p["hi"])

    def test_1308_names_sense_objects_not_only_pleasures(self):
        p = load_verse("13.08")["paras"]
        self.assertIn("unattached to sense-objects", p["en"])
        self.assertIn("इन्द्रियविषयमा नटाँसिनु", p["ne"])
        self.assertIn("इन्द्रिय-विषयों से विरक्त", p["hi"])

    def test_1402_says_unity_of_being_not_unqualified_identity(self):
        p = load_verse("14.02")["paras"]
        self.assertIn("share my nature", p["en"])
        self.assertIn("मेरो समान स्वरूप", p["ne"])
        self.assertIn("मेरे समान स्वभाव", p["hi"])
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assertNotIn("become one with me", p[lang])

    def test_1516_does_not_add_self_to_kutastha(self):
        p = load_verse("15.16")["paras"]
        self.assertIn("the unchanging is the imperishable", p["en"])
        self.assertNotIn("unchanging Self", p["en"])
        self.assertIn("नबदलिने नै अक्षर", p["ne"])
        self.assertIn("न बदलने वाला ही अक्षर", p["hi"])
        self.assertNotIn("आत्म-तत्त्व", p["hi"])

    def test_1517_preserves_imperishable_and_entering_the_worlds(self):
        p = load_verse("15.17")["paras"]
        self.assertIn("imperishable Lord who enters", p["en"])
        self.assertIn("अविनाशी स्वामी", p["ne"])
        self.assertIn("तीनै लोकभित्र पसेर", p["ne"])
        self.assertIn("अविनाशी स्वामी", p["hi"])
        self.assertIn("तीनों लोकों में प्रवेश करके", p["hi"])
        self.assertNotIn("व्याप्त होकर", p["hi"])

    def test_1812_does_not_turn_the_statement_into_an_instruction(self):
        en = load_verse("18.12")["paras"]["en"]
        self.assertIn("After death, action yields", en)
        self.assertIn("for those who have not renounced", en)
        self.assertIn("renouncers never receive them", en)
        self.assertNotIn("Cling to results", en)

    def test_1817_names_the_egoistic_notion_of_doership(self):
        verse = load_verse("18.17")
        rows = {row[1]: row[2:] for row in rows_of(verse)}
        self.assertEqual(rows["ahaṁkṛtaḥ"], ["egoistic", "अहंकारयुक्त", "अहंकारयुक्त"])
        self.assertEqual(rows["bhāvaḥ"], ["notion", "धारणा", "धारणा"])
        self.assertIn("notion of “I am the doer”", verse["lits"]["en"])
        self.assertIn("‘म कर्ता हुँ’ भन्ने अहंकारयुक्त धारणा", verse["lits"]["ne"])
        self.assertIn("‘मैं कर्ता हूँ’ की अहंकारयुक्त धारणा", verse["lits"]["hi"])

    def test_1843_explains_ishvarabhava_as_capacity_to_govern(self):
        verse = load_verse("18.43")
        row = next(row for row in rows_of(verse) if row[1] == "īśvarabhāvaḥ")
        self.assertEqual(row[2:], ["capacity to govern", "शासन गर्ने सामर्थ्य", "शासन करने का सामर्थ्य"])
        self.assertIn("capacity to govern", verse["lits"]["en"])
        self.assertIn("शासन गर्ने सामर्थ्य", verse["lits"]["ne"])
        self.assertIn("शासन करने का सामर्थ्य", verse["lits"]["hi"])

    def test_1861_does_not_add_a_wheel_or_replace_maya_with_power(self):
        p = load_verse("18.61")["paras"]
        self.assertIn("through māyā", p["en"])
        self.assertNotIn("wheel", p["en"])
        self.assertIn("माया के माध्यम से", p["hi"])
        self.assertNotIn("शक्ति के चक्र", p["hi"])

    def test_1864_keeps_again_and_does_not_add_friend_or_final(self):
        p = load_verse("18.64")["paras"]
        self.assertIn("Listen once more", p["en"])
        self.assertNotIn("final", p["en"])
        self.assertIn("फेरि सुन", p["ne"])
        self.assertNotIn("मित्र", p["ne"])
        self.assertIn("फिर से सुन", p["hi"])
        self.assertNotIn("अन्तिम", p["hi"])

    def test_1866_does_not_add_adharma_or_doership(self):
        p = load_verse("18.66")["paras"]
        self.assertIn("Set every dharma aside", p["en"])
        self.assertNotIn("adharma", p["en"])
        self.assertNotIn("being the doer", p["en"])
        self.assertIn("सब धर्म पन्छाएर", p["ne"])
        self.assertNotIn("अधर्म", p["ne"])
        self.assertIn("सारे धर्म छोड़कर", p["hi"])
        self.assertNotIn("अधर्म", p["hi"])

    def test_1330_does_not_invent_a_root_or_branching_metaphor(self):
        en = load_verse("13.30")["paras"]["en"]
        self.assertIn("grounded in a single reality and emanating from that alone", en)
        self.assertNotIn("root", en)
        self.assertNotIn("branching", en)
