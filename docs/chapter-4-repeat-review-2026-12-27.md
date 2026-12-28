# Chapter 4 sequential repeat review — 2026-12-27

## Scope and method

The 42 records `4.01`–`4.42` were read sequentially against the canonical
`source/ch4.json` records: printed Sanskrit and IAST, the chapter anvaya, the
flow/padaccheda rows, all EN/NE/HI word-meaning lanes, all three literals, and
all three paraphrases. A final repeat pass checked the same fields again,
including grammar, case/tense/agreement, readability, bracketed supplied
relations, and literal/paraphrase fidelity.

Each verdict below covers all three language lanes, not just the English row.
“Retained” means that the existing reading was adjudicated and left unchanged;
it does not mean that a mechanical string comparison was treated as proof of
correctness. Existing accepted contextual pins were preserved unless the
verse itself supplied evidence for a scoped correction.

This repeat made **five scoped verse-group corrections (eight exact source
replacements)**. It did not change Sanskrit, IAST, anvaya, flow structure, or
metadata. It did not run a build, regenerate artifacts, push, or merge.

## Applied corrections

| Verse | Applied change | Evidence and dependent records |
|---|---|---|
| 4.14 | English paraphrase: `I crave no results, so actions do not stain me` → `I crave no results; actions do not stain me`. | The literal has two coordinate negative clauses and no causal connector. Nepali and Hindi already used a semicolon rather than an inferential connector. The exact paraphrase regression was updated; `spṛhā` and `limpanti` pins remain. |
| 4.30 | Nepali paraphrase: `पाप … त्यसैले भस्म हुन्छन्` → `पाप … यज्ञले भस्म हुन्छन्`. | The literal says `जसका पाप यज्ञले भस्म हुन्छन्`, and `yajña-kṣapita-kalmaṣāḥ` expressly makes sacrifice the instrument of consumption. The existing `api = indeed / पनि / भी` emphasis was retained; it was not forced into a new particle-count rule. |
| 4.35 | `yāsyasi`: `you will go, fall / जानेछौ / जाओगे` → `you will go, fall (into delusion) / जानेछौ (मोहमा पर्नेछौ) / जाओगे (मोह में पड़ोगे)`. | `na punar moham` with `yāsyasi` is “you will not fall into delusion again.” The parenthesized localized phrases expose that contextual relation without changing the separate `na` and `moham` rows. The negative literals and paraphrases were not changed. |
| 4.36 | English paraphrase: `Even if you were … would carry … all your sins` → `Even if you are … will carry … all evil`. | `asi` is present and `santariṣyasi` is future; the old past/conditional wording changed both. The revised paraphrase also keeps `sarvaṃ vṛjinam` as all evil rather than adding a possessive. |
| 4.40 | `saṁśayātmā`: English `of doubting mind` → `doubting soul`; remove `But` / `तर` / `किन्तु` from the three literals. | `saṁśayātmā` is the nominative subject of `vinaśyati`; the following `saṁśayātmanaḥ` remains genitive. Both `ca` rows mean “and,” and the paraphrases already omitted the unsupported contrast connectors. |

Focused regressions in `tests/test_ch2_5_research_regressions.py` pin these
values and the retained `api` reading. No generated title/description snapshot
was hand-edited.

## Per-verse verdict ledger

