# Chapter 4 finalization — 4.24–4.42 — 2026-12-27

## Scope and preserved structure

This is the sequential finalization pass over verses 4.24–4.42.  The edits are
limited to the analytical anvaya at 4.24 and occurrence-specific localized word
rows.  The canonical Devanagari and IAST verse strings (`d` and `t`), the
pāda/flow text and boundaries, the Devanagari/IAST word forms, English lexical
glosses, literals, paraphrases, and metadata were not changed.

## 4.24 anvaya reconciliation

The saved editorial reference `docs/reference/anvaya-draft.txt` reads:

> ब्रह्म अर्पणं, ब्रह्म हविः, ब्रह्मणा ब्रह्माग्नौ हुतम्; ब्रह्मकर्मसमाधिना तेन ब्रह्म एव गन्तव्यम्।

The final `anvaya` and `anvaya_iast` follow that analytical reading.  The older
note in `docs/anvaya-review.md` retained `ब्रह्मार्पणम्` as a printed compound;
that retention applies to the canonical verse text and is not a reason to keep
the analytical anvaya inconsistent with the existing padaccheda.  The printed
`d`/`t` remain fused/sandhi forms, while the first flow pāda remains split as
`ब्रह्म / अर्पणम् / ब्रह्म / हविः` (`brahma / arpaṇam / brahma / haviḥ`).

This is not a change to the established meanings: `arpaṇam` remains **the
ladle (instrument of offering)** and `haviḥ` remains **the oblation**.  The
literals and paraphrases continue to keep those two roles distinct.  Secondary
web commentaries were consulted only as fallible interpretive evidence; they
did not replace the canonical text or the saved editorial reference.

## Word-row review

The localized additions are bracketed readability helpers, not new Sanskrit
words.  They make case, copular, or contextual relations visible without
replacing the lexical base.  Occurrence-specific pins are in
`tests/test_ch4_finalization.py`; the existing 4.28 reference snapshot and the
4.33, 4.40, and 4.41 pins were synchronized with the reviewed values.

The provisional pass also exposed rows where a parenthetical would have changed
the grammatical relation rather than merely clarified it.  Those specific rows
were restored rather than blanket-reverting the pass:

- 4.29 `prāṇa`, `apāna`, and `gatī` retain their established breath/course
  readings.
- 4.31 `brahma` and 4.32 `viddhi` retain their established lexical rows.
- 4.35 `drakṣyasi`, 4.36 `santariṣyasi`, and both 4.37 `agniḥ` rows retain
  their established tense/subject readings.
- 4.35 `atho` remains `and also / अनि / और`.

## Regression and build record

- `python3 -m unittest discover -s tests -p 'test_*.py'` — **387 tests, OK**
  (also run as part of `python3 build.py`).
- `python3 build.py` — pāda, translation, SEO, site-health, study-structure,
  Python, and Node checks passed: **1,000 document assertions**, **560
  site-health checks**, and **2,100 paraphrase pairs** below the overlap limit.
  Browser tests were skipped locally because Playwright is unavailable.
- `python3 source/prove_data_only.py` — all eight edit-and-restore proofs passed;
  the restored build hash matched the baseline (`c1ddadf16a06`).
- JSON parsing and `git diff --check` passed.  Generated outputs were rebuilt by
  the build, not hand-edited.

This ledger records the scoped decisions; it is not a claim that every
historical word row in the book has been independently certified.
