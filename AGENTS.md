# AGENTS.md — read this first

This is the short, durable guide for a new AI or human contributor. Read it
before changing anything. It records current rules, not session history. Search
`HANDOFF.md` for recent work/roadmap items and `PROJECT.md` for the rationale
behind a feature or settled decision; do not read both archives front-to-back.

## Product

This is Dhruba Chapain's complete offline Bhagavad Gita study edition: 18
chapters, 700 verses, English / नेपाली / हिन्दी, with Sanskrit, IAST, four
pādas, word meanings, literal translations and paraphrases. Preserve its calm,
devotional, mobile-first character and warm saffron/teal manuscript identity.

The reading path is intentional: **Three Ways → chapter → themes → verses →
four pādas → words**. Progressive disclosure keeps the first view quiet while
allowing word-level study. Do not add commentary or revive a single-file
edition unless Dhruba explicitly changes those decisions. The deliverable is
the GitHub Pages link and installable PWA.

One purpose, by the owner's ruling (2026-12-01): **a study edition for the
sincere student, not a reading app.** Casual reading is served by many books
and apps; "they can read the Gita wherever they want to." So do not add a
second front door or a plain-reading mode — no "Read the Gita" / "Study the
Gita" split, no verse-only route, no conversion of the study views into a
reader, unless Dhruba reopens it himself. This is about who the app is for,
not about a missing feature: the study path *is* the offering.

Dhruba reviews language and design closely. Verify reports against the source,
show evidence, and respectfully push back when good craft requires it. Never
silently broaden a content edit. Call him Dhruba or brother, never “bhai”.

## Governing rule

> `source/ch1.json` … `source/ch18.json` are canonical. Code renders and
> validates that content; it must not invent, rewrite or store parallel copies
> of Sanskrit, translations, glosses or pāda segmentation.

Parse structured data; never regex-rewrite JSON. Locate exact values and require
one unambiguous match. When one defect is found, inspect all 700 verses for the
same class. Green tests prove consistency, not textual correctness: read and
render the affected verse.
For word-row splits, check the combined glosses against the existing literal
translation in en/ne/hi. The literal is the semantic standard; flag conflicts
rather than silently rewriting it to fit new glosses.

## Edit here

- All chapter/verse content: `source/ch<N>.json`
- The chapter page's theme stage: `source/js/42-theme-stage.js`,
  `source/css/45-theme-stage.css` (the route stays in `40-views.js`)
- Shell document: `source/app.html`
- Ordered feature styles and behavior: `source/css/*.css`, `source/js/*.js`
  (the exact concatenation order is declared in `source/build_gita.py`)
- Cross-feature behavior: use the frozen `App.session`, `App.library`,
  `App.learn`, `App.play`, `App.drills`, `App.views` and `App.reader`
  interfaces. Shared route/reader/session fields may be read from `state`, but
  only Core may write them; features transition them through
  `App.session.update({...})`. Do not reach into another feature's mutable
  arrays or working state.
- Trilingual interface wording: `source/i18n_ui.py`
- Reviewed maps/progress migration: `source/study_map_contract.json`
- Colours: `source/css/00-foundation.css` is the ONLY place one is defined
  (`source/palette.py` parses both token blocks). `source/make_icons.py`
  repaints the PWA/social art from `--teal`; `source/check_palette.py`
  fails the build if a page, the manifest or an icon drifts.
- Build, schema and checks: `source/build_gita.py`, `source/schema.py`,
  `source/check_*.py`
- The theme stage on all 190 themes: `tests/test_theme_stage_navigation.js`.
- Architecture contracts: `tests/test_source_modules.py`. Update this test with
  an intentional boundary change; do not weaken it merely to admit a shortcut.
  No JS module may exceed **700 lines**: when one nears it, split along a real
  seam (presentation vs the state that owns it) and list the new file in
  `APP_JS_FILES` in sorted order — never raise the guard.

## Never hand-edit generated output

`index.html`, `data/ch*.js`, `chapter/*/index.html`, `method/index.html`,
`chapter.css`, `sw.js`, `sitemap.xml`, `robots.txt`, root fonts/icons and
`404.html` are generated. Change `source/`, rebuild, and keep the resulting
output diff with its source. The provenance page's source is
`source/method.html`; its numbers and quotations are checked against the data
by `check_site_health.py`, so it cannot drift.