| Verse | Final verdict after the repeat pass |
|---|---|
| 4.01 | **Retained.** Vivasvān → Manu → Ikṣvāku is preserved in the anvaya, rows, literals, and paraphrases; the finite localized verbs and declarative chain are readable and consistent. |
| 4.02 | **Retained.** Succession through tradition, the royal sages as knowers, and the yoga’s loss in a long time agree across the lanes; the accepted natural localized forms remain. |
| 4.03 | **Retained.** The established `iti = because, thus` / `यसरी / इस प्रकार` reading and the causal complete-text relation are preserved; `eva` and `hi` remain consistent with the literals and paraphrases. |
| 4.04 | **Retained.** The later/earlier birth contrast and Arjuna’s quotative question agree in all three lanes; no new connector or case rewrite is needed. |
| 4.05 | **Retained.** Many past births, knowledge of them, and the separate `na` negation agree; `vettha` remains affirmative under negation, and the corrected Nepali `जान्दैनौ` and bracketed perfect auxiliaries remain. |
| 4.06 | **Retained.** The two concessive `api` rows, `san`, imperishable Self, Lord of beings, prakṛti, and māyā agree with the literals and paraphrases. |
| 4.07 | **Retained.** `yadā yadā`, decline/rise of dharma/adharma, and `ātmānam = myself` agree; the accepted localized reflexive forms and paraphrases remain. |
| 4.08 | **Retained.** The owner-directed manifestation reading and the occurrence-specific `yuge` pins (`in age` / `after age`) remain; no physical-birth wording was reintroduced. |
| 4.09 | **Retained.** `na eti` and affirmative `mām eti` remain distinct, and the established recipient gloss `mām = to me` remains; vocative placement and both clauses agree with the literals/paraphrases. |
| 4.10 | **Retained.** The compound’s free-from relation, refuge in me, knowledge-austerity, purification, and attainment agree; bracketed readability helpers and the accepted English literal/paraphrase pair remain. |
| 4.11 | **Retained.** Refuge in me and reciprocal favour, rather than welcome/acceptance, agree in all lanes; the bracketed `mām`, `tān`, and `vartma` helpers remain. |
| 4.12 | **Retained.** Success rather than fruit of action, the causal `hi`, and the bracketed Hindi alternatives remain; the earlier Hindi paraphrase correction is intact. |
| 4.13 | **Retained.** The fourfold order created by the Lord and the doer/non-doer instruction agree; the established bracketed `karma`, `api`, and `akartāram` helpers remain. |
| 4.14 | **Corrected only in the English paraphrase.** The unsupported causal `so` is gone; the rows, literals, and Nepali/Hindi paraphrases otherwise agree, with the established `spṛhā` and `limpanti` pins intact. |
| 4.15 | **Retained.** Both ancient agents, `pūrvataram`, `tasmāt`, and the performed-action clauses agree; the approved Nepali literal alignment and all paraphrases remain. |
| 4.16 | **Retained.** The established `iti`/`atra` decision and bracketed `yat` helper remain; the action/inaction question, declaration, and release from evil agree. |
| 4.17 | **Retained.** `gahanā = mysterious, deep` and its bracketed localized alternatives agree with the literals and paraphrases; no further row change is evidence-backed. |
| 4.18 | **Retained.** Seeing inaction in action and action in inaction, wisdom among men, and performing all actions agree; the paraphrases do not claim completion/success. |
| 4.19 | **Retained.** Undertakings free from desire/resolve and actions burned by the fire of knowledge agree in the rows, literals, and paraphrases. |
| 4.20 | **Retained.** Abandoning attachment to the fruit, contentment, lack of support, engagement in action, and doing nothing agree across the lanes. |
| 4.21 | **Retained.** Desirelessness, controlled mind/self, renounced possessions, only bodily action, and absence of sin agree; the approved localized literal and paraphrases remain. |
| 4.22 | **Retained.** `dvandva/atītaḥ`, `kṛtvā/api`, and nonbinding action agree. Published readings give `atītaḥ` as “beyond,” “gone beyond,” or “surpassed”; the existing loose localized crossed-form glosses were not replaced by a speculative single trilingual rewrite. |
| 4.23 | **Retained.** The genitive modifiers, `yajñāya = for sacrifice`, `ācarataḥ = of one acting`, and complete dissolution agree; the paraphrases preserve the same sacrifice relation. |
| 4.24 | **Retained.** The documented ladle/instrument interpretive variant remains consistent in its row, literals, paraphrases, and title pin; `arpaṇam` and `haviḥ` were not mechanically rewritten. |
| 4.25 | **Retained.** Both explicit `apare` rows retain the lexical `others / अरू / अन्य`; the literal’s some/others contrast is contextual, and no new row or unsupported `daivam` case substitution was made. |
| 4.26 | **Retained.** The chapter anvaya has `anye` in both clauses and the printed sandhi is `...viṣayānanya`; published padacchedas conflict between `anya` and `anye`, so Sanskrit, IAST, anvaya, and the focused some/others pins were not changed. |
| 4.27 | **Retained.** The others offer the activities of senses and breaths into the knowledge-kindled fire of self-restraint; rows, literals, and paraphrases agree. |
| 4.28 | **Retained.** Wealth, austerity, yoga, scriptural study, and knowledge remain a cumulative list; the earlier exact reference fixture synchronization remains intact. |
| 4.29 | **Retained.** The one explicit `apare` row remains lexical `others`; reciprocal breath offering, restraint, and devotion agree. No row was invented for an implicit subject, and the contextual some/others rendering was not used to justify a mechanical rewrite. |
| 4.30 | **Corrected only in the Nepali paraphrase.** The instrument is again `यज्ञले`, matching the literal and compound; `api = indeed / पनि / भी` remains a supported emphatic reading. |
| 4.31 | **Retained.** Tasting the remnant nectar, reaching eternal Brahman, and the non-sacrificer’s lack of this/next world agree in all three paraphrases and literals. |
| 4.32 | **Retained.** The mouth of Brahman and action-born sacrifices agree; the established `brahmaṇaḥ = of Brahman (the Vedas)` explanatory-row pin and corrected paraphrases remain. |
| 4.33 | **Retained.** Knowledge-sacrifice’s superiority to material sacrifice and all action culminating in knowledge agree across the rows, literals, and paraphrases. |
| 4.34 | **Retained.** `tat` points to that knowledge; prostration, questioning, service, and instruction by the seers of truth agree, with no mandatory pointer rewrite. |
| 4.35 | **Corrected in the `yāsyasi` row.** The new contextual phrases are parenthesized; the separate negation and the existing negative literals/paraphrases remain unchanged and agree. |
| 4.36 | **Corrected in the English paraphrase.** Present `asi` and future `santariṣyasi` are preserved; the other lanes and word rows remain unchanged. |
| 4.37 | **Retained.** The kindled-fire analogy, fuel/actions reduced to ashes, and `kurute = reduces, makes` are consistent with the complete literals and paraphrases. |
| 4.38 | **Retained.** Knowledge as purifying, finding it in the Self, by oneself, and in due time agree; the established `kālena` and `pavitram` pins and corrected paraphrases remain. |
| 4.39 | **Retained.** Faith, intent on that knowledge, subdued senses, attainment of knowledge, and soon reaching supreme peace agree; `tatparaḥ` was not rewritten speculatively. |
| 4.40 | **Corrected.** The nominative `doubting soul` row now agrees with `vinaśyati`; the genitive `saṁśayātmanaḥ` row and negative world/happiness list remain, and the literals no longer add an unsupported contrast absent from the paraphrases. |
| 4.41 | **Retained.** Renounced actions, doubt cut by knowledge, self-possession, and nonbinding action agree. The Dhanañjaya literals and Arjuna paraphrase addressee synonym remain under the existing exact pins. |
| 4.42 | **Retained.** Therefore, ignorance-born doubt dwelling in the heart, the sword of knowledge, yoga, and arising agree. The later accepted natural localized `ajñāna` forms and their explicit tests remain; this repeat introduced no new unbracketed wording. |

