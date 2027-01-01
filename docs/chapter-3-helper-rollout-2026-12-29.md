# Chapter 3 helper rollout, 2026-12-29

Chapter 3 (43 verses, 615 word rows) brought under the four laws, continuing
the Chapters 1/2/4 pattern (ledgers: `docs/chapter-1-helper-rollout-2026-12-29.md`
Addenda 1–6, `docs/chapter-2-helper-rollout-2026-12-29.md`,
`docs/chapter-4-helper-cleanup-2026-12-29.md`):

1. Meaning true/loyal to the Sanskrit word.
2. Words sharing a form in Sanskrit may curtail in NE/HI/EN — one member of
   a pair/compound may carry the shared ending once, as the literal does.
3. Anything added that the Sanskrit word does not carry goes in brackets.
4. The purpose itself: word meanings joined together must form legible,
   natural EN/NE/HI sentences.

Chapter 3 was already bracket-light (NE 5, HI 6, EN 12 bracketed cells), so
the pass is an audit, not a density cleanup. 41 cells changed
(`/tmp/fix_ch3.py` plus the 3.41 HI vocative stem):

- **`uvāca` voice aligned to the literal** (HI बोले → कहा): 3.01, 3.03,
  3.10, 3.36, 3.37 — every Hindi literal reads कहा; NE भने/भन्नुभयो already
  match their literals.
- **Added genitive linkers bracketed** where the literal reads analytically:
  3.01 `te` तपाईंको (दृष्टिमा) / आपकी (दृष्टि में) — दृष्टि is a supplied
  noun; 3.10 `prajā` प्राणीहरू (का); 3.14 `anna` अन्न (को); 3.18 `artha`
  प्रयोजन (को); 3.35 `para` ×2 अर्का (को) / दूसरे (का).
- **Genitive dropped** where the literal compounds: 3.09 `karmaṇaḥ` → कर्म
  (HI joined "कर्म का के अतिरिक्त" was illegible; कर्म के अतिरिक्त sums);
  3.16 `agha` → पाप (literal पापमय जीवन).
- **Vocative हे fronted in split compounds**: 3.28 and 3.43 `mahābāho`
  (हे महान् + बाहु), 3.41 `bharatarṣabha` (हे भरत + श्रेष्ठ; HI stem भरत
  mirrors the literal's भरतश्रेष्ठ). EN rows unchanged.
- **Literal-word bases**: 3.02/3.11 `śreyaḥ` NE कल्याण → हित (both literals
  read हित); 3.05 `akarmakṛt` NE अकर्मा → अकर्मी; 3.42 `parā` NE/HI परा →
  श्रेष्ठ (loanword stem → the literal's word).
- **Alternate sense out of brackets**: 3.02 `vada` HI कहिए (बताइए) →
  कहिए, बताइए.
- **EN redundancy removed**: 3.13 `ātma` "for themselves" → "own" (the
  purpose sense belongs to kāraṇāt's row; joined EN no longer doubles).

Kept, by the same classification as Chapters 1/2/4: case endings matching
the token's own Sanskrit case/function on compound members (3.05 प्रकृतिबाट,
3.14 कर्मबाट, 3.16 इन्द्रियमा), whole-compound glosses, attributive agreement,
and contextual duplicate-token forms (3.08 `akarmaṇaḥ` ablative/instrumental
senses, 3.31–3.32 finite-verb relatives with bare जो).

Pin syncs: `test_title_audit_regressions` (3.01 te bracketed form),
`ROW_LITERAL_CENSUS` 936 → 935 (3.13 EN "own" now carried by its literal).
387 tests OK; full `python3 build.py` green. Committed onto the open
multi-chapter PR branch; **not merged** — merges happen at once, after the
remaining chapters, per the reader's instruction.

## Addendum, 2026-12-31

Reader review of the 3.01 word-meanings sheet reversed the `te` bracket:
तपाईंको (दृष्टिमा) / आपकी (दृष्टि में) → **तपाईंको / आपकी**. The supplied
दृष्टि duplicated the next row's gloss (`matā` → दृष्टिमा / मानते हैं), so
the joined rows repeated "in your view" twice. Literals unchanged.
Pin in `test_title_audit_regressions` updated to match.
