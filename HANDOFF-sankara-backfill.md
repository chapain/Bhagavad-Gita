# Handoff — ch2–10 read against Śaṅkara

Paste the fenced block below into the next session.

```
Continue the Śaṅkara backfill in /home/user/Bhagavad-Gita on the current arena branch.

TARGET: for every verse of ch2–ch10, the three literals (lits.en/ne/hi) and the three
paraphrases (paras.en/ne/hi) must be correct against the verse AND against Śaṅkara, then the
rows' word meanings must be loyal to the Sanskrit, with bracketed words added inside a gloss
where needed for readability. Anvaya first, then literals/paras, then glosses. Chapter by
chapter, English→Nepali→Hindi or all three together; each language idiomatic, same meaning.

PROGRESS: ch2 2.01–2.34 done (fixes: 2.14 mātrā=the senses per SK
"मात्राः आभिः मीयन्ते शब्दादय इति श्रोत्रादीनि इन्द्रियाणि"; 2.18 anta not antya;
2.19/2.20/2.22/2.26 Hindi agreed ātman as feminine — it is masculine; 2.33 kariṣyasi finite future).
2.35–2.72 done 2026-12-31 (commits 70f3a3f, 289f7cb, 5e19816): no literal/paraphrase
change in 2.35–2.72; three English gloss fixes, each a word the Dec parity review had
already removed from the literal — 2.62 dhyāyataḥ "of one brooding"→"of one contemplating"
(SK cintayataḥ), 2.63 smṛtibhraṁśāt "from broken memory"→"from loss of memory",
2.66 kutaḥ "where"→"how". Census pin 933→932. verifications.json carries shankara-bhashya for 2.35–2.72 (38 verses). 2.11–2.34 were
rechecked against Śaṅkara on 2026-12-31 (commit ee8b845) and recorded — no change; the
earlier-session fixes (2.14, 2.18, 2.19, 2.20, 2.22, 2.26, 2.33) verified against the bhāṣya,
and 2.29's pinned "someone does not know" left alone (Verse229Reading). Only bare 2.01–2.10
in ch2 lack blocks. _shankara_witness_coverage records ch1 zero blocks.
Ch3 3.01–3.43 done 2026-12-31 (commit e5f3291): no literal/paraphrase change; one
Nepali/Hindi gloss fix — 3.01 kim के/क्या→किन/क्यों (Śaṅkara: tat kiṃ kasmāt; English
gloss/literals already why/किन/क्यों). ROW_LITERAL_CENSUS unchanged (English-only measure).
Witness has blocks for 43/43 ch3 verses; verifications.json now carries shankara-bhashya
for 3.01–3.43. Ch4 4.01–4.42 done 2026-12-31 (commit 65be8a8): no change at all —
every literal/paraphrase/gloss already agrees with Śaṅkara and the pinned Dec-27/Dec-29
decisions; verifications.json now carries shankara-bhashya for 4.01–4.42 (42/42 blocks).
Ch5 5.01–5.29 done 2026-12-31 (commit 1500124): no change; shankara-bhashya recorded for the
27 verses with blocks. Bare 5.08/5.27 carry "no bhāṣya text in this witness" notes and claim
no witness (read against the Sanskrit verse itself; no change found).
Ch6 6.01–6.47 done 2026-12-31 (commit 3b46935): no change at all; shankara-bhashya recorded
for all 47 (BG_C06 has blocks for 47/47). 6.11's pre-existing multi-witness entry
(shankara-bhashya + ramanuja-bhashya + jnaneshwari, the reversed-layering note) was preserved
and extended with that day's re-read, not overwritten.
Ch7 7.01–7.30 done 2026-12-31 (commit dbd15fb): no change; shankara-bhashya recorded for all
30 (BG_C07 30/30 blocks). SK's tanmātra decomposition at 7.04 and its exception at 7.26 are
gloss-level extensions, not the verse wording.
Ch8 8.01–8.28 done 2026-12-31 (commit a34a2d8): no change; shankara-bhashya recorded for the
26 verses with blocks. Bare 8.01/8.02 carry "no bhāṣya text in this witness" notes and claim
no witness (read against the Sanskrit verse itself; no change found).
Ch9 9.01–9.34 done 2026-12-31 (commit 4d28c01): no change; shankara-bhashya recorded for all
34 (BG_C09 34/34 blocks).
Ch10 10.01–10.42 done 2026-12-31 (commit cae63f9): no change; shankara-bhashya recorded for all
42 (BG_C10 42/42 blocks), appended alongside the preserved besant-1922 witnesses (10.31 gains
its first witness). Direct shankara-bhashya attestations then 615 (639 after the 2.11–2.34 reclaim, commit ee8b845; 643 after the final four, see below).
BACKFILL COMPLETE 2026-12-31: every ch2–ch10 verse with a witness block has been read against
Śaṅkara and recorded (ch2 2.11–2.72; the bare verses — ch2's 2.01–2.10, 5.08, 5.27, 8.01, 8.02 —
carry no-witness notes). Direct shankara-bhashya attestations: 639 of 700 (ch1's 47 have no
blocks in this witness at all). PR #289 carries the whole backfill (merged 2026-12-31, merge commit 841f0f2).
Final attestation (commit after 841f0f2): 5.08, 5.27, 8.01, 8.02 attested on transparent
neighbouring-block grounds, taking direct attestations to 643/700. That is the ceiling:
Śaṅkara commented on nothing before 2.11, so ch1 (47) and 2.01–2.10 (10) have no bhāṣya
in existence; they were read against the Sanskrit only. Do NOT chase 700/700 against
Śaṅkara — it would require fabrication.
Outside-witness completion (2026-12-31): those same 57 verses minus already-witnessed 1.11
(56 verses) were then compared with Besant (1922) and recorded besant-1922; the build now
reports read-vs-Sanskrit 700/700 AND outside witness 700/700, while shankara-bhashya stays
643/700. Keep the two metrics distinct in every report: 700/700 = Sanskrit + a public-domain
translation for every verse; 643/700 = Śaṅkara's own bhāṣya (maximum possible).

WITNESS FACTS (do not overstate): .cache/witness/shankara/BG_C0N.json is a LIST of dicts keyed
verse_id (e.g. BG_C02_V01) with bhashya_blocks. ch1 has ZERO blocks — say so, never claim it.
ch2 has 62/72 (2.01–2.05 and five others bare), ch5 bare at 5.08 and 5.27, ch8 bare at 8.01/8.02.
Where no block exists, record "no bhāṣya text in this witness" in source/verifications.json.

TOOLS: /tmp is wiped — recreate helpers first (see below). Bulk-edit only via those helpers,
never by hand-editing generated files (index.html, data/ch*.js, chapter/*/index.html, method/,
chapter.css, sw.js, docs/title-review.md). /tmp/w.py dumps verses; /tmp/fix.py does
load/save/verses/setrow where row index 2=en 3=ne 4=hi, and setrow asserts exactly one match
(18.76 has a pinned duplicate muhuḥ — do not touch it).

GATES after any edit: python3 source/build_gita.py && python3 -m unittest discover -s tests
(387 tests, expect OK) && python3 source/audit_titles.py --markdown > docs/title-review.md &&
python3 build.py. Pinned reviewed verses (2.19, 2.20, 9.24, 16.10, 16.22, 17.14, 17.18, 18.30,
18.55, 18.66, 18.76) carry duplicate strings in tests/ — patch the same string in tests/ when a
pin legitimately changes. Commit each batch with the verse range and the reason.

HONESTY RULES: never claim coverage before the check is done; a clean chapter is a real result,
do not manufacture changes; pinned decisions outrank local grammar reasoning. Push/merge only on
the user's command.
```

