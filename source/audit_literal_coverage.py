#!/usr/bin/env python3
"""Do the word rows add up to the sentence?

Owner's rule (2026-12-30): a word row is *meaning + (helper)*. The meaning is
what the Sanskrit word says; the bracketed helper is everything the target
language must add to make it read — a postposition, an agreement, a supplied
verb — and nothing else. So for a verse:

    word rows, concatenated  ≈  the literal printed under them

That gives two directions to check, and this tool checks the second:

  * audit_case_markers.py  does the bracket agree with the sentence?
  * this tool              does the sentence contain anything no row accounts
                           for? (a hole) — and does a row contain meaning the
                           sentence never uses? (ballast)

Matching is deliberately forgiving: Nepali and Hindi inflect the tail of the
word, so a literal token is accepted when its stem appears anywhere in that
verse's glosses for the same language, brackets included. Function words
(postpositions that ride inside a bracket, copulas, conjunctions, emphatics)
are not content and are not counted.

Usage:
    python3 source/audit_literal_coverage.py           # summary
    python3 source/audit_literal_coverage.py --list    # holes, verse by verse
    python3 source/audit_literal_coverage.py --write   # + audit/literal-coverage.md
"""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Not content: a sentence needs them, but no Sanskrit word row owns them.
FUNCTION = set("""
मा में को का की के ले से ने लाई को बाट तक सँग साथ द्वारा सम्म पर और र एवं तथा अपि
छ छन् छैन छैनन् हुन्छ हुन्छन् हुन् हो होइन हुदैन हुँदैन होता होते होती है हैं था थे थी थे
भयो भए भएको भएका भइ भई हुँदै होइरहेको गरी गरेर कर करके रहा रहे रही भनेर भन्दै
पनि ही नै तो भी यो त्यो ती यी यो त्यस यस उस इस वह यह तिनी उनी उसले यिनले तिनीहरू
सब सबै सारा सारी दुवै दोनों एक एकै कुनै कोई केही कुछ जो जुन जस जिस जिसको जसको
न नैं मत नहीं हाँ होइन कि कि तर परन्तु किन्तु क्योंकि किनकि जब तब जहाँ त्यहाँ
छौ छु छस् छन् हौ हुनु हुनुहुन्छ हुनुहुन्छन् हुन्थ्यो हुने हुनेछ हुनेछन्
हूँ हूं हुँ हौं हों हुआ हुई हुए हुऐ होकर हुईं
मैं मुझे मुझ मेरा मेरी मेरे तू तुझे तेरा तेरी तेरे हम हमें हमारा हमारी हमारे वह वे
उसे उन्हें उनका उनकी उनके इसने उसने इन्होंने उन्होंने मैंने तूने तुमने आपने
मिली मिला मिले मिलता मिलती मिलते लिया लिए ली लिया गया गई गए गया जाता जाती जाते
करता करती करते करता हूँ कर रहा रही रहे सकता सकती सकते चाहिए चाहिये पड़ता पड़ती
दिया दी दिए देता देती देते हुआ हुई लेता लेती लेते बन जाता बनता बनती बनते
जिसने जिन्होंने जो जिसे जिन्हें जिसका जिसकी जिसके जहाँ वहाँ ऐसा ऐसी ऐसे वैसा वैसी
भएर भई भनी भन्दै भने भन्ने भनिन्छ भनिन्छ। निम्ति लागि वाला वाली वाले केवल मात्र
त्यसैले तसैले जसले जसलाई जसलाई जे जुन जस तेसैले यसैले यसरी त्यसरी जसरी तसरी
आफ्नो आफ्ना आफ्नी आफैं आफै आफ्नै आफ्नै अपने अपनी अपना स्वयं खुद
फिर पुनः पुन: अब अझै यही वही उही त्यही यहीँ त्यहीँ यहीं वहीं
जान जाने जाना किए की किया किये करना करते हुए हुआ
""".split())

# Tail inflections that must not stop a match.
SUFFIX = ('हरूलाई', 'हरूले', 'हरूको', 'हरूमा', 'हरूबाट', 'हरु', 'हरू',
          'लाई', 'बाट', 'सँग', 'द्वारा', 'को', 'का', 'की', 'के', 'ले', 'मा',
          'ने', 'से', 'में', 'पर', 'तक', 'ओर', 'ों', 'ें', 'ौं', 'नै', 'कै',
          'भित्र', 'लागि', 'निम्ति', 'विना', 'बिना', 'रहित', 'सहित')
SUFFIX = tuple(sorted(SUFFIX, key=len, reverse=True))
# Danda (।) and double danda (॥) live at U+0964-0965, *inside* the
# Devanagari block, so a naive range swallowed them into the token and
# 'है।' never matched the stopword 'है'. That alone read as 660 holes.
TOKEN = re.compile(r'[\u0900-\u0963\u0966-\u097F\u0600-\u06FF]+')
# Unicode letters keep IAST proper names intact (Bhīṣma, Pāṇḍava, …).  The
# old ASCII-only expression split those names into meaningless fragments such
# as "bh" and "rtar", which then looked like coverage holes.
TOKEN_EN = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*", re.UNICODE)

