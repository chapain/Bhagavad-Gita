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
- **Translation witnesses:** 146/700 entries have a recorded translation
  witness. Besant accounts for 145 entries, Telang for one, and Ramanuja and
  Jnaneshwari for one each; there are overlaps, so the unique total is 146.
  **554 entries have no recorded translation witness.**
- `shankara-bhashya` is Sanskrit commentary, not an outside translation. It
  must not be used to inflate the translation-witness count.

The health report now prints the any-public-domain-source count and the
actual translation-witness count separately. This is a reporting correction;
no canonical chapter JSON or verse entry was changed.

## Remaining editorial work

1. **Recorded translation comparison:** 554 verses still lack a recorded
   outside-translation witness. They must be read and recorded individually;
   their Sanskrit-read entries do not fill that gap.

   | Chapter | Verses without a recorded translation witness |
   |---|---:|
   | 1 | 0 |
   | 2 | 61 |
   | 3 | 42 |
   | 4 | 41 |
   | 5 | 29 |
   | 6 | 43 |
   | 7 | 30 |
   | 8 | 25 |
   | 9 | 34 |
   | 10 | 1 (10.31) |
   | 11 | 22 |
   | 12 | 20 |
   | 13 | 32 |
   | 14 | 27 |
   | 15 | 20 |
   | 16 | 24 |
   | 17 | 26 |
   | 18 | 77 |
   | **Total** | **554** |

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