## Disputed readings deliberately not changed

- **4.22 `atītaḥ`:** sources support “beyond/gone beyond/surpassed,” but they
  do not establish one mandatory replacement for the existing localized
  crossed-form glosses. The verse’s `dvandva` row and complete literals already
  carry the beyond-opposites relation.
- **4.25 and 4.29 `apare`:** the lexical `others` row and the contextual
  some/others literals can coexist. The anvaya supplies only the rows that
  exist; no implicit subject was added.
- **4.26 `anye`:** the anvaya and focused pins favour the current `anye`
  analysis, while published padacchedas disagree. No form correction was made
  from the conflicting surface `anya` alone.
- **4.30 `api`:** `indeed / पनि / भी` is a valid emphatic reading in
  `sarve ’pi ete`; omission of a discourse particle in a natural literal is not
  by itself a semantic error.
- **4.41 addressee:** Dhanañjaya and Arjuna are accepted addressee synonyms in
  the existing pinned records; no name rewrite was forced.
- **4.42 brackets:** the later context check explicitly accepted the natural
  localized forms and pinned them. This repeat did not reopen that accepted
  exception or add parentheses to literals, which would conflict with the
  repository’s literal-boundary regression.

## Validation

- `python3 -m json.tool source/ch4.json` — valid JSON.
- Strict schema validation — **18 chapters / 700 verses OK**.
- `python3 tests/test_ch2_5_research_regressions.py` — **50 tests OK**.
- `python3 -m unittest discover -s tests -p 'test_translation_fidelity.py'` — **74 tests OK**.
- Focused padaccheda, reference-conflict, semantic-audit, literal-boundary, and
  padaccheda-reading runs — **2, 3, 16, 37, and 23 tests OK**, respectively.
- `python3 -m unittest discover -s tests -p 'test_*.py'` — **378 tests OK**.
  The run emitted only the existing nonfatal `ResourceWarning`s.
- `git diff --check` — clean. The generated-artifact status check for
  `data/ch4.js`, `chapter/4/index.html`, and the title snapshots was empty.

`data/ch4.js` and `chapter/4/index.html` remain stale generated artifacts by
authorization limit; they were not hand-edited or regenerated. No build,
regeneration, push, or merge was performed.
