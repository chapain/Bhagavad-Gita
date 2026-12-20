# Paraphrase parity review — 1.01–2.72 (2026-12-12)

## Scope and standard

Read all 119 paraphrases in 1.01–1.47 and 2.01–2.72 against their Sanskrit,
word rows and English, Nepali and Hindi literals. A paraphrase may use natural
language, context and explanatory phrasing, but it should preserve the verse's
claims, actors, actions, relationships, qualifiers and sequence. It should not
replace a Sanskrit claim with a stronger, narrower or contradictory one, or
silently add a new event. The three languages should communicate the same
paraphrase meaning. This is a completed review of these ranges only; it does
not certify paraphrases elsewhere in the book.

## Coverage

| Verses | Status | Outcome |
|---|---|---|
| 1.01–1.47 | Read | Corrected address, unsupported simultaneity/intensity, event wording, negation/intent, and the contrastive force of 1.38; aligned 1.45's “great sin” across languages. |
| 2.01–2.72 | Read | Corrected a misaddress in 2.09; narrowed several explanations to the actual Sanskrit (including sensory contact, the imperishable quality, the well analogy, the abstinence/taste distinction, and the memory sequence); restored future tense in 2.53 and parity with literal wording at 2.25, 2.33 and 2.70. |

**Progress:** 119 of 119 verses in the requested range reviewed. Other verses
remain outside this paraphrase pass.

## Corrections made

### Chapter 1

- **1.07:** Replaced “best of priests” / “गुरुजी” / “गुरुवर” with the verse's
  address to the “best among the twice-born” / “द्विजश्रेष्ठ.” The paraphrase had
  substituted a role for the stated address.
- **1.12:** Removed “great” from the conch; the verse calls Bhīṣma mighty but does
  not describe that conch as great. The conch's sound remains forceful.
- **1.13:** Removed “together” / “एकैपटक” / “एक साथ,” which added simultaneity,
  and replaced the amplified “tremendous clamour / विशाल गर्जना” with the
  Sanskrit's tumultuous sound. The paraphrases now preserve the sudden sound and
  the listed instruments.
- **1.14:** Removed the English-only action “raised” the conches; the verse says
  they blew them.
- **1.19:** Replaced “deafening” in all three languages with “tumultuous,”
  matching the verse's sound-quality word.
- **1.22:** Replaced “coming / आने वाले” battle with “this” battle; the verse
  says *asmin*, “this.”
- **1.35:** Changed “I will not kill” to “I do not wish to kill,” preserving
  `na hantum icchāmi` as a statement of desire, not a categorical prediction.
- **1.38:** Replaced “True / साँचो हो / सच है” with “Although / यद्यपि.” The
  Sanskrit introduces a concession: even though the greed-blinded people do
  not see the fault and sin.
- **1.45:** Made all three paraphrases say “great sin” / “महापाप,” rather than
  English “terrible wrong” and Hindi “अन्याय.”
- **1.46:** Removed Nepali “कैयौँ गुणा” (“many times”) and kept the comparative
  sense without amplifying it.

### Chapter 2

- **2.09:** Removed the implication that Arjuna is being addressed as a king.
  `parantapa` describes Arjuna as the enemy-subduer; Dhṛtarāṣṭra is the king
  being told the story.
- **2.14:** Replaced “contact with the world” with contact between the senses
  and their objects, and changed “learn to endure” to the direct command
  “endure”; restored both vocatives in each language.
- **2.17:** Replaced “changeless” with “inexhaustible” (`avyaya`) and removed
  “nothing in existence,” which was not in the verse.
- **2.20:** Replaced “timeless” with “ancient” (`purāṇa`), across the three
  paraphrases.
- **2.25:** Replaced “no reason to mourn” with the stated obligation not to
  grieve, matching the corrected literals.
- **2.26:** Removed “mistakenly / गल्तीले / भूल से”; the verse presents a
  conditional viewpoint and does not label it mistaken in this clause.
- **2.33:** Replaced “refuse to fight” with “do not fight,” and aligned the
  three outcomes to abandoning one's own dharma and glory and incurring sin.
- **2.45:** Replaced the misleading “Vedas move within the guṇas” and “purity”
  for sattva with “the Vedas concern the three guṇas” and being established in
  sattva.
- **2.46:** Restored the actual comparison of a well's use with the Vedas' use
  for the discerning brāhmaṇa; removed “no extra purpose” and the unsupported
  “sage who has realised the truth.”
- **2.49–2.50:** Removed “ordinary / सामान्य” from action in 2.49 and “only”
  from result-seeking. Replaced “this very life” with “here” in 2.50.
