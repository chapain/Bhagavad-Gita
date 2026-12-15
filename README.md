# Bhagavad Gita — Interactive Study

> **Resuming this project or handing it to someone else?**
> Read **[AGENTS.md](AGENTS.md)** first. It is the concise current operating
> guide: product principles, source-of-truth files, generated outputs, active
> design contracts and the build routine. Search **[HANDOFF.md](HANDOFF.md)**
> and **[PROJECT.md](PROJECT.md)** only when the task needs their detailed
> status or decision history.


**Live app → https://chapain.github.io/Bhagavad-Gita/**

A complete, offline-capable study edition of the Bhagavad Gītā — **18 chapters, 700
verses** — aligned to the Śaṅkara-bhāṣya readings, in **English · नेपाली · हिन्दी**,
with word-by-word meanings for every word in all three languages.

Open the link, then use your browser menu → **Add to Home Screen**. It installs like an
app and works with no internet connection.

---

## What it does

- **Browse** chapters → themes → verses, or start from the three ways
  (कर्मयोग 1–6 · भक्तियोग 7–12 · ज्ञानयोग 13–18). A chapter shows **one theme
  at a time** as a portrait — numeral, verse range, title, description and
  verse contents — with a rail of ticks mapping the chapter and "Theme 3 of 19" saying
  where you are. ←/→, a swipe, or Previous/Next walk the themes, and the last
  Next leads back to the first; Previous stops at the beginning. Tap a verse in the
  contents list to open the sheet, which follows the same forward-only wrap; a collapsed
  "All themes" list jumps straight to any theme, and the chapter remembers
  where you left it.
- **Every verse in its four quarters (pādas)** — Devanagari, IAST transliteration,
  a literal translation and a flowing paraphrase.
- **Study word by word** — open the four-quarter control directly below a verse,
  then tap any quarter to reveal its words and meanings in the language you're reading.
- **Learn by heart** — use a gradual memory ladder with an optional joined original, or recite a verse from memory,
  then reveal the original Sanskrit and schedule a separate self-assessed recitation review without changing quiz progress.
- **Practice** — quick, unscheduled exercises in meaning, sequence and rebuilding a śloka, from the whole Gītā or one chapter.
  Practice is separate from Learn by heart and does not change its saved progress or recitation reviews.
- **Switch language live** (English / नेपाली / हिन्दी) — titles, translations, word
  meanings and interface all follow, with Devanagari numerals in ne/hi.
- **Search** the whole book: a verse by number (`2.47` or `२.४७`), Sanskrit, IAST
  or translation, a chapter by name ("Sankhya"), a theme by its title, or one
  glossed word ("not hating" — the card says which word matched). Verse, theme
  and chapter answers arrive in their own groups under one honest total.
- **Notes on any verse** — written in the verse sheet, kept whether or not the
  verse is a favourite, and listed together in Saved.
- **Favourites**, **random verse**, **verse of the day**.
- A welcoming study front door pairs a clear path into the chapters with a featured verse, in a responsive, trilingual layout.
- **Mobile-first**: swipe between verses, hardware back button closes the verse sheet,
  safe-area insets, works offline after the first visit.

## Content

| | |
|---|---|
| Chapters · verses | 18 · 700 |
| Themes · parts | 189 · 700 |
| Word-instances glossed | 9,507 — each with English, Nepali **and** Hindi meanings |
| Languages | English, नेपाली, हिन्दी (no English fallback anywhere) |

---

## Repository layout

```
index.html              the built app — GENERATED, do not edit
manifest.webmanifest    PWA manifest (Add to Home Screen)
sw.js                   service worker (offline cache)
icons/                  canonical app icons and link-preview card (og-card.png)
404.html                not-found page; recovers #v= / #chapter= deep links
chapter.css             shared stylesheet for the 18 chapter pages (4 KB)
noto-deva-regular.woff2 Devanagari face for the chapter pages — a real file,
                        fetched once and shared by all 18 (was inlined as
                        base64, which made chapter.css 60 KB)
chapter/N/              full-text landing page per chapter (crawler-facing)
                        Verse links are /chapter/N/#vN.NN — the page opens
                        the theme and verse disclosures, then highlights that verse.

source/                 ← edit here
  build_gita.py           builds the app and validates canonical chapter data
  schema.py               strict chapter JSON keys, types, IDs, ranges and flow shape
  app.html                 shell document template
  css/*.css                ordered feature styles; concatenated and inlined
  js/*.js                  ordered feature runtime; concatenated and inlined
  ch1.json … ch18.json    one compact canonical content file per chapter
  i18n_ui.py              interface strings (en/ne/hi; 232 keys each)
  study_map_contract.json  all 18 reviewed maps + safe legacy-progress data
  verify.py               shared text/transliteration helpers
  check_padas.py          verifies word splits against the pādas
  check_paraphrase.py     paraphrases must not echo their literals
  check_translations.py   banned readings, shape, words printed twice
  prove_data_only.py      proves source edits reach the built artifacts
  check_seo.py            sitemap/robots proof + 18 unique chapter titles/descriptions (`--live` fetches the site)
  check_site_health.py    chapter pages, CSS vars, og: tags, offline, a11y
  check_study_structure.py approved story maps, trilingual pearls, theme sizes

tests/                   mutation and regression checks
rebuild.sh              delegates to build.py (the same full validations)
run_gita_app.js         1034 assertions on the built document
browser_checks.py       432 live-browser checks over http (423 over file://): Learn/Practice,
                        refresh, storage, i18n, touch, offline, per-context error capture,
                        and mobile + desktop/light-dark axe-core accessibility sweeps
```