# English function words. The Devanagari list above cannot serve here: without
# this, every "the", "of" and "and" reads as a hole. Owner 2026-12-30: always
# check three languages, not two.
EN_FUNCTION = set("""
a an the of to in on at by for from with without into onto upon as is are was
were be been being am do does did doing done has have had having he she it they
them his her its their this that these those there here who whom whose which what
when where why how not no nor and or but if then than so such very too also just
only even still yet both each every all any some more most much many few one two
three four five six seven eight nine ten thus therefore because while though
although whether either neither own same other another i you we us our your my me
him shall will would can could may might must should let s t up down out off over
under again further once about against between through during before after above
below yourself himself herself itself ourselves themselves myself
""".split())


def tokens_en(text):
    return [w.lower() for w in TOKEN_EN.findall(text or '') if w.lower() not in EN_FUNCTION]


def en_keys(token):
    """Return the token and possible singular forms for screening only.

    English orthography is not a single reversible stem: ``heroes`` needs
    ``hero``, while ``houses`` and ``shoes`` need ``house`` and ``shoe``.
    Keeping the original and a few conservative candidates lets the two
    sides match without committing to a bad stem such as ``heroe``.  This is
    deliberately a forgiving *screen*, not a semantic lemmatizer.
    """
    token = token.lower().replace('’', "'")
    keys = {token}
    if token.endswith("'s"):
        token = token[:-2]
        keys.add(token)
    if len(token) <= 3 or token.endswith('ss'):
        return keys
    if len(token) > 4 and token.endswith('ies'):
        keys.add(token[:-3] + 'y')
    if token.endswith('s'):
        # -oes usually takes -es (heroes -> hero), but -oe words take only
        # -s (shoes -> shoe).  Keep the raw key in either case.
        if token.endswith('oes') and token not in {'shoes', 'toes', 'foes', 'canoes'}:
            keys.add(token[:-2])
        else:
            keys.add(token[:-1])
    if len(token) > 4 and token.endswith('es'):
        # Include the sibilant/plural -es candidate as well.  The ordinary
        # final-s candidate above still covers houses, shoes, movies, etc.
        if token.endswith(('ches', 'shes', 'xes', 'zes', 'ses')):
            keys.add(token[:-2])
    return keys


def content_keys(lang, token):
    return en_keys(token) if lang == 'en' else {stem(token)}


def stem(tok):
    for s in SUFFIX:
        if tok.endswith(s) and len(tok) > len(s) + 1:
            return tok[: -len(s)]
    return tok


def tokens(text):
    return [t for t in TOKEN.findall(text or '') if t not in FUNCTION]


def content_tokens(lang, text):
    """The right tokenizer for the language — one number, whichever script."""
    return tokens_en(text) if lang == 'en' else tokens(text)


def sutras():
    for path in sorted(glob.glob(os.path.join(HERE, 'ch*.json'))):
        d = json.load(io.open(path, encoding='utf-8'))
        for t in d.get('themes', []):
            for p in t.get('parts', []):
                for s in p.get('sutras', []):
                    yield s


def audit():
    """(verse, lang, literal, [uncovered tokens], [glosses])"""
    for s in sutras():
        lits = s.get('lits', {})
        flows = s.get('flow', [])
        for idx, lang in ((2, 'en'), (3, 'ne'), (4, 'hi')):
            glosses = [w[idx] for f in flows for w in f.get('words', [])
                       if isinstance(w, list) and len(w) == 5 and w[idx].strip()]
            if not glosses:
                continue
            hay = ' '.join(glosses)
            if lang == 'en':
                hay_keys = set()
                for word in TOKEN_EN.findall(hay):
                    hay_keys.update(en_keys(word))
                holes = [w for w in tokens_en(lits.get(lang, ''))
                         if en_keys(w).isdisjoint(hay_keys)]
                yield s.get('n'), lang, lits.get(lang, ''), holes, glosses
                continue
            hay_stems = {stem(t) for t in tokens(hay)}
            # a literal token is covered when its stem is the stem of some
            # gloss word, or appears inside the gloss text at all
            holes = []
            for tok in tokens(lits.get(lang, '')):
                st = stem(tok)
                if len(st) < 2:
                    continue
                if st in hay_stems or st in hay:
                    continue
                holes.append(tok)
            yield s.get('n'), lang, lits.get(lang, ''), holes, glosses