- **2.52:** Replaced “mind” with “intellect” and removed the narrowing to
  scriptures; the text says what has been heard and what remains to be heard.
- **2.53:** Changed “you have reached yoga” to the future “you will attain yoga.”
- **2.59:** Replaced fasting/food-abstinence with abstaining from sense objects;
  changed “craving/लोभ” to “taste/रस,” and removed “Supreme Truth,” which adds
  “truth” to the verse's “Supreme.”
- **2.63:** Restored the distinction between confusion of memory and the later
  loss of memory that precedes the ruin of understanding.
- **2.64:** Replaced Hindi “wins peace” with “attains peace.”
- **2.70:** Replaced “rivers” with the verse's “waters,” “remains serene” with
  “attains peace,” and “craves desire itself” with “longs for desires,” keeping
  the image and conclusion aligned with the Sanskrit and literals.
- **2.71:** Replaced Nepali/Hindi “greed” with the closer “free from longing” /
  “निःस्पृह,” alongside freedom from possessiveness and ego.

## Verification

Paraphrase-specific regression tests cover high-risk corrections including
1.07, 1.13, 2.14, 2.17, 2.46, 2.53, 2.59, 2.63 and 2.70. The full build
passes: 253 Python tests, 560 site-health checks, 9,889 study-structure checks
and 978 document assertions. The global paraphrase-overlap check also passes
for all 2,100 language/verse pairs (maximum overlap 79.8%). Browser tests were
skipped because Playwright/Chromium are unavailable; artifact-drift verification
was skipped because source edits are uncommitted.

## Follow-up review: 2.01–2.09 literals and 3.01–6.47 paraphrases

The 2.01–2.09 literal gap was checked against Sanskrit and each language's
word rows. No additional literal edit was warranted. The existing 2.02
paraphrases were also tightened: all three now render `anāryajuṣṭam` as
unworthy of a noble/Āryan person and retain the lack of heaven and resulting
disgrace, rather than turning these into a claim that the state merely does not
suit Arjuna personally.

All three paraphrases for **3.01–6.47** were read against the Sanskrit, glosses
and literals. The review preserves idiomatic expression while checking that it
carries the same propositions and does not add claims. Main corrections:

- **3.02:** Kept the speaker's uncertainty as apparent ambiguity and confusion,
  rather than treating the words as simply unclear.
- **3.14–3.15:** Made the chain from action to sacrifice, rain, food and beings
  explicit without changing the order; retained Brahman and the Imperishable in
  the causal statement of 3.15.
- **3.19, 3.25, 3.29–3.30, 3.34:** Clarified duty with non-attachment, the
  wise person's world-welfare aim, the instruction not to unsettle those with
  incomplete understanding, the surrender of action and freedom from agitation,
  and the warning not to be ruled by attraction or aversion.
- **3.32:** Restored all parts of the English judgment (`sarvajñānavimūḍhāḥ`,
  `naṣṭān`, `acetasaḥ`) and the finding-fault clause; an overlap/lag audit then
  caught and prompted the same English tightening so its compression would not
  obscure those claims.
- **3.39:** Restored `duṣpūreṇa` (“insatiable / impossible to fill”) in English,
  Nepali and Hindi. The earlier paraphrases described desire as an enemy/fire
  but dropped this explicit qualifier.
- **3.42:** Restored the opening claim in Hindi that the senses are held to be
  higher, before the sequence mind → intellect → Self. The other two languages
  already carried that first rung.
- **4.13:** Removed “I stand beyond them all” / equivalent from all three
  paraphrases. The verse says the Lord created the fourfold order according to
  qualities and actions, yet should be known as imperishable and a non-doer; it
  does not state that he stands beyond the orders.

Other reviewed idioms were retained when the central claims and relations
matched the source; this includes the linked sacrifice imagery, contextual
paraphrases of `lokasaṅgraha`, and the continuous meditation instructions across
6.20–6.24. The literal review for 3.01–6.47 found no further supported literal
corrections.

**Updated coverage:** 489/700 literals reviewed in the 2026-12 pass; 489/700
paraphrase verses reviewed in the current parity passes (1.01–12.20, with the
previously reviewed 1.01–2.72 tranche counted once). Chapter 3–6 regression
checks pin the corrections already recorded above. Automated checks remain
consistency screens rather than a substitute for this reading.

