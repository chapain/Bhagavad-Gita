# Chapter 4 literal and word-meaning review — 2026-12-27

## Scope

This is a new, sequential anvaya-based review of Chapter 4, the first of the
18 chapters. It is separate from the historical whole-book audits. For each
verse, the Sanskrit/anvaya, relevant `flow` rows, and EN/NE/HI literals are read
together. Source edits require explicit approval. The completion request authorized
best-effort completion of the remaining Chapter 4 after review; applied
changes are limited to that scope and are pinned in the focused regressions. This log records applied decisions and pending
proposals and is not a chapter-wide certification. After Chapter 4 is complete,
Chapter 5 will begin a new sequential pass using the same approval and recording steps.

## Applied: 4.14 — literal and Nepali `spṛhā` correction

Anvaya: `कर्माणि मां न लिम्पन्ति, कर्मफले मे स्पृहा न; यः माम् इति अभिजानाति सः कर्मभिः न बध्यते।`

The final clause `saḥ karmabhiḥ na badhyate` has no `api`, so the unsupported
NE/HI “also” particles were removed. English is unchanged.

- **EN (retained):** `Actions do not stain me, nor have I any longing for the fruit of action; he who knows me thus is not bound by actions.`
- **NE before:** `कर्मले मलाई लिप्त पार्दैन, न मलाई कर्मफलको कामना नै छ; जसले मलाई यसरी जान्दछ, ऊ पनि कर्मले बाँधिँदैन।`
- **NE applied:** `कर्मले मलाई लिप्त पार्दैन, न मलाई कर्मफलको कामना नै छ; जसले मलाई यसरी जान्दछ, ऊ कर्मले बाँधिँदैन।`
- **HI before:** `कर्म मुझे लिप्त नहीं करते, न मुझे कर्म-फल की इच्छा ही है; जो मुझे ऐसा जानता है, वह भी कर्मों से नहीं बँधता।`
- **HI applied:** `कर्म मुझे लिप्त नहीं करते, न मुझे कर्म-फल की इच्छा ही है; जो मुझे ऐसा जानता है, वह कर्मों से नहीं बँधता।`

For `spṛhā`, Nepali `लालसा` is changed to **`कामना`**. This is more idiomatic
here and matches the literal's `कर्मफलको कामना`; `लालसा` can sound more like
greed or craving. English `longing` and Hindi `लालसा` are retained.

- **Row applied:** `spṛhā = longing / कामना / लालसा` (formerly `spṛhā = longing / लालसा / लालसा`).

The `limpanti = cling to, stain / लिप्त पार्दछन् / लिप्त करते हैं` pin and the
other established rows remain unchanged. Paraphrases, Sanskrit, IAST, anvaya,
flow structure, and metadata were not changed in that initial edit. The later
paraphrase alignment is recorded below. Regressions
`test_4_14_anvaya_literal_removes_unsupported_also` and
`test_4_14_sprha_nepali_uses_kamana` record the applied decisions; they have not
been run in this source-only pass.

## Applied: 4.15 — Nepali second-clause alignment

Anvaya: `मुमुक्षुभिः पूर्वैः अपि एवं ज्ञात्वा कर्म कृतम्; तस्मात् पूर्वैः पूर्वतरं कृतं कर्म एव त्वं कुरु।`

The approved alignment restores the second-clause agent `pūrvaiḥ` and makes
`pūrvataram` and `kṛtaṃ karma` explicit. EN and HI are retained; Hindi already
has `पहले`. No word-row or flow change is proposed or applied.

- **EN (retained):** `Knowing this, the ancient seekers of liberation performed action; therefore you too perform action, as was done before by the ancients.`
- **NE before:** `यो जानेर, प्राचीन मुक्तिकामीहरूले कर्म गरे; त्यसैले तिमी पनि कर्म गर, जसरी पुरातनकालमा गरिएको थियो।`
- **NE applied:** `यो जानेर, प्राचीन मुक्तिकामीहरूले कर्म गरे; त्यसैले तिमी पनि कर्म गर, जसरी पूर्वजहरूद्वारा पहिले कर्म गरिएको थियो।`
- **HI (retained):** `यह जानकर प्राचीन मुक्तिकामियों ने कर्म किया; इसलिए तू भी कर्म कर, जैसा पूर्वजों ने पहले किया था।`

