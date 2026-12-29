# Chapter 2 readability-helper rollout — 2026-12-29

Rollout of the Chapter 4 pilot convention (`docs/chapter-4-helper-cleanup-2026-12-29.md`)
to Chapter 2, following Chapter 1. **Preview only — not pushed.** Same rule:
in `source/ch2.json` word rows only, the non-bracketed gloss is the pada's
lexical meaning in the literal's own word where faithful; bracketed helpers
carry only what the literal needs but the word does not; alternate senses sit
outside brackets, comma-separated. No `d`/`t`/`flow`/`lits`/`paras` changed.

## What changed (315 gloss cells vs HEAD)

- Literal-word bases: 2.36 `sāmarthyam` → शक्ति (both); 2.09 `guḍākeśaḥ` →
  अर्जुनले (गुडाकेश) / अर्जुन ने (गुडाकेश), mirroring 1.20's `pāṇḍavaḥ`;
  2.26 `nityajātam`/`mṛtam` → सधैँ जन्मिने/मर्ने; 2.50 `sukṛta`/`duṣkṛte` →
  सुकृत/दुष्कृत; 2.16 `bhāvaḥ`/`abhāvaḥ` → अस्तित्व/अस्तित्वहीन (no longer
  भाव/अभाव); 2.13 `dhīraḥ` धीर → ज्ञानी.
- Verse-voice alignment: HI `uvāca` बोले → कहा/कहे (2.01, 2.02, 2.04, 2.09,
  2.10, 2.11, 2.54, 2.55); HI `tvam` तुम → तू/तुझे to match the literals'
  tu-forms (2.11, 2.12, 2.26, 2.27, 2.30, 2.33); HI `arhasi` योग्य हो →
  चाहिए where the literal reads "करना चाहिए" (2.25–2.27, 2.30, 2.31).
- Helpers only where the literal supplies the word: 2.08 `apanudyāt` HI →
  दूर कर सकता (है); 2.17 `vināśam` NE → नष्ट (विनाश); 2.39 `yuktaḥ` NE →
  जोडिएर (युक्त); 2.61 `yuktaḥ` → संयमी (युक्त), `matparaḥ` → ममा तत्पर /
  मुझमें ही तत्पर; 2.57 `tat`#1 helpers shortened to (जे आए पनि)/(जो भी मिले).

## Documented decisions kept (tests caught two over-reaches)

- 2.02 `anārya` stays आर्य-अयोग्य (NE+HI) — `test_2_02_hindi_does_not_reverse_arya_qualifier`
  pins the compact form; adopting the literal's full phrase made the row a
  literal copy and broke the qualifier-direction guard.
- 2.16 `antaḥ` stays the truth (conclusion) / तत्त्व (निष्कर्ष) — reviewed
  contextual gloss in `test_contextual_word_glosses`; the bracket now renders
  muted, so it is kept rather than deleted.

## Tests synced

Pins updated in `test_ch2_5_research_regressions.py` (2.43 `bahulām` →
भरिएका/भरे (प्रचुर), keeping the row separate as the test intends; 2.69
`paśyataḥ` हेर्ने → देख्ने, still attributive, now the literal's word),
`test_semantic_audit.py` (REVIEWED 2.10 `bhārata` → हे भरतवंशी, as at 1.24),
`test_padachheda_glosses.py` (2.57 `tat`#1 shortened helpers), and
`test_translation_fidelity.py` (`ROW_LITERAL_CENSUS` 938 → 936: `vacaḥ`
"words" at 2.10 and `dharmasya` "dharma" at 2.40 now carry the literal's
word). `tests/fixtures/reference_conflicts.json` verses 2.06, 2.09, 2.71
regenerated from source.

## Verification

`python3 -m unittest discover` — 387 tests OK. Full `python3 build.py` —
green (browser suite skipped in sandbox; artifact-drift check skipped while
edits are uncommitted). Preview server serves the rebuilt `data/ch2.js`
(verified: 2.09 अर्जुनले (गुडाकेश), 2.07 शरण में आया हूँ present).