`source/check_artifact_drift.py` enforces the "keep the output diff with its
source" half, in `build.py` and in CI: after a build it compares every
generated artifact with its committed copy, so a commit that cannot reproduce
itself fails. PR #98 (2026-11-23) is the reason it exists — the source and the
chapter pages were fixed to शत्रुतापक while `data/ch*.js` still shipped
शत्रुतापन, and every check passed because they all inspected the freshly built
tree rather than the commit. It skips itself when `source/` has uncommitted
edits, so work in progress is never reported as drift. `sw.js` (a hash over the
other artifacts) and `sitemap.xml` (commit dates that cannot exist before the
commit) are excluded on purpose.

The app is an inline shell plus 18 chapter payloads. The service worker
precaches it for offline use. Static chapter pages are the crawler-facing full
text and provide verse anchors; shares point to `/chapter/N/#vN.NN`. Do not
restore 700 share pages or promise `file://` operation.

## Current design contracts

- The chapter view is the theme stage (`42-theme-stage.js` / `45-theme-stage.css`,
  owner 2026-11-30): ONE theme at a time as a portrait — numeral, range, title,
  description, verse contents — under a `role="slider"` rail of ticks, with
  Previous/Next, ←/→ and swipe. Next wraps forward from the last theme to the
  first; Previous stops at the first. The visible progress count uses
  `Theme: current/total` (localized label and native digits); assistive text
  speaks the full count. A verse row opens the sheet at that verse, with the same
  forward-only wrap. "All themes" stays as a collapsed list; the colophon prints
  under the last theme only; the chapter remembers the last theme read. Do not
  restore the all-themes outline, the verse-card grid, cross-theme Next in the
  sheet, or the retired per-theme / continuous-reading views.
- A verse opens as a sheet. Canonical `d`/`t` produces two non-speaker display
  lines; `flow` supplies four pādas, speakers and five-field word rows.
- Word meanings are disclosed directly below the whole verse, before the
  literal and paraphrase. Keep the control obvious and keyboard accessible.
- English shows IAST; Nepali and Hindi intentionally hide it.
- Language, route, reader state and Learn/Practice state survive refresh where
  applicable. Do not break session restoration when changing a view.
- The Practice section is labelled **Practice / अभ्यास / अभ्यास**, not Play.
  Its internal route, hash, module and API stay `play` / `#play` / `30-play.js`
  / `App.play` for compatibility; do not rename those identifiers or migrate
  saved sessions merely to match the reader-facing label. The Practice
  view's quick tab remains quick, unscheduled and unscored and must not
  write Learn by heart progress; its Learn by heart tab is the only place
  that writes it. Learn by heart is not offered on the chapter page — it
  lives in Practice (2026-12-30).
- On phones, Search stays in the sticky top bar; the five destinations use the
  bottom tab bar; the verse sheet is full-screen.
- Dark mode stays warm: no pure `#000` or `#fff`. Keep bundled Devanagari fonts.
- **One palette** (2026-12-30). Every colour is a token in
  `00-foundation.css`; a literal outside the `@media print` block fails
  `check_palette.py`. `chapter.css`, `method/index.html` and `404.html`
  are generated from `palette.page_block()`, and name colours by role
  (`--page`, `--card`, `--accent`, `--saffron-text`) — never the app's
  `--paper`/`--cream`, which swap meaning between the two. Do not
  hand-write a `:root` in a static page: the build overwrites it.
- **A static page opens in the reader's theme** (2026-12-31). `chapter/N/` and
  `404.html` are separate documents, so they cannot inherit the app's tokens live.
  Each one carries `THEME_BOOT` in `<head>` — it reads `localStorage.gitaTheme` (the
  key the sun/moon writes) and sets `html[data-theme]` **before** the stylesheet —
  and `palette.page_block(theme, selector)` publishes the palette a second time on
  that attribute, which outranks `:root`. A page that paints from
  `prefers-color-scheme` alone drops a reader who chose light mode into a dark page.
  `method/` is the exception: its contract is that it reads with JavaScript off.
- **The static chapter pages are for crawlers, not for readers** (2026-12-31). `chapter/N/`
  stays published (sitemap, `chapter.css`, per-chapter titles) because it is the only
  per-chapter surface search engines rank. Nothing in the app may link to it, and a share
  must open the app on `#v=N.NN` — a health check asserts both, plus one in
  `run_gita_app.js` and one in `tests/test_theme_stage_navigation.js`.