def ballast():
    """Rows carrying content the literal never uses — the other half of the rule.

    A row may add grammar (that is what the bracket is for) but it may not add
    meaning: if the sentence does not say 'पहुँचते हैं', the row for that word
    must not say it either."""
    for s in sutras():
        lits = s.get('lits', {})
        flows = s.get('flow', [])
        for idx, lang in ((2, 'en'), (3, 'ne'), (4, 'hi')):
            literal = lits.get(lang, '')
            if not literal:
                continue
            # Use the same language-specific tokenizer on both sides.  In
            # particular, English must use tokens_en()/en_keys(); the
            # Devanagari tokenizer used to make the English ballast lane empty.
            lit_keys = set()
            for token in content_tokens(lang, literal):
                lit_keys.update(content_keys(lang, token))
            extra = []
            for f in flows:
                for w in f.get('words', []):
                    if not (isinstance(w, list) and len(w) == 5):
                        continue
                    for tok in content_tokens(lang, w[idx]):
                        keys = content_keys(lang, tok)
                        if not any(len(key) >= 3 for key in keys):
                            continue
                        if keys & lit_keys or any(key in literal for key in keys):
                            continue
                        extra.append(f"{tok}→{w[0]}")
            if extra:
                yield s.get('n'), lang, literal, extra


def summary():
    """(covered, total, pairs, complete) over the whole book, one definition so
    the health report and this script can never quote different numbers."""
    total = covered = pairs = clean = 0
    for _verse, _lang, literal, holes, _glosses in audit():
        n = len(content_tokens(_lang, literal))
        total += n
        covered += n - len(holes)
        pairs += 1
        clean += 0 if holes else 1
    return covered, total, pairs, clean


def main():
    argv = sys.argv[1:]
    total_tok = covered = 0
    verses = 0
    clean = 0
    rows = []
    for verse, lang, literal, holes, glosses in audit():
        verses += 1
        n = len(content_tokens(lang, literal))
        total_tok += n
        covered += n - len(holes)
        if not holes:
            clean += 1
        else:
            rows.append((verse, lang, holes, literal, glosses))
    pct = (100.0 * covered / total_tok) if total_tok else 0.0
    print(f"{verses} verse/language pairs carry word rows")
    print(f"  {covered}/{total_tok} content words of the literals are accounted "
          f"for by a row ({pct:.1f}%)")
    print(f"  {clean}/{verses} pairs account for every word")
    print(f"  {len(rows)} pairs have holes")
    if '--list' in argv or '--write' in argv:
        rows.sort(key=lambda r: -len(r[2]))
        for verse, lang, holes, literal, glosses in rows[:40]:
            print(f"  {verse:<6}{lang} {len(holes):>2} missing: {' '.join(holes[:12])}")
    if '--ballast' in argv:
        n_pairs = n_tok = 0
        for verse, lang, literal, extra in ballast():
            n_pairs += 1
            n_tok += len(extra)
            if n_pairs <= 15:
                print(f"  {verse:<6}{lang} {len(extra):>2} unused: {' '.join(extra[:8])}")
        print(f"ballast: {n_tok} row words in {n_pairs} pairs that the literal never uses")
    if '--write' in argv:
        ballast_rows = list(ballast())
        out = os.path.join(ROOT, 'audit', 'literal-coverage.md')
        buf = io.StringIO()
        buf.write('# Literal coverage screening — not a semantic verdict\n\n')
        buf.write('Generated by `source/audit_literal_coverage.py --write`.\n\n')
        buf.write('A word row is *meaning + (helper)*: the meaning is what the Sanskrit '
                  'word says, the bracketed helper is only what the target language must '
                  'add. So the rows should sum to the literal. This lists the words a '
                  'literal uses that no row accounts for — the holes. **These are screening '
                  'leads for full-verse review, not automatic defects or authorization for '
                  'blanket rewrites.**\n\n')
        buf.write(f'{covered}/{total_tok} content words covered ({pct:.1f}%); '
                  f'{clean}/{verses} verse/language pairs complete.\n\n')
        buf.write('| verse | lang | words no row accounts for |\n|---|---|---|\n')
        for verse, lang, holes, literal, glosses in sorted(rows, key=lambda r: r[0]):
            buf.write(f"| {verse} | {lang} | {' '.join(holes)} |\n")
        buf.write('\n## The other direction: row words the sentence never uses\n\n')
        buf.write('A row may add grammar — that is what the bracket is for — but not '
                  'meaning. These are row words absent from their literal. They remain '
                  'screening leads: synonyms, citation forms, compounds and readable '
                  'helpers require contextual adjudication before any edit.\n\n')
        buf.write(f"Ballast screening: {sum(len(row[3]) for row in ballast_rows)} row words "
                  f"in {len(ballast_rows)} verse/language pairs; not defect verdicts.\n\n")
        buf.write('| verse | lang | row words not in the sentence |\n|---|---|---|\n')
        for verse, lang, literal, extra in ballast_rows:
            buf.write(f"| {verse} | {lang} | {' '.join(extra)} |\n")
        io.open(out, 'w', encoding='utf-8').write(buf.getvalue())
        print(f"wrote {os.path.relpath(out, ROOT)}")


if __name__ == '__main__':
    main()