Latest validation after the Chapter 7–12 pass: `python3 build.py` passes 263
Python tests, 560 site-health checks, 9,889 study-structure checks, 978 document
assertions, and the overlap audit for all 2,100 language/verse pairs (maximum
overlap 79.8%). Browser tests were skipped because Playwright/Chromium are
unavailable; artifact-drift checking was skipped because source edits are
uncommitted. Share artwork was not repainted because Pillow is not installed.

## Follow-up review: Chapters 7–12

All three literals and paraphrases for **7.01–12.20** were checked against the
Sanskrit and word rows, including the sequential meditation instructions,
causal and conditional claims, lists of divine manifestations, the vision
narrative, and the qualities in Chapter 12. Corrections supported by that
reading:

- **8.12:** Changed each paraphrase from breath “rising” to the stated action
  of fixing the breath at the head. The Sanskrit and glosses specify placement,
  not upward movement.
- **9.04 (Nepali):** Replaced “formless” with “unmanifest” for
  `avyaktamūrtinā` and restored the explicit statement that the Lord is not
  situated in the beings.
- **10.29:** Corrected `saṁyamatām` and all three literals from “rulers” or
  “controllers” to “those who restrain”; paraphrases now express that as those
  who discipline / maintain restraint. The neighboring aquatic-beings term is
  retained as such.
- **12.05:** Removed “the Absolute / परमात्मा,” which is not stated in the
  verse; each paraphrase now speaks of the unmanifest goal and the greater
  difficulty for embodied beings.
- **12.17 (Hindi):** Replaced “giving up both good and bad actions” with
  “renouncing both auspicious and inauspicious,” avoiding a restriction to
  actions not present in `śubhāśubhaparityāgī`.

The remaining reviewed wording was retained where idiomatic paraphrase kept
all material claims, actors, relations and qualifiers without adding a
substantive claim. No further literal corrections were supported for Chapters
7–9 or 11–12.

**Coverage after this tranche:** 489/700 literal verses and 489/700 paraphrase
verses (Chapters 1–12) have been recorded in these review passes; Chapters
13–18 remain pending.


## Final tranche: Chapters 13–18

Reviewed all three paraphrases for **13.01–18.78** against the Sanskrit, word
rows and literals, checking material claims, actors, actions, relations,
grammatical roles, qualifiers and negation. Supported corrections:

- **13.05:** Restored *buddhi* as intellect and *avyakta* as the unmanifest in
  English, Nepali and Hindi, instead of “reasoning mind” or an unseen root.
- **13.08:** Replaced “sense-pleasures” with the broader sense-objects in all
  three languages, as stated by `indriyārtheṣu`.
- **13.30 (English):** Removed the added “root” and “branching” imagery; the
  Sanskrit and word rows say the manifold states rest in the One and spread
  from it.
- **14.02:** Replaced “become one with me” with attaining unity of being /
  oneness of nature with me, following `sādharmyam` and the row glosses.
- **15.16:** Removed “Self” / “आत्म-तत्त्व” added to `kūṭastha`; the verse calls
  it the unchanging, which is called the imperishable.
- **15.17:** Restored “imperishable” for `avyaya` in all three paraphrases and
  corrected Hindi “pervades” to “enters” for `āviśya`.
- **18.12 (English):** Removed the invented instruction to cling to results and
  restored the statement that the threefold fruit comes after death to
  non-renouncers, but never to renouncers.
- **18.61 (English and Hindi):** Removed an invented wheel and restored
  `māyā` rather than “power” as the means by which beings are made to revolve.
- **18.64:** Restored `bhūyaḥ` (“again”) instead of “final” in English and Hindi;
  removed “friend” from Nepali, which adds a relationship not stated by
  `iṣṭo 'si me` (“you are dear to me”).
- **18.66:** Removed the additions “adharma” and “sense of being the doer” from
  all three languages. The verse says to abandon all dharmas, take refuge in
  the speaker alone, and receive release from all sins.

Other reviewed paraphrases were retained where idiomatic wording preserved the
source's claims and relations. No further literal corrections were supported
for Chapters 13–18. Regression tests pin the confirmed paraphrase corrections.

**Final coverage:** 700/700 verses in Chapters 1–18 reviewed across the current
parity passes. This completes the requested literal and paraphrase review
through Chapter 18.

**Final validation:** `python3 build.py` passes with 273 Python tests, 560
site-health checks, 9,889 study-structure checks, 978 document assertions, and
all 2,100 language/verse overlap pairs below 80% (maximum 79.8%). SEO checks
also pass. Browser tests were skipped because Playwright/Chromium are
unavailable; artifact-drift checking was skipped because source changes are
uncommitted. Share artwork was not repainted because Pillow is unavailable.