- **The provenance page is documentation, not furniture** (2026-12-31). `method/` has
  a URL, a sitemap entry and a precache entry; no rendered page links to it. The
  health checks assert that absence — do not add a footer or chapter link back.
- **A gloss follows its own sentence** (2026-12-30). The bracketed marker in a
  word row — `(लाई)`, `(को)`, `(से)`, `(की)` — is filled from the literal the
  app prints under that verse, because a gloss has to read natural in its own
  language. It is *not* a copy of the Sanskrit vibhakti: `भीष्मम्` is an
  accusative, but the app says "भीष्मकै रक्षा गर्नुहोस्", so the row is
  `भीष्म (को)`; likewise "देवताओं की पूजा" takes `की` and "पुरुष का चिन्तन"
  takes `का`. `source/audit_case_markers.py` classifies every row against its
  sentence, the build fails on a `changed` row, and the remaining
  `bare`/`absent` rows are worked down from `audit/case-markers.md`.
- **Every literal is checked in three languages, against two witnesses**
  (2026-12-30). English, Nepali and Hindi are all checked — never one as a spot
  check for the others. Each literal is tested against the Sanskrit verse itself
  *and* against an outside public-domain translation (Besant 1922, Telang 1882,
  Arnold 1885 — never a copyrighted one), and the paraphrase is held to the same
  standard: a paraphrase may reword, it may not change the sense or contradict
  the literal it explains. Record each checked verse in
  `source/verifications.json` with the witnesses used; the health report prints
  the count. The two claims are counted separately — `sanskrit_read` for verses
  read against the Sanskrit in all three languages, `witnesses` for verses also
  compared with an outside translation — because reading the verse and checking
  a second translator are different proofs. `source/show_verse.py <ref> --rows` lays the whole record on one
  screen for the comparison.
- **No change to a verse is made before a public-domain source has been
  consulted** (2026-12-30). Reading the Sanskrit and deciding from it alone is
  how the 6.11 `चैलाजिनकुशोत्तरम्` blunder happened: the compound reads "cloth,
  skin, kuśa, one over the other", but Śaṅkara and Rāmānuja both say the real
  layering is the reverse (kuśa on the ground, then skin, then cloth on top).
  Before editing any verse, look up how at least one public-domain witness
  glosses that exact word, record it in `source/verifications.json`, and only
  then edit — printing the before/after tuple. A plausible reading of the
  Sanskrit is not evidence; a witness is.
- A literal may add connecting words to read naturally, but no word that shifts
  the meaning. Word rows must account for the literal — `source/
  audit_literal_coverage.py` measures the holes in all three languages, and its
  complement (row words the sentence never uses) is measured too. Holes are
  defects to work down, not a permanent condition.
- Every UI key and content map must be complete in en/ne/hi; never conceal a
  missing localization with English fallback.
- Before changing a disputed reading, search both archives for its verse number
  or phrase. Preserve owner-settled wording unless explicitly reopened.

## Build and verification

```bash
python3 build.py          # build plus all available checks
python3 build.py --fast   # build only; insufficient before delivery
python3 build.py --serve  # build, verify, then serve locally
```

A full run checks schema, 2,800 pādas, 2,100 paraphrase pairs, translations,
SEO/site health, study maps, Python tests and built-document Node tests. Browser
checks run only with Playwright/Chromium; explicitly report when skipped. Then
review `git status` and both source/generated diffs. For visual changes, inspect
desktop and 390 px, light/dark, and every affected language.

## Using project memory

- `README.md`: user-facing features, build and publishing.
- `HANDOFF.md`: *lean* current status (last 3 months) + roadmap only — <100KB. Older detailed evidence lives in `docs/archive/HANDOFF-*.md` yearly slices.
- `PROJECT.md`: rationale, editorial decisions, mistakes and history — keep <200KB.
  When it nears the ceiling, slice the batch notes to `docs/archive/` and leave
  the current month plus §1–§10; the October 2026 batches are already in
  `docs/archive/PROJECT-2026-10.md`, and `docs/archive/README.md` states the policy.
- `STUDY_MAPS.md`: approved thematic map.

At session start: check Git state/recent commits, run the full build, then read
only archive sections relevant to the task. Update this file only when a
**durable rule or architecture contract** changes. Update `HANDOFF.md` only
when status/roadmap actually changes; don't append detailed per-fix logs —
archive them to `docs/archive/` instead. If work is done, don't append —
archive.
