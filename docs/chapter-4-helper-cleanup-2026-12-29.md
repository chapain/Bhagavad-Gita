# Chapter 4 readability-helper cleanup — pilot, 2026-12-29

## Idea and rule

The word-meaning pairs should, **with their bracketed readability helpers,
sum up to the literal translation**: every content word of the literal is
sourced by exactly one row (base gloss or bracketed helper), and no helper
duplicates another row's word.

- **Base gloss** (outside brackets) = the pada's lexical meaning, in the
  literal's own word where that word is a faithful rendering of the pada.
- **Bracketed helper** = only what the literal needs but the Sanskrit word
  does not carry by itself: case/postposition, copula, supplied pronoun or
  object, correlative form (e.g. 4.16 `yat` → जुन (जसलाई)).
- A **second lexical sense** sits outside the brackets, comma-separated
  (e.g. 4.17 `gahanā` → गहिरो, रहस्यमय), never inside them.
- Helpers are kept minimal (one to three words); full literal clauses are
  not copied into a row when the needed tokens already belong to
  neighbouring rows (e.g. 4.35 `yāsyasi`: मोह is sourced by `moham`).

Joining is by coverage, not by string equality: the literal follows anvaya
order while the rows follow pāda order, and citation forms may differ from
the literal's inflected forms.

## Scope

Glosses only, in `source/ch4.json` (165 cells). No `d`/`t`, flow structure,
literals, or paraphrases were changed. The app now renders bracketed
helpers muted/italic (`.whelp`, `51-reading-blocks.css`) with a one-line
legend (`word_helper_note`, all three languages) under the pāda hint.
Regenerated output (`index.html`, `data/ch4.js`, …) is produced by the
build, never hand-edited.

## Deliberate exceptions (settled decisions kept)

- 4.03 `iti` keeps यसरी / इस प्रकार and 4.25 `daivam` keeps दैव / दैव:
  both rows are documented retentions (see the regressions named
  `test_4_03_anvaya_based_literals_and_retained_iti_row` and
  `test_4_25_daivam_has_no_speculative_case_substitution`). The literals'
  क्योंकि / देवताहरूको पूजा remain interpretive renderings of those rows.
- 4.02's "but / तर / किन्तु" has no Sanskrit particle behind it (the verse
  reads `sa kāleneha mahatā yogo naṣṭaḥ`); it stays a literal-level
  supplied connective.
- Fused finite-verb glosses (e.g. NE जानेछौ, EN "you will see") are direct
  meanings — the Sanskrit verb carries person and tense — so they take no
  bracket. Brackets mark only material with no word behind it.

## Verification

Python regressions were synchronized with the reviewed values
(`test_ch4_finalization.py`, `test_ch2_5_research_regressions.py`,
`test_literal_review_boundaries.py`, `test_title_audit_regressions.py`,
`test_padachheda_ch1_6.py`, `tests/fixtures/reference_conflicts.json`);
`ROW_LITERAL_CENSUS` moved 951 → 944 for the seven English glosses that
now carry the literal's word. One script defect was repaired along the
way: 4.24 `gantavyam` Hindi held an Urdu-script करता inside the bracket.

Status: **preview only** — built and served locally for review; not
pushed. Rollout to the other seventeen chapters only on approval.
