# NEXT: the loop in "How to explore" (written 2026-12-01, for the next session)

**Owner's brief, in his words:** *"add 'loop through the themes to understand what
the chapter is about and loop through the verses to remember what the verses
say' … so the user knows how to study"* — in the welcome page's **"How to
explore"** disclosure.

**Why it is right.** `guide_way` → `guide_chapter` → `guide_verse` teach *where
to go* (way → chapter → verse). Nothing at the front door teaches *how to
study*. This sentence is the method, and the disclosure is its only home.

**Predecessor:** PR #112 (`arena/f0e0be0d-bhagavad-gita`, commit `9d06a16`) put
the same instruction on the chapter's theme stage as `stage_loop`, under the
arrows. Read `PROJECT.md` → "2026-12-01 — the loop, said once" first.

---

## The hard constraint: the shell has ~410 characters left

Measured at `374,590` chars against the `375,000` cap (`index.html`, `clean`
tree at `6b30091`). Do not raise the cap.

| Option | Cost | Verdict |
|---|---|---|
| **A. Reuse `stage_loop` verbatim** as a line in the guide | **+~25 chars** (markup only; no key, no i18n change) | Preferred. Words already blessed, already in en/ne/hi, and the door then says exactly what the chapter says. |
| **B. Owner's fresher wording as a new key** `guide_loop` | **+341 chars** (115 en / 84 ne / 96 hi, plus JSON quoting) | Use only if the owner wants the plainer phrasing. Leaves ~69 chars. |

Whatever is chosen, the *next* feature after this needs a real trim, not a
shrug. State the measured number in HANDOFF/NEXT when done.

## The wording decision that matters more than placement

The owner's sentence says **remember what the verses *say***. The shipped
`stage_loop` says **remember *its verses***, which can be misread as
remembering *which* verses rather than their content. **The owner's phrasing is
the truer one**, so while touching this, align the stage to it rather than
shipping two different promises in one app:

- EN: `Loop through the themes to understand what the chapter is about; loop through the verses to remember what they say.`
- NE: `विषय-विषय गरी अध्याय के हो बुझ्नुहोस्, र श्लोक-श्लोक गरी श्लोक के भन्छन् सम्झनुहोस्।`
- HI: `विषय दर विषय जाकर अध्याय किस बारे है समझें, और श्लोक दर श्लोक जाकर श्लोक क्या कहते हैं याद रखें।`

Nepali must keep the house idiom **विषय-विषय गरी / श्लोक-श्लोक गरी** (as in
`learn_s2_d` and the shipped `stage_loop`), **not** Hindi's `दर-दर` chain — see
PROJECT.md 2026-12-01. Hindi keeps `दर दर`. Latin-free in both; never copy
ne ↔ hi.

**Do not use the word "storyline" here** (and do not add it to the stage). On
the front door it promises a story the loop does not tell; the loop delivers
the chapter's argument theme by theme. "Storyline" (कथासूत्र) is earned only in
Learn by heart (`learn_s1_d`, `opt_learn_d`), where the themes are walked in
order and recalled.

## Placement, in order of preference

1. **A labelled line inside the disclosure, under the `<ol>`** — e.g. a `<p
   class="guide-method">` after the list reading "The method: …" in en/ne/hi.
   It then reads as *instruction*, not as a fourth destination; the three `<li>`
   items stay the map. Devanagari-safe: no uppercase, no letter-spacing.
2. A fourth `<li>` — cheapest (+25 chars, no new markup), but it reads as
   another place to go and makes the list say two kinds of thing.
3. Tightening `guide_chapter` to carry it — costs the most wording, and that
   string is already long; do not unless 1 and 2 are rejected.

## Checklist (house rules that bind)

- [ ] `source/js/40-views.js` (~lines 122–127) — the only render site; no other
      file may grow a copy of the sentence.
- [ ] `source/i18n_ui.py` — option A adds **no key** (241 stays); option B adds
      `guide_loop` → **242** ×3, and `run_gita_app.js`'s `enKeys.length === 241`
      must move with a dated comment.
- [ ] `run_gita_app.js` — assert the sentence renders **inside the disclosure**
      (not the chapter stage), and that ne/hi are Latin-free and not copies
      (the existing parity loops already cover parity automatically).
- [ ] `tests/test_theme_stage_navigation.js` — unaffected unless `stage_loop`
      is reworded; if it is, its three language assertions quote the wording.
- [ ] `browser_checks.py` — the welcome guide is not currently covered at all;
      add at least: the disclosure opens, the line is visible at 390 px, the ne
      and hi values render with the Devanagari font, no horizontal overflow.
      Bump `EXPECTED_CHECKS` (409/400) and `TOTAL_BROWSER_CHECKS` together.
- [ ] Counts to sync if any text moved: assertions (`990`), browser checks
      (`409` / `400`), UI keys (`241`), shell chars — in `README.md`,
      `PROJECT.md` §0, `HANDOFF.md` §1/§3/§4/§6 + Last-updated stamp,
      `NEXT.md`, `build.py`. **Never print a count not measured this session.**
- [ ] `python3 build.py` ALL GREEN, artifact drift green after committing
      source + generated together; run the browser suite if a Chromium is
      reachable (`GITA_CHROMIUM_EXECUTABLE`), else say it was skipped.
- [ ] Visual proof at **390 px and 1440 px, light and dark, en/ne/hi**, with
      the disclosure **open**.
- [ ] Do not merge without the owner's explicit word.

## Cost check, to do FIRST

`python3 -c "print(375000-len(open('index.html',encoding='utf-8').read()))"`
If it is under ~60 and option B is chosen, shorten the Nepali/Hindi before
asking — do not spend the room silently.
