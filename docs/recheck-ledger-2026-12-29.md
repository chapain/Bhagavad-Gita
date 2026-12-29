# Final recheck ledger, 2026-12-29

Whole-book (all 700 verses) recheck of literals, paraphrases, and word
meanings against the Sanskrit verses themselves and against a valid
non-copyright reference (the public-domain Besant 1922 translation and
printed Sanskrit as preserved in the open `anki38/gita-verses-dataset`,
checked against the traditional vulgate reading for every candidate
variant). Method: per-verse dump of `anvaya_iast`, Besant 1922 English,
EN/NE/HI literals, EN/NE/HI paraphrases, and joined NE word glosses,
read verse by verse; plus a machine comparison of our word-token IAST
against the reference dataset (letter-stream normalized for our analytic
word-splitting, sandhi, and speaker-tag handling).

## Word-meaning corrections (this recheck)

- **`uvāca` HI voice (2 cells)**: 18.73, 18.74 HI बोले -> कहा. The chapter
  rollout fixed 18.01/18.02; its scan started at chapter 18's first
  `uvāca` rows only in effect, and these two (Arjuna's and Sañjaya's
  closing `uvāca`s) still carried बोले while both HI literals read
  अर्जुन ने कहा / संजय ने कहा. S4-style scan over ch5-18 (39 `uvāca`
  rows) found exactly these two.
- **Bare `na` negation before finite verbs (4 cells)**: 1.32 `na`x2,
  2.06 `na`x2 NE न -> नहीं (छैन), HI नहीं -> नहीं (है). With a finite
  verb the negation needs the auxiliary in the joined gloss; bare
  न/नहीं read as a clipped adverb. The 2.06 fixture in
  `tests/fixtures/reference_conflicts.json` (whole-block snapshot) was
  synced to the new cells. 3.10 `vaḥ` checked and kept (तिमीहरूका लागि /
  तुम्हारे लिए — dative "for you", matches EN "for you").
- **`ayam` identification (6 cells)**: 2.24 `ayam`x3 NE यो -> यो (आत्मा),
  HI यह -> यह (आत्मा), matching the 2.19/2.20 cells in the same passage
  (this = the Self). Joined gloss now unambiguous.
- **`pitaraḥ` HI artifact (1 cell)**: 1.34 HI पिता (पितर) -> पिता (पिता).
  The bracket carried the Sanskrit stem पितर, not a Hindi gloss; the
  literal's own word is पिता. (NE already पिता (पितृहरू).)

No other corrections. Spot-verifications this pass: 7.01 `uvāca`-class
rows, 2.02 `kutaḥ` कहाँबाट/कहाँ से (ablative "from where" — the S1
कहाँ hit is a false positive, kept), 1.02 cinematic bracket decisions,
2.16 `antaḥ` तत्त्व (निष्कर्ष) documented decision, 5.27 `nāsā` sourced
reading — all kept as previously documented.

## Sanskrit-text corrections (this recheck)

Candidates were adjudicated against the reference dataset; where it
disagreed with our vulgate, the traditional reading was confirmed
(the dataset carries OCR/sandhi noise: `m` for `ṃ`, `dhiṣṭhitam`,
`celājina`, lost visargas).

- **7.11 `balavatām asmi`** (was `balavatāṃ ca aham`): the received
  reading is बलं बलवतामस्मि कामरागविवर्जितम्. Our `d` and `anvaya_iast`
  updated; the word-row `asmi` gloss already matched the standard
  parsing, so no gloss change.
- **12.14 `yo me bhaktaḥ`** (was `yo madbhaktaḥ`): vulgate reads
  मय्यर्पितमनोबुद्धिर्यो मे भक्तः स मे प्रियः. `d`/`anvaya_iast` updated
  (row token `madbhaktaḥ` kept as the compound gloss head... note: the
  compound `mad-bhakta` analysis is unchanged in the rows).
- **18.68 `idaṃ paramaṃ guhyam`** (was `imaṃ`): vulgate reads
  य इदं परमं गुह्यं मद्भक्तेष्वभिधास्यति. `d` already printed इमं in the
  sandhi stream (य इमं...) which is unchanged — `y idaṃ` sandhis to the
  same written form; `anvaya_iast` and the word-row token updated to
  `idaṁ`.
- Kept (our reading standard; dataset variant is an OCR/form artifact):
  2.08 `apanudyāt` (mama + apanudyāt), 2.26 `naivaṃ` (नैवं), 5.08
  `-n` participle family (paśyan/śṛṇvan/... vs dataset -ṁ spellings),
  5.23 `prākchariravimokṣaṇāt` (prāk + śarīra), 6.39 `etan me`,
  8.07 `asaṃśayaḥ` (nominative agreeing with the subject), 9.20
  `pūtapāpāḥ` (pl.), 9.21 `viśālaṃ` (= viśālam + kṣ in sandhi),
  13.17 `viṣṭhitam` (vs dataset `dhiṣṭhitam` OCR), 18.72 `pranaṣṭaḥ`
  (√naś denasalized grade; our earlier dental-ṇ "candidate" was a
  misread of the normalized comparison — the cell stands).

## Scans rerun

- All-chapter cell sanity: 0 empty cells; NE/HI Devanagari-bearing;
  EN free of Devanagari.
- `/tmp/audit_rollout.py` S1-S5 over ch5-18: only the two `uvāca`
  findings above (now fixed); S5 vocative scan shows हे correctly on the
  vocative member throughout (rows are in anvaya order, so हे lands on
  the name wherever the vocative falls in the verse).
- Read-through: all 700 verses (anvaya + Besant + 3 literals + 3
  paraphrases + joined NE glosses). No further corrections identified.

## Verification

- 387 tests OK. Full `python3 build.py` green.
- Census unchanged at 935.

## Addendum (later same day): printed-line alignment + full-book check

A fresh whole-book comparison of our printed transliteration (`t`) against
the reference dataset's IAST (normalized for anusvara/visarga printing and
our speaker-tag lines) categorized every remaining difference: speaker
tags (ours print them, dataset does not), sannyāsa/samnyāsa spelling,
external-sandhi visarga elision, and the variants already adjudicated
above (5.08 paśyañ, 5.23 prākcharira, 6.11 cailājina, 13.17 viṣṭhitam,
2.26 naivaṃ, 6.39 etan me, 8.07 asaṃśayaḥ, 18.72 praṇaṣṭaḥ). Three real
lags found and fixed — at every level (verse line, pāda lines, anvaya,
and word rows), since the first fixes had aligned only some fields:
7.11 cāhaṃ -> asmi stream (balavatāmasmi; ca+aham rows merged to the
asmi row); 12.14 madbhaktaḥ -> me bhaktaḥ (madbhaktaḥ row split to
me + bhaktaḥ); 18.68 imaṃ -> idaṃ. All three confirmed against the
dataset's Sanskrit and the vulgate.
