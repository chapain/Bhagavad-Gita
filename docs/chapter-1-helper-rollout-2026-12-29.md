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

## Addendum 4 (same day, live-app review): added words are bracketed, pairs curtailed

Reader review of the merged app flagged 1.01: `dharmakṣetre kurukṣetre`
glossed धर्म क्षेत्रमा / कुरुको क्षेत्रमा — the first member bare, the
second carrying an added को. The reader's rule, stated plainly: word
meanings must stay **loyal to the Sanskrit word**; inside pairs/compounds
**one member may be curtailed** (the literal itself does this:
धर्मक्षेत्र कुरुक्षेत्रमा); and **anything added that the Sanskrit word
does not carry goes in brackets**, never fused into the base.

All of Chapters 1, 2 and 4 were re-scanned under that rule (duplicate-token
asymmetries; compound-stem tokens whose gloss base ends in a fused
genitive). Each candidate was classified against its anvaya and literal.
Kept untouched, by the same rule: genitive-case tokens (the relation is
Sanskrit's own — `dharmasya`, `senayoḥ` …) and glosses of whole compound
words (the compound relation is the word's own content — `svargadvāram`
"स्वर्गको ढोका"). 42 cells fixed (`/tmp/fix_added_linkers.py`):

- **Dropped** (literal itself compounds, so the linker is curtailed):
  1.01 `kuru` कुरु / कुरु and first `kṣetre` → क्षेत्र (pair curtailed,
  mirroring धर्मक्षेत्र कुरुक्षेत्रमा; EN `dharma` gains "of" to pair with
  "of the Kurus"); 1.12 `siṁha` सिंह; 1.16 `kuntī` NE कुन्ती (literal
  कुन्तीपुत्र); 1.18 `pṛthivī` पृथ्वी (पृथ्वीपति); 1.22 `raṇa` युद्ध
  (युद्ध-अभियान); 1.41 `varṇa` वर्ण (वर्णसङ्कर); 4.29 `prāṇa` प्राण —
  in the prāṇa–apāna pair the literal marks the genitive once, on apāna.
- **Bracketed** (literal reads analytically; linker kept as helper,
  agreeing with its head noun): 1.12 `kuru` कुरु (वंशका); 1.35
  `trailokya` तीन लोक (को) / तीनों लोकों (के); 2.03 `hṛdaya` हृदय (को) /
  हृदय (की); 2.47 `karmaphala` कर्मफल (को); 2.53 `śruti` श्रुति (ले)/(से),
  EN "by scripture"; 2.55 `manogatān` मन (का)/(के); 4.20 `karmaphala`
  कर्मफल (को) / कर्म-फल (की); 4.27 `prāṇa` प्राण (का), matching the
  already-bracketed `indriya` (का) in the same verse; 2.07 `kārpaṇya`
  NE कायरता (रूपी), matching its bracketed HI (का).
- **Own case restored** (gloss had mirrored a literal paraphrase built
  around a supplied noun — पूजा/नाम/शरण — against the token's Sanskrit
  case): 1.07 `tān`#2 → तिनीहरूलाई/उन्हें; 2.07 `tvām`#2 → तपाईंलाई/आपको;
  2.11 `gatāsūn`/`agatāsūn` NE → मृतकहरूलाई/जीवितहरूलाई; 4.12 `devatāḥ`
  → देवताहरूलाई/देवताओं को.

Pins synced in `test_ch2_5_research_regressions.py` (4.12 devatāḥ) and
`test_ch4_finalization.py` (4.29 prāṇa retention superseded, noted inline).
387 tests OK; full `python3 build.py` green. This rule now leads the
checklist for the remaining chapters (3, 5–18): loyal base, pair
curtailment, added words bracketed.

## Addendum 5 (same day): three-law sweep — 1.02 ācāryam, and the boundary cases checked

The reader restated the rules as three laws — (1) meaning true/loyal to the
Sanskrit word; (2) words together may share one form in Sanskrit while
NE/HI/EN need not repeat it, so curtailment is allowed; (3) anything added
must be within brackets — and flagged 1.02: does `ācāryam` mean
ācārya-kahāṁ? It does not: the token is the plain accusative "the teacher"
(object of `upasaṅgamya`). NE गुरुकहाँ and HI गुरु के पास fused added
place-words into the base. Fixed: गुरु (कहाँ) / गुरु (के पास) — the joined
gloss still sums to the literal's approach phrase, and the literal itself
is unchanged (गुरुकहाँ पुगेर / गुरु के पास पहुँचे). Pin synced in
`test_literal_review_boundaries.py` with the Law-3 rationale inline.

The full sweep behind this fix (scans for fused कहाँ/पास/रूपी-type lexical
additions, genitive-ending bases, locative-ending bases on accusative
tokens, and duplicate-token form asymmetries; every candidate classified
against its anvaya/literal) found **no other genuine Law-3 violations** in
Chapters 1, 2 and 4. Boundary cases checked and kept, with reasons:

- **Case endings matching the token's own Sanskrit case/function** are
  loyal, not additions: क्षेत्रमा for locative `kṣetre`, देवताहरूलाई for
  accusative `devatāḥ`, genitive को/का on genitive tokens (`dharmasya`,
  `senayoḥ` …), and subject marking once on the head noun (the reader's
  own 1.03 rule: शिष्यले; cf. bracketed दुर्योधन (ले) at 1.02).
- **Whole-compound glosses** keep their analytic rendering — the compound
  relation is the word's own content (`svargadvāram` स्वर्गको ढोका,
  `prajñāvādān` ज्ञानीका वचन).
- **Attributive adjective agreement** (पछिको जन्म for `aparam janma`,
  प्रकारका for `bahuvidhāḥ`) and **substantivized-participle person-heads**
  (आचरण गर्ने व्यक्तिको) are established glossing style, reviewed in the
  merged passes; they add no new lexical content.
- Duplicate-token differences that remain are contextual (idiom-governed
  Hindi case at 2.07 `tvām`, gender agreement at 2.36/2.47, the deliberate
  1.01 pair curtailment) or already bracketed (2.19/2.20 `(Self)`,
  4.18 `(देख्छ)`, 4.24/4.25 bracket series).

387 tests OK; full `python3 build.py` green. Chapters 1, 2 and 4 now follow
the three laws as classified above; the laws lead the remaining rollouts.

## Addendum 6 (same day): relative-pronoun copulas and vocative placement in split compounds

Reader review of 1.07 found two gloss-pattern defects; a re-check of
Chapters 1, 2 and 4 confirmed the complete list (12 cells):

- **Copula supplied for nominal relative clauses.** `ye` (1.07) and `yaḥ`
  (2.57) head clauses whose predicate is a bare adjective — the literal
  supplies छन्/छ (NE) and हैं/है (HI), so the gloss rows now carry the
  copula as a bracketed helper: जो (छन्)/जो (हैं), जो (छ)/जो (है). Every
  other `ye/yaḥ` in 1/2/4 has a finite verb or participle predicate in its
  clause and correctly keeps bare जो.
- **Vocative हे fronted within split compounds.** In `dvijottama` (1.07)
  and `pṛthivīpate` (1.18) the flow splits the compound and हे was fused
  on the second member (द्विज हे श्रेष्ठ), breaking the compound the
  literal reads whole (हे द्विजश्रेष्ठ, हे पृथ्वीपति). हे now sits on the
  first member — हे द्विज + श्रेष्ठ, हे पृथ्वी + पति — in NE and HI; EN
  rows unchanged. All other हे placements in 1/2/4 sit on the vocative
  word itself and are correct.

387 tests OK; full `python3 build.py` green.