The regression `test_4_15_anvaya_literal_restores_ancient_agent` pins the exact
literals and the retained repeated rows; it has not been run in this pass.

## Applied: 4.16 — bracketed `yat` readability helper

Anvaya: `किं कर्म किम् अकर्म इति अत्र कवयः अपि मोहिताः; तत् कर्म ते प्रवक्ष्यामि यत् ज्ञात्वा अशुभात् मोक्ष्यसे।`
IAST: `kiṃ karma kim akarma iti atra kavayaḥ api mohitāḥ; tat karma te pravakṣyāmi yat jñātvā aśubhāt mokṣyase.`

The three literals are retained:

- **EN (retained):** `What is action, what is inaction — even the wise are bewildered here; I shall declare to you that action, knowing which you will be released from evil.`
- **NE (retained):** `के कर्म, के अकर्म — यस विषयमा ज्ञानीहरू पनि अलमलमा परेका छन्; म तिमीलाई त्यो कर्म बताउनेछु, जसलाई जानेर तिमी अशुभबाट मुक्त हुनेछौ।`
- **HI (retained):** `क्या कर्म, क्या अकर्म — यहाँ ज्ञानी भी उलझन में हैं; मैं तुझे वह कर्म बताऊँगा, जिसे जानकर तू अशुभ से मुक्त हो जाएगा।`

The only source change is the approved `yat` row:

- **Before:** `yat = which / जुन / जो`
- **Applied:** `yat = which / जुन (जसलाई) / जो (जिसे)`

The bracketed `जसलाई` / `जिसे` forms make the relative-object reading explicit
while retaining the lexical bases `जुन` / `जो`. The existing `iti`/`atra`
decision and all other rows are unchanged. The regression
`test_4_16_yat_readability_helper_is_bracketed` pins the literals and row; it
has not been run in this source-only pass.

## Applied: 4.17 — `gahanā` alignment

Anvaya: `कर्मणः हि अपि बोद्धव्यं, विकर्मणः च बोद्धव्यम्, अकर्मणः च बोद्धव्यम्; कर्मणः गतिः गहना।`
IAST: `karmaṇaḥ hi api boddhavyaṃ, vikarmaṇaḥ ca boddhavyam, akarmaṇaḥ ca boddhavyam; karmaṇaḥ gatiḥ gahanā.`

The final predicate now carries both established senses, “deep” and
“mysterious,” in all three literals:

- **EN applied:** `Indeed the nature of action must be understood, and of forbidden action too, and of inaction; the course of action is deep and mysterious.`
- **NE applied:** `निश्चय नै कर्मको स्वरूप बुझ्नुपर्छ, र विकर्मको पनि, र अकर्मको पनि; कर्मको गति गहिरो र रहस्यमय छ।`
- **HI applied:** `निश्चय ही कर्म का स्वरूप समझना चाहिए, और विकर्म का भी, और अकर्म का भी; कर्म की गति गहन और रहस्यमय है।`

The Nepali paraphrase now also says `कर्मको गति गहिरो र बुझ्न गाह्रो छ`; the
English and Hindi paraphrases already carried the deep/mysterious reading.
The only row refinement is:

- **Row applied:** `gahanā = mysterious, deep / गहिरो (र रहस्यमय) / गहन (और रहस्यमय)`.

The bracketed localized forms expose the second sense without replacing the
lexical bases `गहिरो` / `गहन`. The English row remains `mysterious, deep`.
Sanskrit, IAST, anvaya, the other word rows, flow structure, and metadata are
unchanged. Regression `test_4_17_gahanā_literal_row_and_paraphrase_agree`
pins the applied values.

## Applied: remaining Chapter 4 consistency pass

The completion pass re-read the remaining anvaya, flow rows, EN/NE/HI literals,
and paraphrases together. It made only the following scoped alignments:

| Verse | Applied decision | Preserved scope |
|---|---|---|
| 4.11 | Paraphrases now say taking refuge in me and receiving favour in return, rather than coming/welcome/accept. | The approved literals and `bhajāmi = I favour / अनुग्रह गर्छु / अनुग्रह करता हूँ` row are unchanged. |
| 4.12 | The Hindi paraphrase now says success (`सफलता`) rather than the fruit of action (`कर्म का फल`). | EN/NE paraphrases, all literals, and the reviewed rows are unchanged. |
| 4.14 | Paraphrases now say actions do not stain and knowing me thus frees one from action's bondage; the unsupported “equally free” / `पनि` / `भी` wording is gone. | The applied literals, `spṛhā`, and `limpanti` pins are unchanged. |
| 4.18 | Nepali/Hindi paraphrases say the wise person performs all actions, not that he completes/succeeds them. | EN paraphrase and all literals are unchanged. |
| 4.21 | Nepali/Hindi literals now say desireless (`इच्छारहित` / `इच्छा से रहित`) and controlled mind and self, matching the row and paraphrases. | EN literal and all flow/anvaya/Sanskrit structure are unchanged; the exact literal fixture was synchronized. |
| 4.28 | All three paraphrases keep the cumulative list of wealth, austerity, yoga, scriptural study, and knowledge; English no longer uses `or`, and the repeated localized alternatives were removed. | Literals, rows, and the established restoration of knowledge alongside study are unchanged; the reference fixture was synchronized. |
| 4.32 | Nepali/Hindi paraphrases now say the mouth of Brahman and birth from action, not scriptures. | EN paraphrase, all literals, and the established explanatory `brahmaṇaḥ = of Brahman (the Vedas)` row are unchanged. |
| 4.38 | Paraphrases now say one perfected in yoga finds it in the Self, by himself, in due time, rather than making it arise within himself. | All literals and the established `pavitram` row are unchanged. |
| 4.41 | Paraphrases restore `self-possessed` / `आत्मस्थ`, which the literals and `ātmavantam` row already carried. | All literals, the row, and the flow/anvaya are unchanged. |

## Reviewed retentions and remaining verses

The existing 4.24 ladle/instrument reading is a documented interpretive
variant, consistently present in its row, literals, paraphrases, and title
pin; it was not silently rewritten. The established 4.25 `daivam`, 4.32
`brahmaṇaḥ`, and 4.38 `pavitram` pins are likewise retained.

No additional edits were needed for 4.19–4.20, 4.22–4.23, 4.26–4.27,
4.29–4.31, 4.33–4.37, 4.39–4.40, or 4.42 after their anvaya and trilingual
renderings were compared. The previously approved 4.01–4.16 decisions were
not repeated or reverted, apart from the explicitly recorded 4.05 transcription
correction below.

## Validation

The Chapter 4 review and consistency pass is complete. The full Python regression
suite was run after that review:

`python3 -m unittest discover -s tests -p 'test_*.py'` — **374 tests, OK**.

The fidelity pass also corrected a missing conjunct in the already-applied 4.05
Nepali negative verb; no other 4.05 wording was changed. The measured
row-to-literal census is now **953**: the earlier approved 4.02 and 4.03 literal
alignments account for the move from 955, while the remaining Chapter 4
consistency edits do not move it. `ROW_LITERAL_CENSUS` and its focused regression
were updated with that evidence.

No build, regeneration, push, or merge was run. `data/ch4.js` and
`chapter/4/index.html` remain stale generated artifacts and were not hand-edited.

## Final sequential repeat addendum

The later 42-verse sequential review and final repeat are recorded in
[`chapter-4-repeat-review-2026-12-27.md`](chapter-4-repeat-review-2026-12-27.md).
That addendum supersedes the earlier blanket retention only for the scoped
corrections at 4.14, 4.30, 4.35, 4.36, and 4.40 listed there. The earlier
374-test result is historical; the repeat pass’s current result is **378 tests,
OK**. No generated artifact was regenerated or hand-edited.
