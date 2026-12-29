# Chapter 1 readability-helper rollout — 2026-12-29

Rollout of the Chapter 4 pilot convention (`docs/chapter-4-helper-cleanup-2026-12-29.md`)
to Chapter 1. **Preview only — not pushed.** Same rule: in `source/ch1.json`
word rows only, the non-bracketed gloss is the pada's lexical meaning in the
literal's own word where faithful; bracketed helpers carry only what the
literal needs but the word does not (case/postposition, supplied object,
correlative form); alternate senses sit outside brackets, comma-separated.
No `d`/`t`/`flow`/`lits`/`paras` text changed.

## What changed (277 gloss cells vs HEAD)

- Literal-word bases: 1.03 `dhīmatā` → विद्वान् (literal's word);
  1.05–1.06 `vīryavān` → वीर्यवान्; 1.10 `balam` → शक्ति (both, NE+HI);
  1.20 `kapi` HI → वानर; 1.07 `nāyakāḥ` → नायक; 1.01 `pāṇḍavāḥ` →
  पाण्डुका छोराहरूले / पांडु के पुत्रों ने (literal wording, subject marker kept).
- Helpers added where the literal supplies the word: 1.03 `vyūḍhām` →
  सजाएका (छन्) / सजाई (है); 1.22 `kāmān` → उत्सुक (चाहने);
  1.28 `janam` → स्वजनहरूलाई (मानिस); 1.27 `bandhūn` HI → कुटुंबियों (को);
  1.15 `bhīma` → महापराक्रमी (भयानक).
- Ordinary lexical fixes: `uvāca` HI बोले → कहा (1.01, 1.02, 1.25, 1.47);
  1.26 NE kinship rows dropped trailing -लाई to match the literal list;
  1.45 `aho`/`bata` हाय → अहो; 1.40 `adharmaḥ` EN → adharma (irreligion).

## Documented decisions kept (tests caught four over-reaches)

Reverted to the previously reviewed forms, which render the same under the
new muted-bracket styling:

- 1.02 `duryodhanaḥ` दुर्योधन (ले)/(ने) — agent-marker connection pin.
- 1.03 `putreṇa` छोरा (द्वारा)/पुत्र (द्वारा) — visible instrumental pin.
- 1.32 `rājyena`/`bhogaiḥ`/`jīvitena` NE राज्यले/भोगहरूले/जीवनले —
  "archived forms" pin forbids normalizing to the literal's को-phrasing.
- 1.35 `ghnataḥ` मार्दा/मारते हुए — concession stays on the `api` rows.
- 1.23 `dhārtarāṣṭrasya` धृतराष्ट्रका छोराको / धृतराष्ट्र के पुत्र का.
- 1.38 `kulakṣaya` कुलको विनाश (बाट) / कुल के विनाश (से) — causal reading.
- 1.21 `hṛṣīkeśam` HI stays हृषीकेश को — book-wide guard bans से for 'to X'.

## Tests synced

Pins updated in `test_ch1_contextual_glosses.py` (4), `test_literal_review_boundaries.py`
(1: 1.40 `kṣaye`), `test_semantic_audit.py` (REVIEWED 1.04 `samāḥ` सरह→समान,
1.13 `paṇava`, 1.24 `bhārata`; parity tail 1.37 `bāndhavān`),
`test_title_audit_regressions.py` (5), `test_translation_fidelity.py`
(1.22 `samudyame` pin; `ROW_LITERAL_CENSUS` 944 → 938, six EN glosses now
carry the literal's word), and `tests/fixtures/reference_conflicts.json`
(verses 1.08, 1.09, 1.13 regenerated from source).

## Verification

`python3 -m unittest discover` — 387 tests OK. Full `python3 build.py` —
green (document assertions and study checks pass; browser suite skipped in
sandbox, no Playwright/Chromium; artifact-drift check skipped while edits
are uncommitted). Preview server serves the rebuilt `data/ch1.js`.

## Addendum (same day, reader review): 1.02 literal subject

A reader review flagged the 1.02 Nepali literal's split subject
("दुर्योधन … पुगे, र राजाले यी वचन बोले"). Checked against the Sanskrit —
`तदा राजा दुर्योधनः … वचनम् अब्रवीत्`, one subject with `rājā` as appositive
title — and against Bhagavad-gītā As It Is 1.2 (Vedabase): "King Duryodhana
went to his teacher and spoke the following words." The literals of 1.02
were merged in all three languages, e.g. Nepali now reads "…देखेर, राजा
दुर्योधनले त्यसपछि आफ्नो गुरुकहाँ पुगेर यी वचन बोले।" Word rows unchanged
(`duryodhanaḥ` keeps its bracketed agent markers per the existing pin).

## Addendum 2 (same day, reader review): appositive case must match

Reader principle: word meanings must sum to valid NE/HI/EN sentences as far
as possible. At 1.03 the appositive instrumentals `drupada-putreṇa` and
`śiṣyeṇa` form one agent phrase, so agent marking appears once, on the head
noun — `putreṇa` is now bare छोरा/पुत्र (its old bracketed (द्वारा), kept from
the earlier pin, made the joined gloss read as two agents), and EN
`śiṣyeṇa` drops its article ("disciple", after `tava` "your"). The same
class was scanned across Chapters 1, 2 and 4: all other bracketed case
helpers are compound linkers or object markers applied uniformly. One
further fix from the scan: 1.24 `guḍākeśena` HI had duplicated marking
(गुडाकेश द्वारा (से)); the redundant (से) is removed. This apposition check
now applies to every remaining chapter rollout.

## Addendum 3 (same day): joined-gloss validity audit, Chapters 1, 2 and 4

At the reader's request, Addendum 2's principle — the word meanings, joined
in pāda order, must sum to valid EN/NE/HI sentences as far as possible — was
audited across **all** of Chapters 1, 2 and 4: every verse's word-gloss
sequence was printed beside its literal and read against the Sanskrit
anvaya. The scan raised 60 flags; most were false positives on inspection
(parallel clauses each with their own subject, repeated Sanskrit words,
distinct case roles such as nominative speaker + instrumental agent,
adjective chains). The genuine validity defects — 26 cells — were fixed with
expected-old assertions (`/tmp/join_audit.py`, `/tmp/fix_validity.py`):

- **Single agent marking per noun phrase** (the 1.03 rule, extended):
  1.01 coupled subjects — `māmakāḥ` drops its agent ending (मेरा
  मानिसहरू / मेरे लोग), marking stays once on the head `pāṇḍavāḥ`, matching
  the literal's single तिनीहरूले/उन्होंने; 1.20 `pāṇḍavaḥ` takes the agent
  ending (अर्जुनले (पाण्डव) / पांडव ने) after `kapi-dhvajaḥ` (see below);
  2.22 `dehī` → देहधारीले, completing the agent chain to `saṃyāti`
  (the literal's subject is देहधारी आत्माले).
  Duplicated-in-one-cell marking removed: 1.39 `asmābhiḥ` (हामीले /
  हमें, without the redundant (हामीद्वारा)/(हमसे) restatement).
- **Possessive agreement with the possessed noun** (HI, book-wide census):
  1.07 `mama` → मेरी (सेना), 1.09 `mat` → मेरे (बल/सैन्यम्), 1.10 `asmākam`
  → हमारी; 2.36 `tava`#2, 2.47 `te`#2, 2.53 `te` → तेरी/तुम्हारी (बुद्धि/आसक्ति).
  The remaining मेरा/māmakāḥ-class rows all govern masculine singular nouns.
- **Voice alignment:** `uvāca` reads कहा wherever the literal's verb is
  कहा (completing the Ch2 sweep: 1.21, 1.24, 1.28; 4.05 `viduḥ` HI जानते
  हो → जानता, agreeing with मैं, as its literal reads).
- **Article clashes after possessives:** 2.07 `śiṣyaḥ` "a disciple" →
  "disciple" (after "your"), 2.52 "your the mire" → "your mire";
  2.40 `dharmasya` → "dharma" (after "this"), mirroring the 1.03 fix.
- **Doubled postpositions / redundant rests:** 1.33 NE arthe का लागि →
  लागि (जसका लागि, not "जसका का लागि"); 1.37 `janam` drops its
  (मानिस) restatement; 1.25 NE `samavetān` जम्मा → भेला (matching भेला
  भएर in the literal).
- **Miscellaneous:** 2.68 HI हे महाबाहु → हे महाबाहो (vocative, as the
  literal reads); 4.23 `pravilīyate` HI → विलीन हो जाते हैं (plural,
  agreeing with कर्म); 4.39 `śāntim` HI शांति → शान्ति (book spelling).

Pin syncs: `test_ch1_contextual_glosses` (1.01 test re-scoped to the
one-marking rule), `test_ch4_finalization` (4.39 spelling),
`test_title_audit_regressions` (1.33 arthe), `tests/fixtures/
reference_conflicts.json` (1.09 entry regenerated from source, with a
dated amendment note in `test_reference_conflicts.py`). 387 tests OK;
full `python3 build.py` green; preview curl-verified (old forms absent,
new forms served). Not pushed — chapters 1, 2 and 4 remain in reader
review; the same audit joins the checklist for Chapters 3, 5–18.