Recreate the helpers (two corrections found 2026-12-31: v2.py must format the
chapter as %02d — 'BG_C%s' yields BG_C2_V35 and silently prints SK:(none); and
fix.py's save() indent=1 reformats source/ch2.json wholesale — the canonical
chapters are indent=2, so dump with indent=2 or the diff becomes the whole file):

```python
# /tmp/fix.py
import json
def load(p): return json.load(open(p))
def save(p,d): json.dump(d,open(p,'w'),ensure_ascii=False,indent=2)
def verses(d):
    out={}
    for t in d['themes']:
        for pt in t['parts']:
            for v in pt['sutras']: out[v['n']]=v
    return out
def setrow(v,iast,i,val):
    hits=[w for f in v['flow'] for w in f['words'] if isinstance(w,list) and len(w)>4 and w[1]==iast]
    assert len(hits)==1,(v['n'],iast,len(hits))
    hits[0][i]=val
```

```python
# /tmp/v2.py  usage: v2.py <ch> <lo> <hi> [sk_chars]
import json,sys
def walk(o,vid):
    if isinstance(o,list):
        for x in o: yield from walk(x,vid)
    elif isinstance(o,dict):
        if o.get('verse_id')==vid: yield o
        for x in o.values(): yield from walk(x,vid)
def blocks(o,vid):
    for b in walk(o,vid):
        for blk in b.get('bhashya_blocks',[]) or []:
            yield blk if isinstance(blk,str) else blk.get('text','')
ch=str(int(sys.argv[1])); lo,hi=int(sys.argv[2]),int(sys.argv[3]); W=int(sys.argv[4]) if len(sys.argv)>4 else 200
d=json.load(open(f'source/ch{ch}.json')); W_=json.load(open(f'.cache/witness/shankara/BG_C{int(ch):02d}.json'))
for t in d['themes']:
  for pt in t['parts']:
    for v in pt['sutras']:
      n=int(v['n'].split('.')[1])
      if not lo<=n<=hi: continue
      print(f"\n== {v['n']}  {v['d']}")
      print('   '+' | '.join(f"{w[1]}: {w[2]} / {w[3]} / {w[4]}" for f in v['flow'] for w in f['words'] if isinstance(w,list) and len(w)>4))
      for k in ('en','ne','hi'): print(f"   {k}:{v['lits'][k]}")
      print(f"   SK:{' '.join(blocks(W_,'BG_C%02d_V%02d'%(int(ch),n)))[:W] or '(none)'}")
```
