#!/usr/bin/env python3
"""Does every bracketed case marker in the word rows match the sentence?

Owner's rule (2026-12-30): a gloss must read natural in its own language, so
the marker in the bracket follows the *literal the app prints* for that verse,
not the Sanskrit vibhakti on its own. Before this there were two competing
rules in the tree — 4.12 had been pinned to the accusative लाई on the argument
that भीष्मम्/देवताः are accusatives — and rows drifted whichever way the last
editor felt.

The check is deliberately mechanical: for a row whose Nepali looks like
"भीष्म (को)", find भीष्म in the Nepali literal and see what actually follows
it. Five verdicts:

  exact     the literal puts that same marker on that stem            ok
  shared    the stem is in the literal and one marker governs the
            coordination it sits in ("भीष्म र द्रोणलाई", "भीष्मकै रक्षा")  ok
  changed   the literal puts a DIFFERENT marker on the stem      ← review
  absent    the stem is not word-for-word in the literal        ← review
  bare      the literal has the stem with no marker at all      ← review

Every non-ok verdict is a screening lead, not automatic rewrite
authorization. `changed` and `bare` are mechanically visible; `absent` may
also be a compound (प्रेतान् भूतगणान् → "प्रेतों और भूतों के समूहों") or the
literal may have paraphrased the word away. Each candidate needs review.

Usage:
    python3 source/audit_case_markers.py            # summary
    python3 source/audit_case_markers.py --list     # every non-ok row
    python3 source/audit_case_markers.py --write    # + audit/case-markers.md
"""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Postpositions that appear in these brackets, longest first so "कै" is not
# read as "के" and "बाट" is not read as "बा".
MARKERS = ['लाई', 'बाट', 'सँग', 'द्वारा', 'सम्म', 'कै', 'को', 'का', 'की',
           'के', 'ले', 'मा', 'से', 'में', 'ने', 'पर', 'ओर', 'तक']
MARKERS.sort(key=len, reverse=True)
_ALT = '|'.join(re.escape(m) for m in MARKERS)
_AFTER = re.compile(r'\s*(' + _ALT + r')')
_ANY_MARK = re.compile(_ALT)
_BRACKET = re.compile(r'^(.*?)\s*\(([^)]+)\)\s*$')

# NOT every bracket is a postposition: "(इच्छा गर्दै)", "(स्थित)", "(की)" is
# a marker but "(भए) पनि" is not. Anything outside the marker list is prose and
# is not this check's business.
TAIL_SPLIT = re.compile(r'[,\u060c]|\s+र\s+|\s+और\s+|\s+एवं\s+')


def last_word(stem):
    """The marker attaches to the last member of a list gloss."""
    return TAIL_SPLIT.split(stem)[-1].strip()


def occurrences(word, literal):
    """Every place the stem appears, with the marker attached to it (or None)."""
    out = []
    for m in re.finditer(re.escape(word), literal):
        after = literal[m.end():]
        hit = re.match(r'\s*(' + _ALT + r')', after)
        out.append(hit.group(1) if hit else None)
    return out


def verdict(stem, tag, literal):
    """exact | shared | changed | bare | absent (see the module docstring)."""
    if not literal:
        return 'absent', None
    word = last_word(stem) or stem
    marks = occurrences(word, literal)
    if not marks:
        return 'absent', None
    # One word can appear twice with two different postpositions — आत्माद्वारा
    # आत्मालाई — so any occurrence that wears the row's marker proves the row.
    for m in marks:
        if m == tag or (tag == 'को' and m == 'कै'):
            return 'exact', tag
    if marks[0] is None:
        # No marker of its own: either one marker governs a coordination
        # ("भीष्म र द्रोणलाई", "प्रेतों और भूतों के समूहों की") or the word is
        # simply not case-marked in this sentence.
        at = literal.find(word)
        rest = literal[at + len(word):]
        nxt = _ANY_MARK.search(rest)
        span = rest[:nxt.start()] if nxt else rest
        # The glue that lets one marker serve several words: a conjunction, a
        # comma, or an inclusive word — "प्रकृति र पुरुष दुवैलाई", "द्रोण,
        # भीष्म, जयद्रथ ... वीर-योद्धाहरूलाई". A verb between the word and the
        # next marker means the marker belongs to a different clause.
        glue = re.search(r'\s(र|और|एवं|व|दुवै|दोनों|सबै)\s|,', span)
        verb = re.search(r'\s(गर्छ|गर्छन्|गर्नु|गरें|हुन्छ|हुन्|छ|छन्|छैन|है|हैं|नहीं|'
                         r'हो|था|थे|थी|भयो|हुन्छन्|करता|करते)\b', span)
        if nxt and len(span) <= 80 and glue and not verb and not re.search(r'[।;]', span):
            return 'shared', nxt.group(0)
        return 'bare', None
    return 'changed', marks[0]


def rows():
    for path in sorted(glob.glob(os.path.join(HERE, 'ch*.json'))):
        d = json.load(io.open(path, encoding='utf-8'))
        for t in d.get('themes', []):
            for p in t.get('parts', []):
                for s in p.get('sutras', []):
                    lits = s.get('lits', {})
                    for flow in s.get('flow', []):
                        for w in flow.get('words', []):
                            if not (isinstance(w, list) and len(w) == 5):
                                continue
                            for idx, lang in ((3, 'ne'), (4, 'hi')):
                                m = _BRACKET.match(w[idx])
                                if not m:
                                    continue
                                stem, tag = m.group(1).strip(), m.group(2).strip()
                                if tag not in MARKERS:
                                    continue
                                v, found = verdict(stem, tag, lits.get(lang, ''))
                                para = (s.get('paras') or {}).get(lang, '')
                                pv, pfound = verdict(stem, tag, para) if para else ('absent', None)
                                yield dict(verse=s.get('n'), lang=lang, deva=w[0],
                                           iast=w[1], gloss=w[idx], stem=stem,
                                           tag=tag, found=found, verdict=v,
                                           literal=lits.get(lang, ''),
                                           para=para, para_found=pfound,
                                           para_verdict=pv,
                                           file=os.path.basename(path))


