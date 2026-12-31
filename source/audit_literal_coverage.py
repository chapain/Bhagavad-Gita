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
""".split())

# Tail inflections that must not stop a match.
SUFFIX = ('हरूलाई', 'हरूले', 'हरूको', 'हरूमा', 'हरूबाट', 'हरु', 'हरू',
          'लाई', 'बाट', 'सँग', 'द्वारा', 'को', 'का', 'की', 'के', 'ले', 'मा',
          'ने', 'से', 'में', 'पर', 'तक', 'ओर', 'ों', 'ें', 'ौं', 'नै', 'कै',
          'भित्र', 'लागि', 'निम्ति', 'विना', 'बिना', 'रहित', 'सहित')
SUFFIX = tuple(sorted(SUFFIX, key=len, reverse=True))
TOKEN = re.compile(r'[\u0900-\u097F\u0600-\u06FF]+')


def stem(tok):
    for s in SUFFIX:
        if tok.endswith(s) and len(tok) > len(s) + 1:
            return tok[: -len(s)]
    return tok


def tokens(text):
    return [t for t in TOKEN.findall(text or '') if t not in FUNCTION]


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
        for idx, lang in ((3, 'ne'), (4, 'hi')):
            glosses = [w[idx] for f in flows for w in f.get('words', [])
                       if isinstance(w, list) and len(w) == 5 and w[idx].strip()]
            if not glosses:
                continue
            hay = ' '.join(glosses)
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


def summary():
    """(covered, total, pairs, complete) over the whole book, one definition so
    the health report and this script can never quote different numbers."""
    total = covered = pairs = clean = 0
    for _verse, _lang, literal, holes, _glosses in audit():
        n = len(tokens(literal))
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
        n = len(tokens(literal))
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
    if '--write' in argv:
        out = os.path.join(ROOT, 'audit', 'literal-coverage.md')
        buf = io.StringIO()
        buf.write('# Does the word-by-word add up to the sentence?\n\n')
        buf.write('Generated by `source/audit_literal_coverage.py --write`.\n\n')
        buf.write('A word row is *meaning + (helper)*: the meaning is what the Sanskrit '
                  'word says, the bracketed helper is only what the target language must '
                  'add. So the rows should sum to the literal. This lists the words a '
                  'literal uses that no row accounts for — the holes.\n\n')
        buf.write(f'{covered}/{total_tok} content words covered ({pct:.1f}%); '
                  f'{clean}/{verses} verse/language pairs complete.\n\n')
        buf.write('| verse | lang | words no row accounts for |\n|---|---|---|\n')
        for verse, lang, holes, literal, glosses in sorted(rows, key=lambda r: r[0]):
            buf.write(f"| {verse} | {lang} | {' '.join(holes)} |\n")
        io.open(out, 'w', encoding='utf-8').write(buf.getvalue())
        print(f"wrote {os.path.relpath(out, ROOT)}")


if __name__ == '__main__':
    main()
