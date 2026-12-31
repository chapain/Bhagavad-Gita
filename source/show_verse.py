#!/usr/bin/env python3
"""Print one verse in full, laid out for a check against outside witnesses.

The standard (owner 2026-12-30): a literal must be checked in all three
languages, against the Sanskrit verse itself, and against a public-domain
translation; and the paraphrase that explains the verse must not drift from
either. This prints everything a checker needs on one screen so the comparison
is reading, not hunting:

    python3 source/show_verse.py 1.11
    python3 source/show_verse.py 1.11 --rows     # + the word rows, 3 languages

Nothing is compared automatically: an outside translation is prose and this is
prose, and only a reader can say whether "भीष्मकै रक्षा" carries the same sense
as "protect Bhīṣma alone". What the tool guarantees is that no witness is out
of sight when the judgement is made.
"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find(ref):
    for path in sorted(glob.glob(os.path.join(HERE, 'ch*.json'))):
        d = json.load(io.open(path, encoding='utf-8'))
        for t in d.get('themes', []):
            for p in t.get('parts', []):
                for s in p.get('sutras', []):
                    if str(s.get('n')) == ref:
                        return s
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip().splitlines()[0])
        sys.exit(2)
    ref = sys.argv[1]
    show_rows = '--rows' in sys.argv
    s = find(ref)
    if not s:
        sys.exit(f"no verse {ref} in source/ch*.json")
    print(f"=== {ref}")
    print(f"  deva  {s.get('d','')}")
    print(f"  iast  {s.get('t','')}")
    if s.get('anvaya'):
        print(f"  anvaya {s['anvaya']}")
    lits = s.get('lits', {})
    for lang, label in (('en', 'literal en'), ('ne', 'literal ne'), ('hi', 'literal hi')):
        print(f"  {label:<10} {lits.get(lang,'')}")
    paras = s.get('paras') or {}
    if paras:
        for lang in ('en', 'ne', 'hi'):
            if paras.get(lang):
                print(f"  paraphrase {lang}: {paras[lang]}")
    if show_rows:
        print("  --- word rows (deva | iast | en | ne | hi)")
        for f in s.get('flow', []):
            print(f"      pada {f.get('d','')}")
            for w in f.get('words', []):
                if isinstance(w, list) and len(w) == 5:
                    print(f"      {w[0]:<18} {w[1]:<16} | {w[2]:<20} | {w[3]:<22} | {w[4]}")


if __name__ == '__main__':
    main()
