# Verification and review status — 2027-01-02

## What the ledger actually records

`source/verifications.json` contains **700 checked entries**. All 700 have a
`date` and a `sanskrit_read` value. These are records of the readings, not a
certification that every word row or interpretive gloss is correct.

The evidence classes are separate:

- **Śaṅkara bhāṣya attestations:** 643/700 entries. There are 639 verse records
  with their own `bhashya_blocks`, plus the four explicitly documented
  adjacent-block attestations at 5.08, 5.27, 8.01 and 8.02. The other 57
  verses are Chapter 1 and 2.01–2.10; Śaṅkara's bhāṣya begins at 2.11.
- **Translation witnesses:** 700/700 entries now have a recorded translation
  witness. The 554 previously unrecorded comparisons were individually recorded
  on 2027-01-02 with raw Besant file, printed-verse and date metadata. Besant
  covers 699/700 entries; **6.11** retains its existing Ramanuja and Jnaneshwari
  attestations instead. The unique total and translation-witness gap are **700
  and 0**, respectively.
- `shankara-bhashya` is Sanskrit commentary, not an outside translation. It
  must not be used to inflate the translation-witness count.

The complete per-verse report is
[`docs/besant-1922-comparison-2027-01-02.md`](besant-1922-comparison-2027-01-02.md).
It records the app and Besant English literals, canonical IAST, raw witness,
printed reference, and ledger assessment for each comparison. The assessments
are review records, not 554 certified semantic verdicts; some remain generic
or provisional. No canonical Sanskrit, literal, paraphrase or word row was
changed by this comparison increment.

The health report now prints the any-public-domain-source count and the
actual translation-witness count separately. This reporting correction does
not change canonical chapter JSON; the comparison pass separately updated the
ledger's evidence metadata and notes.

## Remaining editorial work

1. **Comparison review:** the new translation-witness coverage is complete, but
   individual review remains open for the **15 explicitly flagged** records and
   the other generic or provisional assessments in the full report. Existing
   holds and advisories also stay preserved. Do not reinterpret the witness
   total as certification of each comparison.

2. **Broader lexical audit:** `docs/word-meaning-audit.md` explicitly leaves
   the Chapters 2–5 audit open: **186 verses / 2,591 word rows**. The dated
   literal-verification entries do not complete that separate connectivity
   review.
3. **Deeper Śaṅkara prose comparison:** the final audit ledger says that
   checking interpretive glosses against Śaṅkara's commentary prose is a
   separate check and has **not yet been run**. A bhāṣya attestation is not
   that deeper comparison.

These are open editorial tasks, not instructions for a bulk rewrite. Existing
holds and advisories remain preserved, including the 16.20 `gati` pin, 13.31
sealed negation context, 7.05 `parām` flag, 17.12 retention, 18.66 owner hold,
and flagged 16.12 advisory.