# Rows where the stem+marker reading is an artefact of Devanagari word
# formation rather than a real postposition: "सब" in "सबसे" is the superlative,
# not सब + से. Judged by hand, so the fixer leaves them alone.
SKIP = {('4.36', 'hi', 'सब')}


def apply_fixes(bad, dry):
    """Set each bracket to the marker its own sentence uses; drop it when the
    sentence has none. Writes only the chapters it changes, in the file's own
    json.dumps(indent=2) form so the diff stays one line per row."""
    touched = {}
    for r in bad:
        if r['verdict'] != 'changed':
            continue
        if (r['verse'], r['lang'], r['stem']) in SKIP:
            print(f"  skip  {r['verse']} {r['lang']} {r['gloss']} (judged by hand)")
            continue
        stem, want = r['stem'], r['found']
        new = f"{stem} ({want})"
        print(f"  {'would ' if dry else ''}set  {r['verse']:<6}{r['lang']} "
              f"{r['gloss']:<28} -> {new}")
        touched.setdefault(r['file'], {})[(r['verse'], r['lang'], r['deva'])] = new
    for name, edits in touched.items():
        path = os.path.join(HERE, name)
        d = json.load(io.open(path, encoding='utf-8'))
        applied = 0
        for t in d.get('themes', []):
            for p in t.get('parts', []):
                for s in p.get('sutras', []):
                    for flow in s.get('flow', []):
                        for w in flow.get('words', []):
                            if not (isinstance(w, list) and len(w) == 5):
                                continue
                            for idx, lang in ((3, 'ne'), (4, 'hi')):
                                key = (s.get('n'), lang, w[0])
                                if key in edits:
                                    w[idx] = edits[key]
                                    applied += 1
        print(f"{name}: {applied} rows {'(dry run)' if dry else 'rewritten'}")
        if not dry:
            io.open(path, 'w', encoding='utf-8').write(
                json.dumps(d, ensure_ascii=False, indent=2) + '\n')


def main():
    argv = sys.argv[1:]
    counts = {}
    bad = []
    total = 0
    for r in rows():
        total += 1
        counts[r['verdict']] = counts.get(r['verdict'], 0) + 1
        if r['verdict'] not in ('exact', 'shared'):
            bad.append(r)
    para_bad = [r for r in rows()
                if r.get('para_verdict') == 'changed' and r['verdict'] == 'exact']
    ok = counts.get('exact', 0) + counts.get('shared', 0)
    print(f"{total} word rows carry a bracketed postposition")
    print(f"  {counts.get('exact', 0):>4}  exact   the literal puts that marker on that stem")
    print(f"  {counts.get('shared', 0):>4}  shared  marker governs a list or compound")
    print(f"  {counts.get('changed', 0):>4}  changed the literal uses a different marker  <- review")
    print(f"  {counts.get('bare', 0):>4}  bare    literal has the stem, no marker        <- review")
    print(f"  {counts.get('absent', 0):>4}  absent  stem not word-for-word in the literal <- review")
    print(f"{ok}/{total} provable from the sentence")
    if para_bad:
        print(f"  {len(para_bad)} of them disagree with the PARAPHRASE of the same verse "
              f"— the row follows the literal, the paraphrase drifted:")
        for r in para_bad[:8]:
            print(f"    {r['verse']:<6}{r['lang']} {r['gloss']:<22} paraphrase has "
                  f"({r['para_found']}): {r['para'][:52]}")
    if '--list' in argv or '--write' in argv:
        bad.sort(key=lambda r: (r['verse'], r['lang']))
        for r in bad:
            print(f"  {r['verdict']:<7} {r['verse']:<6} {r['lang']}  {r['deva']:<16} "
                  f"{r['gloss']:<26} literal: {r['literal'][:60]}")
    if '--fix' in argv or '--dry-fix' in argv:
        apply_fixes(bad, dry='--dry-fix' in argv)
    if '--write' in argv:
        out = os.path.join(ROOT, 'audit', 'case-markers.md')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        buf = io.StringIO()
        buf.write('# Case markers that do not match the sentence\n\n')
        buf.write('Generated by `source/audit_case_markers.py --write`.\n\n')
        buf.write('The rule: the marker in the bracket follows the literal the app prints '
                  'for that verse, because a gloss has to read natural in its own language. '
                  'Every non-ok verdict is a screening lead, not automatic rewrite '
                  'authorization: compounds, paraphrase, and shared case relations require '
                  'full-verse review.\n\n')
        buf.write(f'{ok} of {total} rows are provable from their sentence; '
                  f'{len(bad)} need attention.\n\n')
        buf.write('| verdict | verse | lang | word | bracket | literal |\n')
        buf.write('|---|---|---|---|---|---|\n')
        for r in bad:
            lit = r['literal'].replace('|', '\\|')
            buf.write(f"| {r['verdict']} | {r['verse']} | {r['lang']} | {r['deva']} | "
                      f"{r['gloss']} | {lit} |\n")
        io.open(out, 'w', encoding='utf-8').write(buf.getvalue())
        print(f"wrote {os.path.relpath(out, ROOT)}")


if __name__ == '__main__':
    main()
