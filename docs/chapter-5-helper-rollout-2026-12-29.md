# Chapter 5 helper rollout, 2026-12-29

Chapter 5 (29 verses, 386 word rows) under the four laws (see
`docs/chapter-1-helper-rollout-2026-12-29.md` Addenda 1–6 and
`docs/chapter-3-helper-rollout-2026-12-29.md`). Already bracket-light
(NE 5, HI 6, EN 1); 13 cells changed:

- **`uvāca` voice**: HI बोले → कहा at 5.01, 5.02 (both literals read कहा).
- **Alternate out of brackets**: 5.01 `brūhi` HI कहिए (बताइए) → कहिए, बताइए.
- **Vocative stem matching the literal**: 5.03/5.06 `mahābāho` HI
  हे महाबाहु → हे महाबाहो (both Hindi literals read महाबाहो).
- **Genitive dropped where the literal compounds/restructures**: 5.23
  `śarīra` → शरीर (literal शरीर छोड्नुअघि / शरीर त्यागने), 5.28 `mokṣa`
  NE → मुक्ति (literal मुक्तिमा fused).
- **Linker bracketed where the literal is analytic**: 5.28 `mokṣa` HI
  मुक्ति का → मुक्ति (में) (literal मुक्ति में तत्पर).
- **Copula for nominal relative clauses**: 5.24 `yaḥ` ×2 → जो (छ) / जो (है)
  — both yaḥ clauses have bare-adjective predicates (सुखी, प्रकाशित) whose
  copulas the literal supplies (छ…छ / है…है). Checked and kept bare where
  the predicate is finite (5.03, 5.05, 5.10, 5.23), a participle (1.23
  pattern), or belongs to the main clause (5.22 `ye`, 5.28 `yaḥ`).

Reverted after test review (documented decision kept): 5.27 `nāsā` stays
नासिकाका / नासिका के — `test_5_27_nasa_abhyantara_keeps_the_traditional_compound_reading`
pins the sourced vigraha (nāsāyāḥ abhyantare) over a bare-stem gloss.

387 tests OK; full `python3 build.py` green. Onto the open PR branch;
not merged (batch merge at the end, per the reader's instruction).