`index.html` remains a **single-shell split site**. Its document is maintained
in `source/app.html`; ordered feature sources in `source/css/` and `source/js/`
are concatenated by `source/build_gita.py`, which fills their build-time
placeholders and inlines the result. The browser therefore makes no extra
shell-asset requests. Cross-feature calls use frozen interfaces on one `App`
namespace; mutable Library, Learn, Practice and Drills state stays with its owning
feature. Shared route, reader and session transitions go through the validated
`App.session.update({...})` gateway, and architecture tests reject direct
writes outside Core. The shell is about 103 KB gzipped and loads the verses from 18
`data/ch<N>.js` files in parallel; the service worker precaches them. After the
first visit everything is cached, so the app runs offline and installs to the
home screen. Share it by link.

The JavaScript source order is also the dependency map:

| Source | Responsibility / mutable owner |
|---|---|
| `00-core.js` | shell primitives, validated shared session transitions and snapshots |
| `10-library.js` | chapter loading, verse/theme/chapter index, searchable-text index, favourites and notes |
| `12-search.js` | the search screen: query parsing, live results and highlighting |
| `20-learn.js` + `25-learn-session.js` + `27-learn-free.js` | Learn path, practice state, Learn restoration and free practice |
| `30-play.js` | Practice setup and active-exercise state (legacy `App.play` API) |
| `35-drills.js` | quiz queue, answers and drill restoration |
| `40-views.js` | route-level rendering and persistence |
| `48-reader-view.js` | scripture presentation: pāda block, the card fit, the verse card's two shapes, text size, the ⋯ menu, meaning switches |
| `50-reader.js` | verse sheet lifecycle (including the note field), history, sharing and verse navigation |
| `60-runtime.js` | event wiring, boot, restoration and deep links |

`tests/test_source_modules.py` protects this boundary: manifests must cover every
source, interfaces have one frozen publisher, mutable feature state has one
owner, inline controls cannot mutate owner internals, and shared `state` writes
are confined to Core.

---

## The study-guide map

Themes carry the chapter's story; verse cards are its individual pearls.
All **18 chapter maps have been reviewed**: Chapters 1, 2 and 17 keep their
approved maps, and the other 15 have genuine structural revisions. The book
has **189 themes and 700 one-verse parts**. Most themes hold no more than six
verses; three seven-verse arguments/portraits stay together deliberately.

`STUDY_MAPS.md` gives every storyline, range and before/after count. The exact
reviewed maps are regression-locked in `source/study_map_contract.json`.
Changing the thread does not change Sanskrit, translations, word meanings,
or the existing trilingual verse titles/descriptions and verse identities.

Saved learning progress follows retained verse ranges, not old theme indexes.
When a map changes, the new story needs reviewing; held verses, favourites and
notes survive. `source/check_study_structure.py --explain` lists the longer
passages, and the Python/Node mutation tests prove the preservation/migration
contracts reject regressions.

---

## Building

```bash
python3 build.py        # works anywhere, including from an IDE's Run button
bash rebuild.sh         # same thing, if you have a shell
```

`build.py` exists because a `.sh` file cannot be launched directly from most IDEs.
Both do the same work. Options:

```bash
python3 build.py            build + verify   (what you normally want)
python3 build.py --fast     build only, skip the tests
python3 build.py --serve    build, verify, then serve at http://localhost:8000
python3 build.py --prove    verify, then prove content authorship (~4 s)
```

`--prove` runs `source/prove_data_only.py`: eight temporary edits to chapter JSON
and UI wording, each rebuilt and found in the published output, then restored
byte-for-byte with the artifact hash re-checked. It edits source files while it
runs, so it is opt-in locally; CI runs it as its own step.

### Fixing content

**All chapter content now lives in one canonical JSON file per chapter.** Edit
`source/ch<N>.json`, run `python3 build.py`, and the app and chapter pages are
rebuilt from that data. Never edit `index.html` or `data/ch<N>.js` by hand;
both are generated.

| what you want to fix | file |
|---|---|
| chapter names, subtitles and storyline threads; themes/parts, titles and descriptions; verse text, translations, word glosses, pāda flow and colophon | `source/ch<N>.json` |
| interface wording (buttons and labels; 256 UI strings in each of three languages) | `source/i18n_ui.py` |
| shell structure, styling and client behavior | `source/app.html`, `source/css/*.css`, `source/js/*.js` |
| approved story maps and safe legacy-progress migration | `source/study_map_contract.json` |

The canonical schema deliberately has one copy of each value. Chapter names and
themes/parts use localized maps; English is not copied into separate `name`,
`sub`, `title` or `desc` fields. Each verse stores only `n`, `d`, `t`, `flow`,
`lits` and `paras`: display lines, speaker order and meter are derived from
those fields at runtime.

#### The verse you read

Each verse's `d` and `t` fields are its canonical Devanagari and IAST strings.
The app splits both on the danda `।`, pairs the segments in order and displays
them without joining, re-sandhi or other text reconstruction. An IAST segment
ending in `uvāca` is rendered as a speaker; it stays exactly where it occurs,
including the mid-verse position in 1.21 and 1.28. Every verse must yield two
non-speaker lines, and the build rejects mismatched Devanagari/IAST segments.
To correct a verse, edit its `d` and `t` strings in its chapter JSON.

#### The pāda split

The popup's four quarter-boxes and word-by-word glosses come from that same
verse's ordered `flow` array. A pāda item has its Devanagari, IAST, syllable
count, and five-field word rows (`deva`, `iast`, English, Nepali, Hindi):

```json
"flow": [
  {
    "k": "p",
    "d": "तेजः क्षमा धृतिः शौचम्",
    "t": "tejaḥ kṣamā dhṛtiḥ śaucam",
    "n": 8,
    "words": [["तेजः", "tejaḥ", "vigour", "तेज", "तेज"], ["क्षमा", "kṣamā", "forgiveness", "क्षमा", "क्षमा"]]
  }
]
```

Speaker items use `"k": "s"` and omit the syllable count. Both kinds appear in
`flow` in display order; the speaker's glosses live there too. To move a pāda
boundary, move the text in both scripts, adjust its `n`, and move the affected
word rows. The build checks that the pādas reconstruct the verse IAST, each
syllable count matches, and the word rows remain complete. The meter badge is
computed from these pāda counts; it is not a second stored value.

#### The build checks that your edit took effect

Every build validates that:

* the chapter/theme/part/verse records match the compact schema, with no
  duplicate labels or cached display fields;
* all translations and descriptions are present in English, Nepali and Hindi;
* every verse belongs to exactly one part and all 700 verse references resolve;
* the verse strings split into matching display segments and speakers;
* pāda text, word glosses and syllable counts agree.

`source/prove_data_only.py` also performs eight edit-and-restore proofs: a change
to chapter JSON must appear in the published data, and restoring the source
must restore the original build hash. `build.py` clears `__pycache__` before
every build so stale Python bytecode cannot hide an edit.

#### Dark mode

The app follows the phone's own light/dark setting. A ☾ / ☀ button in the
language bar overrides it, and that choice is remembered.

It is presentation only — no data file is involved. The colours live in two
blocks at the top of `source/css/00-foundation.css`: `:root` for light and
`html[data-theme="dark"]` for dark. Both define the same token names, so every
rule just uses `var(--x)` and nothing else changes.

Two deliberate choices, worth keeping if you edit the palette:

* **warm, not neutral** — a dark brown-black keeps the manuscript feel rather
  than looking like a generic app;
* **never pure black or pure white** — Devanagari has fine strokes, and maximum
  contrast makes them shimmer. The test suite fails the build if `#000` or
  `#fff` appears in the dark block.

All verse text passes WCAG AA in both themes (measured: 10.1:1 Devanagari,
7.3:1 transliteration, 15.1:1 translation on dark).

#### Proving the app only renders data

To verify that canonical edits reach the published artifacts, run:

```
python3 source/prove_data_only.py
```

It performs eight temporary edit-and-restore experiments: a verse string, a pāda,
a word gloss, English and Nepali translations, a Hindi theme title, a chapter
name, and an interface string. Each edit must appear in the built output and
change its content hash; after restoration, the final hash must match the
baseline byte-for-byte.

#### Content is data; code only builds and validates it

The chapter JSON contains the complete Sanskrit, translations, theme/part text,
word rows and colophon. The app derives only display conveniences from that
source: danda-separated reader segments and the meter badge from pāda syllable
counts. It does not generate verse text, translations or glosses. The old ITRANS
converter, freeze/override tools and their raw `.itx` source texts are gone.

The remaining helpers are small and check data rather than rewrite its meaning:

| file | what it does |
|---|---|
| `verify.py` | normalizes IAST and counts syllables for validation |
| `check_padas.py` | rebuilds each pāda from the word rows nested in `flow` |
| `check_paraphrase.py` | fails if any flowing paraphrase overlaps its literal by 80% or more |
| `check_translations.py` | checks built data for banned readings, Latin/spacing issues and repeated words; reports reviewed आ-form advice without blocking |
| `prove_data_only.py` | edits representative source fields and proves they reach the generated artifacts |

The builder enforces the compact schema and fails if a redundant or derived
field reappears in canonical chapter data.

---

## Editing content

Never edit `index.html`. To change a theme title, a translation or a word meaning,
edit the matching file in `source/` and run `bash rebuild.sh`.

The count locks in `run_gita_app.js` are intentional: if you add or remove a theme or
part, the suite fails until you update the expected number. That is the check catching
your change, not a bug — update the lock deliberately.

To publish: upload the built files (`index.html`, `manifest.webmanifest`,
`sw.js`, `sitemap.xml`, `robots.txt`, `chapter.css`, the `data/` folder, the
`chapter/` folder, and the icons) to the repository root. GitHub Pages serves
them within a minute or two.
Note that Pages sets a 10-minute cache, so hard-refresh to see an update immediately.
Share the site **by link** — `https://chapain.github.io/Bhagavad-Gita/`. The
service worker caches everything on the first visit, so it works offline and
installs to the home screen after that. (The split site cannot run from a
downloaded folder or `file://`; there is no single-file export.)

---

## Being found on Google

The page carries everything a crawler needs — a keyword-targeted `<title>`,
canonical URL, JSON-LD description, 18 generated **full-text chapter pages**
(every verse as static, crawlable text), `sitemap.xml` and `robots.txt`. But on a GitHub project page none of that
substitutes for telling Google the site exists. One time, in a browser:

1. Open [Google Search Console](https://search.google.com/search-console) and
   sign in.
2. **Add property → URL prefix** → `https://chapain.github.io/Bhagavad-Gita/`
3. Verify with the **HTML tag**: copy the token (the `content="…"` value),
   paste it into `source/gsc_token.txt`, rebuild and publish — the build emits
   the meta tag automatically. (Or use their HTML-file-upload method instead:
   upload the verification file to the repository root; no rebuild needed.)
4. **Sitemaps** → submit `sitemap.xml` (the app + all 18 chapter pages).
5. **URL inspection** on the site address → **Request indexing**.

**If Search Console says "Couldn't fetch":** the status is usually stale, or
the URL you typed is not the file. Run `python3 source/check_seo.py --live` —
it prints the published status code and content-type, parses the XML, fetches
every URL inside it, and tests the near-miss spellings. On this site the file
is fine (200, `application/xml`) and `sitemap.xml/` with a trailing slash is a
**404**, so submit exactly `sitemap.xml` — no slash, no query string.

Then get the link seen: set the GitHub repo topics (`bhagavad-gita`, `hinduism`,
`sanskrit`, `nepali`), and share it where readers are — r/Hinduism,
r/bhagavadgita, Quora, and Nepali Facebook groups. Indexing takes days, not
minutes; rankings on the long tail (e.g. *bhagavad gita in nepali*) take weeks.

---

## Text

Verse text follows the **Śaṅkara-bhāṣya** recension. Where a variant reading exists the
bhāṣya reading is used — for example BG 1.8 reads *saumadattis tathaiva ca*, not the
*jayadrathaḥ* variant.

Metres are detected from syllable counts: 644 verses are anuṣṭubh (4 quarters of 8),
51 are triṣṭubh (4 of 11), and 5 are irregular.

---

Created by **Dhruba Chapain**, Pokhara, Nepal. Built with AI tools, used under
the author's direction; the content was reviewed, corrected and approved by him
(see `LICENSE.md`).

© 2026 Dhruba Chapain. All rights reserved.

ॐ तत् सत्
