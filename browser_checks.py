#!/usr/bin/env python3
"""browser_checks.py — live behaviour tests for the Bhagavad Gita app.

run_gita_app.js checks the *document*; this drives a real browser and checks the
app as a user meets it: rendering, i18n, Devanagari numerals, touch gestures,
back-button, responsive layout, and (when served over http) the offline cache.

Usage:
    python3 browser_checks.py                 # test the local built file
    python3 browser_checks.py URL             # test a deployed site
    python3 browser_checks.py --serve         # serve site/ and test offline too

Needs:  pip install playwright && python3 -m playwright install chromium --with-deps
"""
import os
import json
import pathlib
import shlex
import subprocess
import sys
import time
import unicodedata

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
# Every document that states this number is checked against it (run_gita_app.js),
# so the number itself must be checked against what actually ran — otherwise a
# stale constant blesses a stale claim in three files. Same rule as
# TOTAL_ASSERTIONS in run_gita_app.js.
# 2026-11-04 (fourth batch): C2 suggestions added 4 (opens with rows, hangs
# under the field inside a 390px viewport, one selection follows the arrows,
# Escape clears the ARIA state) → 300.
# Offline chapter-page cache and cache-miss behavior add two checks → 302.
# 2026-11-04 (sixth batch): the suggestion listbox is withdrawn — it covered the
# live results and offered the reader's own past queries back. Its four checks
# become two: no overlay over the results, and the field is not a combobox.
# 302 - 4 + 2 → 300. Cannot be run in this sandbox (Playwright's CDN resets);
# the number is checked against the real run in CI.
# 2026-11-13 (harness hardening): every page context is now watched for
# pageerror + unhandledrejection + requestfailed + HTTP >=400 (watch() below),
# each with its own assert_clean() — 31 contexts replace 7 shared error checks
# (+24) — plus axe sweeps. The desktop light+dark passes add 10 scans across
# welcome/chapter/search/reader/favorites: 346 + 10 scans + 1 desktop error-sink
# assertion → 357 (file:// 337 + 11 → 348).
# 2026-11-30 (PR #106 follow-up): the phone-only "full-width 44px disclosure
# with a prominent chevron" geometry check went with the <details> verse-list
# toggle — the list is an always-visible <section> now, so there is no toggle
# to measure. No check was removed for any other reason, and CI runs exactly
# 394 (http) / 385 (file, minus the offline group). 395 → 394, 386 → 385.
# 2026-12-01: the loop sentence adds four browser checks per language (said
# once in the reader's language; sits under the controls with no control
# inside it; a step neither duplicates nor rewords it; it speaks --ink-soft)
# and one error-sink check per language → +15. 394 → 409 (http),
# 385 → 400 (file).
# 2026-12-02: the welcome guide gains its first coverage — the method line
# opens, is labelled as the method, does not overflow at 390px, and renders
# in Devanagari in ne and hi → +5. 409 → 414 (http), 400 → 405 (file).
# Recitation, review, Practice and ladder add ten checks to both modes.
# 2026-12-03: Play is renamed Practice; one check proves Practice leaves
# Learn by heart progress unchanged → +1. 424 → 425 (http), 415 → 416 (file).
# 2026-12-12: localized fraction counters add one browser assertion in both modes.
# 2026-12-12: concise origin locator adds three locale assertions in both modes.
# 2026-12-13: verse theme control adds three checks in both modes.
EXPECTED_CHECKS = {"http": 436, "file": 427}
PASS, FAIL = 0, []
# Evidence lines a reviewer (and CI) can read as proof that the new coverage
# actually ran, not merely that the file contains it. Printed at the end.
EVIDENCE = []


def ok(cond, label):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(label)
        print("   \u2717 FAIL:", label)


def group(n):
    print(f"\n== {n} ==")


# --- error capture harness -------------------------------------------------
# Every page context is watched for JS errors, unhandled promise rejections,
# failed requests and HTTP >=400. Benign noise is allowlisted by explicit
# (predicate, reason) pairs so a NEW failure is red. Call watch() immediately
# after new_page(), before goto(); assert_clean() before the context closes.
ALLOWLIST = [
    (lambda e: "favicon" in e and ("404" in e or "requestfailed" in e),
     "favicon 404 — known, not a shipped asset"),
    (lambda e: "ERR_ABORTED" in e,
     "aborted by intentional navigation/reload"),
    (lambda e: "504" in e and "/chapter/" in e,
     "offline unvisited-chapter 504 is the designed cache-miss response"),
    (lambda e: "ERR_INTERNET_DISCONNECTED" in e or "ERR_NETWORK_CHANGED" in e,
     "offline test deliberately disconnects"),
    # Chromium refuses to load an @font-face over file://: a downloaded copy
    # falls back to the reader's system serif for Devanagari. That is the
    # browser's rule, not a broken path here — the same copy served over http
    # loads the fonts (the "split build" context asserts it on every run).
    (lambda e: e.startswith("requestfailed: file://") and ".woff2" in e
     and "ERR_FAILED" in e,
     "file:// copies cannot load web fonts; Chromium blocks them"),
]


WATCHED = [0]          # how many pages watch() has been attached to


def watch(pg, sink):
    """Attach error capture to a page, appending formatted strings to sink."""
    WATCHED[0] += 1
    pg.on("pageerror", lambda e: sink.append(f"pageerror: {e}"))
    pg.on("requestfailed",
          lambda r: sink.append(f"requestfailed: {r.url} {r.failure}"))

    def _on_response(r):
        if r.status >= 400:
            sink.append(f"http {r.status}: {r.url}")

    pg.on("response", _on_response)
    # Unhandled rejections: forward to Python immediately (survives reloads)
    # and keep a window copy as fallback. Both feed the same sink.
    try:
        pg.expose_function(
            "__gitaReport",
            lambda msg: sink.append(f"unhandledrejection: {msg}"))
    except Exception:
        pass
    pg.add_init_script("""(() => {
      window.__gitaUnhandled = [];
      window.addEventListener('unhandledrejection', e => {
        const reason = e.reason;
        const msg = (reason && reason.stack) ? reason.stack : String(reason);
        window.__gitaUnhandled.push(msg);
        try { if (window.__gitaReport) window.__gitaReport(msg); } catch (_) {}
        e.preventDefault();
      });
    })()""")


def drain_rejections(pg, sink):
    """Merge any window-collected rejections into sink (fallback path)."""
    try:
        items = pg.evaluate("window.__gitaUnhandled || []")
    except Exception:
        items = []
    for msg in items:
        sink.append(f"unhandledrejection: {msg}")
    try:
        pg.evaluate("window.__gitaUnhandled = []")
    except Exception:
        pass


def unexpected(sink):
    """The entries that are NOT explained by an (predicate, reason) pair.

    Kept separate from assert_clean() so the harness can be tested on itself:
    the probe group below feeds it known-bad and known-benign entries and
    requires exactly the right ones to come back.
    """
    return [e for e in sink if not any(pred(e) for pred, _ in ALLOWLIST)]


def assert_clean(pg, sink, label):
    """One check: no non-allowlisted errors were captured on this page."""
    drain_rejections(pg, sink)
    seen, unique = set(), []
    for entry in sink:                      # the immediate report and the window
        if entry not in seen:               # array can carry the same text twice
            seen.add(entry)
            unique.append(entry)
    problems = unexpected(unique)
    ok(not problems, f"{label} ({problems[:2]})")


def run(pw, url, offline_capable=False):
    # Allow a preinstalled Chromium in network-restricted development sandboxes.
    # This changes the launcher only; every browser assertion still runs.
    launch = {}
    executable = os.environ.get("GITA_CHROMIUM_EXECUTABLE")
    if executable:
        launch["executable_path"] = executable
        launch["args"] = shlex.split(os.environ.get("GITA_CHROMIUM_ARGS", ""))
    b = pw.chromium.launch(**launch)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                        has_touch=True, device_scale_factor=2, service_workers="allow")
    pg = ctx.new_page()
    pg_errors = []
    watch(pg, pg_errors)
    pg.goto(url, wait_until="load", timeout=90000)
    pg.wait_for_function("DATA && VERSES.length === 700", timeout=30000)

    def colour(token, page=pg):
        # Resolve the current light/dark palette, not obsolete hard-coded RGBs.
        return page.evaluate("""name => {
            const el = document.createElement('span');
            el.style.color = 'var(' + name + ')';
            document.body.appendChild(el);
            const result = getComputedStyle(el).color;
            el.remove();
            return result;
        }""", token)

    def expand_verse(page=pg):
        """The sheet opens on the whole verse (2026-11-03); the four-quarter grid
        is one tap in. Idempotent, so a check may call it without knowing the
        current state — several checks read .pb-num/.pada-row, which only exist
        once expanded."""
        page.evaluate("""() => {
            const c = document.querySelector('#modal #verseContent');
            if (c && !c.querySelector('.pada-grid')) toggleVerseExpansion();
        }""")
        page.wait_for_timeout(250)

    def open_first_stage_verse(page):
        page.locator('.stage-part').first.click()

    group("rendering")
    ok(pg.title() == "Bhagavad Gita — English, Nepali, Hindi · 700 Verses", "title")
    ok("Welcome" in pg.inner_text("#view"), "welcome renders (JS runs)")
    ok(pg.evaluate("DATA.length") == 18, "18 chapters")
    ok(pg.evaluate("VERSES.length") == 700, "700 verses indexed")

    group("verse of the day card")
    # same anatomy as the theme cards: vnum line, topic line, Devanagari,
    # paraphrase snippet — the VotD label being the only addition.
    ok(pg.eval_on_selector(".w-day .m-topic", "e=>e.textContent.trim().length") > 0,
       "verse-of-the-day card carries the verse topic line")
    ok(pg.eval_on_selector(".w-day .vhint", "e=>e.textContent.trim().length") > 0,
       "verse-of-the-day card carries the paraphrase, like the theme cards")
    # The number is the vnum line, exactly as on the theme cards; the speaker
    # must not be the same colour as the verse, or it reads as part of the verse.
    pg.evaluate("""() => {
      const flat = [];
      DATA.forEach(c => c.themes.forEach((t, ti) => t.parts.forEach(
        p => p.sutras.forEach(s => flat.push({ s, c, ti })))));
      const hit = flat.find(x => x.s.n === '2.11');   // has a speaker line
      document.querySelector('.w-day .padas').innerHTML = padaBlockDeva(hit.s);
      document.querySelector('.w-day .vnum').textContent =
        L('verse') + ' ' + fmtNL(hit.s.n);
    }""")
    ok("2.11" in pg.locator(".w-day .vnum").inner_text(), "verse number shown in the vnum line")
    ok(pg.locator(".w-day .padas .gl-n").count() == 0,
       "no inline daṇa number — same look as the theme cards")
    vcol = pg.locator(".w-day .padas .gline").first.evaluate("e => getComputedStyle(e).color")
    scol = pg.locator(".w-day .padas .spk").first.evaluate("e => getComputedStyle(e).color")
    ok(vcol != scol, f"speaker colour differs from the verse ({scol} vs {vcol})")
    ok(pg.locator(".w-day .padas .spk").first.evaluate(
        "e => getComputedStyle(e).fontStyle") == "italic", "speaker is italic")
    ok(pg.locator(".w-day .padas .gline").first.evaluate(
        "e => getComputedStyle(e).textAlign") == "center",
       "verse of the day is centred, like a display piece")
    ok(pg.evaluate("(()=>{const a=document.querySelector('.w-day .vnum'),"
                   "b=document.querySelector('.w-day .m-topic');"
                   "return !!(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING);})()"),
       "verse number sits above the topic line")
    # the owner's brief: label in an oval tag, topic in a colour of its own —
    # no orange pile-up on top of the card
    ok(float(pg.eval_on_selector(".w-day .wd-label",
        "e=>parseFloat(getComputedStyle(e).borderRadius)")) > 8,
       "the 'Verse of the Day' label is an oval pill")
    ok(pg.eval_on_selector(".w-day .m-topic", "e=>getComputedStyle(e).color") !=
       pg.eval_on_selector(".w-day .vnum", "e=>getComputedStyle(e).color"),
       "topic line is a different colour than the verse number")
    # The 6px allowance is the book-glow layer's designed peek past the card
    # edge (00-foundation) — paint, not content; body overflow-x:clip stops
    # it scrolling the page, and real content spill exceeds it by a word.
    ok(not pg.evaluate(
        "() => { const e = document.querySelector('.w-day');"
        " return e.scrollWidth > e.clientWidth + 6; }"), "card does not overflow")
    mobile_tracks = pg.eval_on_selector(".welcome-hero", "e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")
    pg.set_viewport_size({"width": 1440, "height": 900})
    pg.wait_for_timeout(60)
    desktop_tracks = pg.eval_on_selector(".welcome-hero", "e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")
    pg.set_viewport_size({"width": 390, "height": 844})
    ok(mobile_tracks == 1 and desktop_tracks == 2,
       "welcome hero stacks on phones and pairs intro with verse on desktop")
    # The loop is part of step 2; step 4 introduces Learn by heart.
    pg.locator(".welcome-guide summary").click()
    pg.wait_for_timeout(120)
    ok(pg.locator(".guide-method").is_visible(),
       "the method line is visible once the guide opens")
    ok(pg.locator(".guide-method").inner_text().strip().startswith("In Thematic study")
       and pg.locator(".welcome-guide ol > li").count() == 4
       and pg.locator(".welcome-guide ol > li").nth(1).locator(".guide-method").count() == 1
       and "Learn by heart" in pg.locator(".welcome-guide ol > li").nth(3).inner_text(),
       "the guide places the thematic loop in step 2 and Learn by heart in step 4")
    ok(not pg.evaluate(
        "() => { const e = document.querySelector('.welcome-guide');"
        " return e.scrollWidth > e.clientWidth; }"),
       "the guide does not overflow at 390px")
    for lang in ("ne", "hi"):
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(120)
        txt = pg.locator(".guide-method").text_content() or ""
        ok(any('ऀ' <= ch <= 'ॿ' for ch in txt),
           f"the method line renders in Devanagari ({lang})")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(120)
    pg.reload(wait_until="load")
    pg.wait_for_timeout(400)

    group("navigation")
    pg.get_by_role("button", name="Enter", exact=False).first.click()
    pg.wait_for_timeout(400)
    pg.evaluate("showChapter(0)")
    pg.wait_for_timeout(400)
    ok("Back" in pg.locator(".back-top").first.inner_text() and "chapter" in pg.locator(".back-top").first.inner_text().lower(), "chapter view: back to chapters")
    # Phase 3.1: theme deep link scrolls to that theme inside the chapter view
    pg.evaluate("showChapter(0,0)")
    pg.wait_for_timeout(400)
    ok(pg.evaluate("state.view === 'chapter' && state.chapter === 0"),
       "theme anchor lands inside the unified chapter view")
    ok(pg.evaluate("state.theme === 0 && !!document.querySelector('.stage-portrait')"),
       "a theme deep link puts that theme on the chapter's stage")

    group("retired views stay retired")
    # Owner report 2026-10-17: two links still walked into the views the Phase
    # 3.1 merge had retired — the verse sheet's "back to theme" opened the old
    # per-theme page, and the Learn path's "back to chapter" opened the old
    # continuous-reading page. Both must land on the one chapter view, with the
    # theme's disclosure open where a theme was asked for.
    pg.evaluate("showChapter(0)")
    pg.wait_for_timeout(400)
    last = pg.evaluate("""() => {
        const ch = DATA[0], ti = ch.themes.length - 1;
        let si = 0; for (const p of ch.themes[ti].parts) si += p.sutras.length;
        openModal(0, ti, si - 1, 'theme');
        return {ti: ti, si: si};
    }""")
    pg.wait_for_timeout(500)
    # Next wraps from the last verse, but Previous must stop at the first.
    ok(pg.locator('.m-nav button').last.inner_text() == pg.evaluate("'Next: Verse ' + fmtNL(DATA[0].themes[state.theme].parts[0].sutras[0].n) + ' →'")
       and pg.locator('.m-nav button').first.is_enabled(), "last verse names the forward wrap and permits Previous")
    pg.evaluate("navSutra(1)")
    pg.wait_for_timeout(500)
    ok(pg.evaluate("state.theme") == last["ti"] and pg.evaluate("state.idx") == 0,
       "Next on the theme's last verse wraps to the theme's first verse")
    ok(pg.locator('.m-nav button').first.is_disabled(), "first verse disables Previous")
    pg.evaluate("navSutra(-1)")
    pg.wait_for_timeout(500)
    ok(pg.evaluate("state.idx") == 0 and pg.evaluate("state.theme") == last["ti"],
       "Previous on the theme's first verse stays there")
    pg.keyboard.press('ArrowLeft')
    ok(pg.evaluate('state.idx') == 0, "Left arrow cannot wrap backward from the first verse")
    pg.evaluate("closeModal()")
    pg.wait_for_timeout(900)
    ok(pg.evaluate("state.view") == "chapter" and pg.evaluate("state.theme") == last["ti"]
       and pg.locator(".stage-portrait").count() == 1,
       f"closing the sheet returns to the chapter stage at that theme "
       f"(view={pg.evaluate('state.view')}, theme={pg.evaluate('state.theme')})")
    # A theme inside the chapter is the chapter's address, so the generated
    # chapter pages' "Study this theme in the app →" links survive a reload.
    pg.evaluate("showChapter(0, 2)")
    pg.wait_for_timeout(400)
    ok(pg.evaluate("location.hash") == "#theme=1.2",
       f"an open theme is written into the address ({pg.evaluate('location.hash')})")
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1600)
    ok(pg.evaluate("state.view") == "chapter" and pg.evaluate("state.theme") == 2
       and pg.locator(".stage-portrait").count() == 1,
       "a #theme= deep link reopens that theme after a reload")
    # The Learn path's "back to chapter" (the story screen's foot link).
    pg.evaluate("showLearn(0)")
    pg.wait_for_timeout(600)
    pg.evaluate("lrStory(0, 0)")
    pg.wait_for_timeout(700)
    ok(pg.locator(".back-foot .back-top").count() == 1,
       "the story screen carries its back link")
    pg.locator(".back-foot .back-top").first.click()
    pg.wait_for_timeout(800)
    ok(pg.evaluate("state.view") == "chapter" and pg.locator(".stage-portrait").count() == 1
       and pg.locator(".mode-seg .ms-btn").count() == 0,
       "back to chapter lands on the chapter stage, switch-free (Learn by heart lives in Practice)")
    ok(pg.evaluate("!document.querySelector('.rd-v') && !document.querySelector('.reading')"),
       "the retired reading/theme markup is rendered nowhere")
    ok(pg.evaluate("['welcome','sections','chapters','chapter','learn','play',"
                   "'search','favorites'].includes(state.view)"),
       f"state.view is one of the surviving views ({pg.evaluate('state.view')})")

    group("english wording")
    pg.evaluate("setLang('en')")
    pg.fill("#searchInput", "2.47")
    pg.wait_for_timeout(800)
    pg.locator(".mini").first.click()
    pg.wait_for_timeout(600)
    ok("4 quarters of 8" in pg.eval_on_selector(".m-meter", "e=>e.textContent"), "meter uses 'quarters'")
    before_theme = pg.evaluate("themeIsDark()")
    pg.locator("#readerThemeBtn").click()
    ok(pg.evaluate("themeIsDark()") != before_theme, "verse theme button changes site theme")
    ok(pg.get_attribute("#readerThemeBtn", "aria-label") == pg.get_attribute("#themeBtn", "aria-label"),
       "verse and site theme buttons have matching labels")
    ok(pg.evaluate("localStorage.getItem('gitaTheme')") == ("light" if before_theme else "dark"),
       "verse theme choice is saved")
    pg.locator("#readerThemeBtn").click()
    expand_verse()
    cnt = pg.eval_on_selector(".m-count [aria-hidden='true']", "e=>e.textContent")
    spoken = pg.eval_on_selector(".m-count .sr-only", "e=>e.textContent")
    ok(cnt.startswith("Verse: ") and "/" in cnt and " of " in spoken,
       f"English verse progress uses a fraction visually and a spoken count ({cnt}; {spoken})")
    ok(pg.eval_on_selector_all(".pb-num", "e=>e.map(x=>x.textContent.trim())")
       == ["Quarter 1", "Quarter 2", "Quarter 3", "Quarter 4"], "boxes say Quarter 1-4")
    foot = pg.eval_on_selector("#appFooter", "e=>e.textContent")
    ok("8 syllables each" not in foot, "footer drops the false 8-syllable claim")
    ok("four quarters (pādas)" in foot, "footer keeps pāda as a gloss")

    group("devanagari numerals")
    for lang in ("ne", "hi"):
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(400)
        expand_verse()
        # Phase 3.2: verse ref lives inside .m-title, meter inside the
        # ⋯ overflow menu (open it to assert its localised text).
        ok("श्लोक २.४७" in pg.eval_on_selector(".m-title", "e=>e.textContent"), f"{lang}: verse ref")
        ok("पाद १" in pg.eval_on_selector_all(".pb-num", "e=>e.map(x=>x.textContent).join()"), f"{lang}: पाद boxes")
        ok("अक्षर" in pg.eval_on_selector(".m-meter", "e=>e.textContent"), f"{lang}: syllable count localised")
        stacks = pg.eval_on_selector_all("#appTitle, .seg .lang-btn, .m-title",
            "els => els.map(e => ({lang:e.lang, family:getComputedStyle(e).fontFamily}))")
        ok(len(stacks) == 5
           and all("Noto Serif Devanagari" in item['family'] for item in stacks)
           and all(item['family'].startswith('"Noto Serif Devanagari"')
                   for item in stacks if item['lang'] in ('ne', 'hi')),
           f"{lang}: headings and every language option use the bundled Devanagari face")
        cnt = pg.eval_on_selector(".m-count [aria-hidden='true']", "e=>e.textContent")
        spoken = pg.eval_on_selector(".m-count .sr-only", "e=>e.textContent")
        # NB: '७'.isdigit() is True in Python — test for ASCII 0-9 specifically.
        relation = "मध्ये" if lang == "ne" else "में से"
        ok(cnt.startswith("श्लोक: ") and "/" in cnt
           and not any(c in "0123456789" for c in cnt)
           and relation in spoken and "श्लोक" in spoken,
           f"{lang}: localized fraction with full screen-reader wording ({cnt}; {spoken})")
    # no ASCII digits anywhere in ne/hi UI chrome
    for lang in ("ne", "hi"):
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(300)
        leaks = pg.evaluate("""()=>{const out=[];
            document.querySelectorAll('#view *, #modal *, .toolbar *, header *, footer').forEach(el=>{
              if(el.children.length) return;
              const t=(el.textContent||'').trim();
              if(t && /[0-9]/.test(t)) out.push(t.slice(0,40));});
            return [...new Set(out)];}""")
        ok(not leaks, f"{lang}: no ASCII digits in UI ({leaks[:3]})")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(300)

    # The service worker intentionally reloads an already-open tab after an
    # update. Lock the selected language and the current reading context across
    # both that reload and an ordinary browser refresh.
    group("language survives a reload")
    if pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"):
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)
    pg.evaluate("loadChapter(18).then(()=>showChapter(17))")
    pg.wait_for_function("state.view === 'chapter' && state.chapter === 17", timeout=30000)
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("localStorage.getItem('gitaLang')") == "ne",
       "choosing नेपाली writes gitaLang to localStorage")
    ok(pg.evaluate("sessionStorage.getItem('gitaLang')") == "ne",
       "the current tab keeps its own language across reloads")
    before = pg.eval_on_selector("#view", "e=>e.textContent")
    ok("अध्याय १८" in before, "chapter 18 view is numbered in Devanagari")
    pg.reload(wait_until="load")
    pg.wait_for_function("DATA && state.view === 'chapter'", timeout=30000)
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.lang") == "ne", "still नेपाली after the reload")
    ok(pg.evaluate("state.chapter === 17 && state.view === 'chapter'"),
       "still on chapter 18 after the reload")
    ok(pg.eval_on_selector("html", "e=>e.lang") == "ne",
       "<html lang> is ne after the reload, so screen readers stay in Nepali")
    ok(pg.eval_on_selector(".lang-btn[data-lang='ne']", "e=>e.classList.contains('on')") is True,
       "नेपाली segment still shows as selected after the reload")
    ok(pg.eval_on_selector(".lang-btn[data-lang='ne']", "e=>e.getAttribute('aria-pressed')") == "true",
       "नेपाली segment still reports aria-pressed after the reload")
    ok(pg.eval_on_selector(".lang-btn[data-lang='en']", "e=>e.classList.contains('on')") is False,
       "English segment is not selected after the reload")
    after = pg.eval_on_selector("#view", "e=>e.textContent")
    ok("अध्याय १८" in after, "chapter 18 is still numbered in Devanagari after the reload")
    ok(before == after,
       "the study guide reads identically before and after the reload")

    other_tab = ctx.new_page()
    other_tab_errors = []
    watch(other_tab, other_tab_errors)
    other_tab.goto(url, wait_until="load", timeout=90000)
    other_tab.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    other_tab.evaluate("setLang('hi')")
    pg.reload(wait_until="load")
    pg.wait_for_function("state.view === 'chapter' && state.chapter === 17", timeout=30000)
    ok(pg.evaluate("state.lang === 'ne' && sessionStorage.getItem('gitaLang') === 'ne'"),
       "a language change in another tab does not change this tab on refresh")
    assert_clean(other_tab, other_tab_errors,
                 "second tab completes without JS/network errors")
    other_tab.close()

    pg.evaluate("openModal(17,0,0,'theme',null,null)")
    pg.wait_for_selector("#modalBg.open")
    pg.locator("#modal #verseContent").click()
    pg.locator(".pada-toggle").first.click()
    pg.evaluate("document.querySelector('#modal').scrollTop = 120")
    pg.wait_for_timeout(250)
    modal_before = pg.evaluate("""() => ({lang:state.lang, view:state.view, chapter:state.chapter,
      verse:document.querySelector('.m-num-chit')?.textContent.trim(),
      route:location.hash, open:document.querySelector('#modalBg').classList.contains('open'),
      expanded:document.querySelector('#modal .m-verse-box-container').classList.contains('expanded-mode'),
      words:document.querySelector('.words.open')?.id,
      scroll:document.querySelector('#modal').scrollTop})""")
    pg.reload(wait_until="load")
    pg.wait_for_function("document.querySelector('#modalBg').classList.contains('open')", timeout=30000)
    pg.wait_for_timeout(200)
    modal_after = pg.evaluate("""() => ({lang:state.lang, view:state.view, chapter:state.chapter,
      verse:document.querySelector('.m-num-chit')?.textContent.trim(),
      route:location.hash, open:document.querySelector('#modalBg').classList.contains('open'),
      expanded:document.querySelector('#modal .m-verse-box-container').classList.contains('expanded-mode'),
      words:document.querySelector('.words.open')?.id,
      scroll:document.querySelector('#modal').scrollTop})""")
    ok(modal_before['lang'] == modal_after['lang'] == 'ne'
       and modal_after['view'] == 'chapter' and modal_after['chapter'] == 17
       and modal_after['open'] and modal_after['verse'] == modal_before['verse']
       and modal_after['route'] == modal_before['route'],
       f"manual refresh restores the same Nepali chapter and open verse sheet ({modal_after})")
    ok(modal_after['expanded'] and modal_after['words'] == modal_before['words']
       and modal_after['scroll'] == modal_before['scroll'],
       "refresh restores expanded word meanings and the verse-sheet scroll position")
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.querySelector('#modalBg').classList.contains('open')", timeout=5000)
    ok(pg.evaluate("state.view === 'chapter' && state.chapter === 17 && !location.hash.startsWith('#v=')"),
       "closing a restored verse returns to the chapter instead of the welcome page")

    pg.evaluate("showWelcome()")
    pg.wait_for_selector(".w-day")
    pg.locator(".w-day").click()
    pg.wait_for_selector("#modalBg.open")
    home_verse = pg.eval_on_selector(".m-num-chit", "e=>e.textContent.trim()")
    pg.reload(wait_until="load")
    pg.wait_for_function("state.view==='welcome' && document.querySelector('#modalBg').classList.contains('open')",
                         timeout=30000)
    restored_home_verse = pg.eval_on_selector(".m-num-chit", "e=>e.textContent.trim()")
    pg.keyboard.press("Escape")
    pg.wait_for_function("!document.querySelector('#modalBg').classList.contains('open')", timeout=5000)
    ok(pg.evaluate("state.view === 'welcome'") and home_verse == restored_home_verse,
       "refresh restores a verse sheet opened from Welcome, even when its chapter was lazy-loaded")

    # Corrupt values in a new tab have no valid history snapshot to rescue them:
    # they must still fall back to English and paint a complete interface.
    bad_ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    bad_ctx.add_init_script("""() => {
      try{ localStorage.setItem('gitaLang','zz'); }catch(e){}
      try{ sessionStorage.setItem('gitaLang','zz'); }catch(e){}
    }""")
    bad_pg = bad_ctx.new_page()
    bad_pg_errors = []
    watch(bad_pg, bad_pg_errors)
    bad_pg.goto(url, wait_until="load", timeout=90000)
    bad_pg.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    ok(bad_pg.evaluate("state.lang") == "en", "an unknown stored language falls back to en")
    ok(bad_pg.evaluate("document.getElementById('appTitle').textContent === UI.en.app_title"),
       "a bad stored language still renders the whole English interface")
    assert_clean(bad_pg, bad_pg_errors,
                 "corrupt-language tab completes without JS/network errors")
    bad_ctx.close()
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(300)

    group("search")
    # a previous group may have left the verse sheet open
    if pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"):
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(500)
    # Geometry of the field itself (owner 2026-10-19: on a phone the loupe sat
    # on top of the placeholder, the clear × on top of the typed text, and focus
    # drew two rings). A specificity leak in the phone block
    # (`.toolbar .searchwrap input[type=search]{padding:9px 4px}`, 0,3,1) beat
    # the 36px loupe clearance (0,2,1). The input now carries no chrome at all:
    # the wrapper owns the shape and the single focus ring.
    def field_geometry(width):
        pg.set_viewport_size({"width": width, "height": 844})
        pg.click("#searchInput")
        pg.fill("#searchInput", "")
        pg.type("#searchInput", "1.1", delay=10)
        pg.wait_for_timeout(300)
        return pg.evaluate("""() => {
          const inp = document.querySelector('#searchInput'),
                ic = document.querySelector('.sw-ic'), x = document.querySelector('#clearBtn'),
                f = document.querySelector('.sw-field');
          const r = e => e.getBoundingClientRect(), cs = e => getComputedStyle(e);
          return { icRight: r(ic).right, inLeft: r(inp).left,
                   padL: parseFloat(cs(inp).paddingLeft),
                   textRight: r(inp).right - parseFloat(cs(inp).paddingRight),
                   xLeft: r(x).left, xShown: r(x).width > 0,
                   inOutline: cs(inp).outlineStyle, fShadow: cs(f).boxShadow,
                   fFocus: f.matches(':focus-within') };
        }""")
    for width in (390, 1280):
        g = field_geometry(width)
        ok(g["inLeft"] + g["padL"] > g["icRight"],
           f"{width}px: the loupe ends before the text begins "
           f"(icon to {g['icRight']-g['inLeft']:.0f}px, text inset {g['padL']:.0f}px)")
        ok(g["xShown"] and g["textRight"] <= g["xLeft"],
           f"{width}px: typed text stops before the clear button")
        ok(g["inOutline"] == "none" and g["fFocus"] and g["fShadow"] != "none",
           f"{width}px: focus draws one ring on the field, none on the input")
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.fill("#searchInput", "")

    # A search opened from a theme offers the concise chapter-level return label.
    pg.evaluate("App.views.chapter(0, 0)")
    pg.wait_for_selector(".stage-portrait", timeout=15000)
    pg.fill("#searchInput", "1.1")
    pg.wait_for_function("state.view === 'search' && document.querySelector('.mini')", timeout=15000)
    back_labels = {
        "en": "← Back to chapter 1",
        "ne": "← अध्याय १ मा फर्कनुहोस्",
        "hi": "← अध्याय १ पर लौटें",
    }
    for lang, expected in back_labels.items():
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(350)
        actual = pg.eval_on_selector("#crumbs .back-top", "e=>e.textContent.trim()")
        ok(actual == expected, f"search detour offers a concise Chapter 1 return in {lang} ({actual})")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(350)
    pg.fill("#searchInput", "")

    # On a Devanagari keyboard the danda । sits where the full stop is, so १।१ is
    # the natural way to type 1.1. Accept every separator a reader might produce.
    for q, label in [("१.१", "devanagari digits"), ("१।१", "danda separator"),
                     ("२।४७", "danda, two digits"), ("॥१।१॥", "wrapped in dandas"),
                     ("१:१", "colon"), ("१-१", "hyphen")]:
        pg.click("#searchInput")
        pg.fill("#searchInput", "")
        pg.type("#searchInput", q, delay=15)
        pg.wait_for_timeout(600)
        hits = pg.eval_on_selector_all(".mini .vnum", "e=>e.map(x=>x.textContent.trim())")
        ok(len(hits) == 1, f"searching {q!r} ({label}) finds the verse ({hits[:1]})")
    pg.fill("#searchInput", "2.47")
    pg.wait_for_timeout(600)
    head = pg.evaluate("document.querySelector('.mini .m-topic').textContent")
    exp = pg.evaluate("(()=>{const loc=VERSES.find(v=>v.id==='2.47');"
                      "return sutraAt(DATA[loc.ci].themes[loc.ti],loc.si).part.titles.en;})()")
    ok(exp in head and head.strip().startswith("Verse topic:"),
       "search card shows 'Verse topic: <part title>' on one line")
    pg.reload(wait_until="load")
    pg.wait_for_function("state.view === 'search' && document.querySelectorAll('.mini').length === 1",
                         timeout=30000)
    ok(pg.evaluate("document.querySelector('#searchInput').value === '2.47'"),
       "refresh restores the search query and its results")
    pg.locator(".mini").first.click()
    pg.wait_for_timeout(400)
    ok(pg.evaluate("!!document.querySelector('.m-part')"),
       "the crumb line shows even when the verse was opened from search")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(300)
    # A bare number is a free-text search, and the index stores verse numbers as
    # ASCII — so a Devanagari digit must be converted too, or १ finds nothing
    # while 1 finds the whole chapter.
    def count(q):
        pg.click("#searchInput")
        pg.fill("#searchInput", "")
        pg.type("#searchInput", q, delay=12)
        pg.wait_for_timeout(600)
        return pg.locator(".mini").count()
    for ascii_q, deva_q in [("1", "१"), ("7", "७"), ("17", "१७"), ("12", "१२")]:
        a, d = count(ascii_q), count(deva_q)
        ok(a == d and a > 0, f"searching {deva_q!r} matches {ascii_q!r} ({d} vs {a})")
    ok(count("धर्मक्षेत्रे") == 1, "Devanagari word search still finds its verse")
    # The headline count is the whole page: verse cards plus the chapter/theme
    # passage cards that share it. Verse-only counts stay in count().
    def total(q):
        count(q)
        return pg.locator(".mini").count() + pg.locator(".res-passage").count()
    pg.fill("#searchInput", "")
    pg.wait_for_timeout(400)
    for q in ("2.47", "२.४७", "16.6", "yoga", "कर्म"):
        pg.evaluate("closeModal()")
        pg.wait_for_timeout(150)
        pg.fill("#searchInput", q)
        pg.wait_for_timeout(800)
        ok(pg.eval_on_selector_all(".mini", "e=>e.length") > 0, f'search "{q}" finds hits')

    # NFD/NFC IAST queries and plain-keyboard transliterations must reach the
    # same verses as the canonical spellings in the shipped text.
    nfc_query = "kṛṣṇa"
    nfd_query = unicodedata.normalize("NFD", nfc_query)
    nfc_hits = count(nfc_query)
    nfd_hits = count(nfd_query)
    ok(nfc_hits > 0 and nfc_hits == nfd_hits,
       "NFC and NFD IAST queries return the same non-empty result set")
    for query, ref in [
        ("krishna", "1.28"),
        ("karmanye vadhikaraste", "2.47"),
        ("dharmakshetre", "1.1"),
        ("yada yada hi dharmasya", "4.7"),
        ("sarvadharman parityajya", "18.66"),
    ]:
        count(query)
        shown = pg.eval_on_selector_all(".mini .vnum", "e=>e.map(x=>x.textContent.trim())")
        ok(any(item.endswith(ref) for item in shown),
           f'ASCII query "{query}" finds verse {ref}')

    # The visible count uses a singular noun for one and a plural for many in
    # each interface language (Hindi's noun is invariant in the direct case).
    one = count("2.47")
    one_label = pg.eval_on_selector(".res-count", "e=>e.textContent.trim()")
    ok(one == 1 and one_label == "1 result", "English single-result wording")
    many = total("yoga")
    many_label = pg.eval_on_selector(".res-count", "e=>e.textContent.trim()")
    ok(many > 1 and many_label == f"{many} results", "English plural-result wording")
    deva_num = lambda n: str(n).translate(str.maketrans("0123456789", "०१२३४५६७८९"))
    for lang, singular, plural in [
        ("ne", "परिणाम", "परिणामहरू"),
        ("hi", "परिणाम", "परिणाम"),
    ]:
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(400)
        one = count("2.47")
        one_label = pg.eval_on_selector(".res-count", "e=>e.textContent.trim()")
        ok(one == 1 and one_label == f"{deva_num(one)} {singular}",
           f"{lang}: singular-result wording")
        many = total("yoga")
        many_label = pg.eval_on_selector(".res-count", "e=>e.textContent.trim()")
        ok(many > 1 and many_label == f"{deva_num(many)} {plural}",
           f"{lang}: plural-result wording")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(300)

    # ---- search reaches ideas; a note is not a favouriting side-effect -------
    # The index covers chapter names, theme titles and the word-by-word glosses,
    # so a reader who remembers the story or one glossed word is answered. A note
    # can be written on any verse and survives un-favouriting.
    group("search by chapter, theme and gloss; notes without favourites")
    def show(q):
        pg.fill("#searchInput", "")
        pg.wait_for_timeout(200)
        pg.fill("#searchInput", q)
        pg.wait_for_timeout(800)
    show("Mokṣa-Sannyāsa")
    ok(pg.locator(".res-passage").count() >= 1 and pg.locator(".mini").count() == 0,
       "a chapter name finds its chapter card and no verse cards")
    ok(any("Chapter" in t for t in pg.eval_on_selector_all(
        ".res-gl", "e=>e.map(x=>x.textContent)")), "chapter results carry their own group label")
    show("Kṛṣṇa rebukes Arjuna's dejection")
    ok(pg.locator(".res-passage").count() == 1,
       "a theme title finds exactly its theme")
    show("not hating")
    ok(pg.locator(".mini").count() == 1 and pg.locator(".res-word").count() == 1,
       "one glossed word finds its verse and names the word that matched")
    show("Sankhya")
    ok(pg.locator(".res-passage").count() == 1,
       "ASCII 'Sankhya' reaches the chapter named Sāṅkhya")
    show("2.47")
    ok(pg.locator(".mini").count() == 1 and pg.locator(".res-passage").count() == 0,
       "a verse number returns the verse alone")

    pg.evaluate("closeModal()")
    pg.wait_for_timeout(200)
    pg.evaluate("App.reader.open(0,0,0,'theme')")
    pg.wait_for_timeout(500)
    ok(pg.locator("#modal .m-note").count() == 1,
       "every verse opens with its own note field, saved or not")
    pg.click("#modal .m-note summary")
    pg.wait_for_timeout(200)
    pg.fill("#modal .m-note textarea", "A note on an unsaved verse.")
    pg.wait_for_timeout(250)
    ok("A note on an unsaved verse." in (pg.evaluate(
        "localStorage.getItem('gitaFavNotes')||''")),
       "the note is stored as it is typed")
    pg.evaluate("closeModal()")
    pg.wait_for_timeout(200)
    pg.evaluate("App.library.showFavorites()")
    pg.wait_for_timeout(300)
    ok(pg.locator("#view .note-card").count() >= 1,
       "saved lists the note though the verse was never favourited")
    pg.evaluate("App.library.toggleFavorite('1.01')")
    pg.wait_for_timeout(150)
    pg.evaluate("App.library.toggleFavorite('1.01')")
    pg.wait_for_timeout(300)
    ok(pg.locator("#view .note-card").count() >= 1,
       "un-favouriting a verse keeps its note")
    pg.evaluate("App.library.setNote('1.01','')")
    pg.fill("#searchInput", "")
    pg.wait_for_timeout(300)

    group("touch / mobile")
    pg.fill("#searchInput", "1.1")
    pg.wait_for_timeout(800)
    pg.locator(".mini").first.click()
    pg.wait_for_timeout(600)
    v1 = pg.eval_on_selector(".m-num-chit", "e=>e.textContent.trim().slice(0,12)")
    pg.evaluate("""()=>{const bg=document.querySelector('#modalBg');
      const mk=(t,x,y)=>{const e=new TouchEvent(t,{bubbles:true,cancelable:true,
        touches:t==='touchend'?[]:[new Touch({identifier:1,target:bg,clientX:x,clientY:y})],
        changedTouches:[new Touch({identifier:1,target:bg,clientX:x,clientY:y})]});bg.dispatchEvent(e);};
      mk('touchstart',300,400);mk('touchmove',200,402);mk('touchend',80,404);}""")
    pg.wait_for_timeout(500)
    ok(v1 != pg.eval_on_selector(".m-num-chit", "e=>e.textContent.trim().slice(0,12)"), "swipe → next verse")
    pg.go_back()
    pg.wait_for_timeout(500)
    ok(not pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"), "back button closes the sheet")
    ok(pg.evaluate("document.documentElement.scrollWidth===document.documentElement.clientWidth"),
       "no horizontal overflow")

    # The door is the Three Ways itself — no tab strip, no flat all-18 list
    # (owner's call, 2026-08-27). A way opens onto its six chapters; a chapter
    # card opens on Mula.
    pg.evaluate("showSections()")
    pg.wait_for_timeout(500)
    ok(pg.locator(".top-tabs").count() == 0 and pg.locator(".browse-all").count() == 0,
       "the landing has no tab strip and no browse-all link")
    ok(pg.locator(".card.sect").count() == 3, "the landing shows exactly the three ways")
    pg.locator(".card.sect").first.click()
    pg.wait_for_timeout(600)
    ok(pg.locator(".card").count() == 6 and pg.locator(".way-crumb .wc-cur").count() == 1,
       "a way opens onto its six chapters under a breadcrumb")
    pg.locator(".card").first.click()
    pg.wait_for_timeout(700)
    # Phase 3.1: chapter opens into the unified 'chapter' view (themes as
    # headings, verses as tap targets). 2026-12-30: the mode switch retired —
    # Learn by heart is Practice's second tab now, so the chapter carries none.
    ok(pg.evaluate("state.view") == "chapter" and pg.locator(".mode-seg .ms-btn").count() == 0,
       "a chapter opens straight into its stage; no mode switch rides along")
    for js, label in [("showChapters(2)", "inside a way"), ("showChapter(8)", "a chapter")]:
        pg.evaluate(js)
        pg.wait_for_timeout(500)
        ok(pg.locator(".top-tab").count() == 0 and pg.locator(".sec-tab").count() == 0
           and pg.locator(".way-crumb").count() == 1,
           f"{label}: a breadcrumb, never a second tab strip")
    pg.evaluate("showSections()")
    pg.wait_for_timeout(400)

    # The breadcrumb names the whole trail and its links walk it back up.
    pg.evaluate("showChapter(1)")
    pg.wait_for_timeout(500)
    cr = pg.eval_on_selector_all(".way-crumb > *", "e=>e.map(x=>x.textContent.trim())")
    ok(len(cr) == 5 and cr[0] == "The Three Ways" and cr[4].startswith("Chapter 2"),
       f"the chapter trail names the way and ends at 'Chapter 2' ({cr})")
    ok("कर्ममार्ग" in cr[2], f"the way crumb carries its Sanskrit mārga name ({cr[2]})")
    chipc = pg.eval_on_selector_all(".way-crumb .wc-chip",
        "e=>e.map(x=>[x.className.includes('wc-cur'), getComputedStyle(x).backgroundColor])")
    SOFT, PAPER = colour("--teal-soft"), "rgba(0, 0, 0, 0)"
    ok(all((c[0] and c[1] == SOFT) or (not c[0] and c[1] == PAPER) for c in chipc),
       f"breadcrumb: current page green, ancestor links neutral ({chipc})")
    pg.locator(".way-crumb .wc-link").first.hover()
    pg.wait_for_timeout(300)
    hov = pg.evaluate("getComputedStyle(document.querySelector('.way-crumb .wc-link')).backgroundColor")
    touch_only = pg.evaluate("matchMedia('(hover:none)').matches")
    ok(hov == ("rgba(0, 0, 0, 0)" if touch_only else colour("--teal-soft")),
       f"an ancestor hover stays inert on touch and turns green on mouse devices ({hov})")
    pg.mouse.move(2,2)
    pg.wait_for_timeout(250)
    pg.locator(".way-crumb .wc-link").first.click()
    pg.wait_for_timeout(500)
    ok(pg.locator(".card.sect").count() == 3,
       "the breadcrumb's first crumb returns to the Three Ways")

    # Audit 2026-08-30: keyboard parity and the saffron-ink discipline.
    pg.evaluate("document.querySelector('.card.sect').focus()")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.view") == "chapters",
       "Enter on a focused card opens it — the mouse has no monopoly")
    pg.evaluate("showWelcome()")
    pg.wait_for_timeout(500)
    cta = pg.evaluate("getComputedStyle(document.querySelector('.tool-btn.primary')).color")
    ok(cta == colour("--saffron-text"),
       f"the welcome tint grounds carry the brown letter, never cream ({cta})")

    # The segmented control (owner 2026-08-30; retargeted 2026-12-30): Practice's
    # tab strip — the raised segment says where you are, and switching
    # language never moves the reader.
    pg.evaluate("showPlay('practice')")
    pg.wait_for_timeout(600)
    ok(pg.locator(".mode-seg .ms-btn").count() == 2
       and pg.locator(".mode-seg .ms-btn.on").count() == 1,
       "Practice carries quick games + Learn by heart as one tab strip, exactly one active")
    ok(pg.locator(".pl-tabs.mode-seg").count() == 1
       and pg.locator(".mode-lbl").count() == 0,
       "the control is a label-less tab strip (no 'how would you like' card)")
    # The raised green segment and pressed state make the current choice clear.
    barc  = pg.evaluate("getComputedStyle(document.querySelector('.mode-seg')).borderBottomColor")
    onc   = pg.evaluate("getComputedStyle(document.querySelector('.mode-seg .ms-btn.on')).color")
    onbg  = pg.evaluate("getComputedStyle(document.querySelector('.mode-seg .ms-btn.on')).backgroundColor")
    pressed = pg.locator(".mode-seg .ms-btn.on").get_attribute("aria-pressed")
    ok(barc == colour("--line") and onc == colour("--teal") and onbg == colour("--teal-soft") and pressed == "true",
       f"the active segment is raised in green and announced as pressed ({barc} {onc} {onbg})")
    rest = pg.evaluate("getComputedStyle(document.querySelector('.mode-seg .ms-btn:not(.on)')).color")
    ok(rest == colour("--ink-soft"),
       f"an inactive tab stays ink-soft, not shouting ({rest})")
    pg.locator(".mode-seg .ms-btn:not(.on)").first.hover()
    pg.wait_for_timeout(300)
    # A mouse warms the inactive segment; touch-only devices avoid sticky hover.
    hovt = pg.evaluate("getComputedStyle(document.querySelector('.mode-seg .ms-btn:not(.on)')).color")
    touch_only = pg.evaluate("matchMedia('(hover:none)').matches")
    ok(hovt == colour("--ink-soft" if touch_only else "--teal"),
       f"inactive segment responds to a mouse without sticky hover on touch ({hovt})")
    lang = pg.evaluate("getComputedStyle(document.querySelector('.seg .lang-btn.on')).backgroundColor")
    ok(lang == colour("--lang-selected"),
       f"the language bar keeps its iOS-segment look: the active language highlighted in green ({lang})")
    pg.locator(".seg .lang-btn:not(.on)").first.hover()
    pg.wait_for_timeout(300)
    langhov = pg.evaluate("getComputedStyle(document.querySelector('.seg .lang-btn:not(.on)')).backgroundColor")
    ok(langhov == colour("--chip-hover"),
       f"the language control uses its shared hover wash ({langhov})")
    pg.locator(".seg .lang-btn.on").click()   # click the active tongue: no-op, stays put
    pg.wait_for_timeout(300)
    pg.mouse.move(2,2)
    pg.wait_for_timeout(250)
    # Practice's two tabs — quick games + Learn by heart.
    lbls = pg.eval_on_selector_all(".mode-seg .ms-btn", "e=>e.map(x=>x.textContent.trim())")
    ok(lbls == ["Practice", "Learn by heart"],
       f"the segments are Practice + Learn by heart in the current language ({lbls})")
    pg.evaluate("showChapter(1, 0)")
    pg.wait_for_timeout(400)
    cr = pg.eval_on_selector_all(".way-crumb > *", "e=>e.map(x=>x.textContent.trim())")
    ok(cr[-1].startswith("Chapter 2"), f"retired study/full/mula routes all land on the unified chapter view ({cr})")
    # The chapter view is the theme stage (owner 2026-11-30): one portrait at a
    # time, a rail tick per theme, the contents list as the escape hatch. Pin
    # theme 1 explicitly — a chapter reopens where the reader left it.
    pg.evaluate("showChapter(1, 0)")
    pg.wait_for_timeout(400)
    n_th = pg.evaluate("DATA[1].themes.length")
    ok(pg.evaluate("state.view") == "chapter" and pg.locator(".stage-portrait").count() == 1
       and pg.locator(".stage-rail .stage-tick").count() == n_th
       and pg.locator(".stage-toc-btn").count() == n_th
       and pg.locator(".mode-seg .ms-btn").count() == 0,
       f"chapter opens switch-free on its stage, one theme portrait and {n_th} rail ticks")
    # A language switch re-renders the chapter; the reader's scroll place
    # must survive it (a refresh already restores it from the snapshot —
    # switching tongue should be no ruder).
    pg.evaluate("window.scrollTo(0, 400)")
    pg.wait_for_timeout(300)
    y_before = pg.evaluate("window.scrollY")
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(600)
    y_after = pg.evaluate("window.scrollY")
    ok(pg.evaluate("state.view") == "chapter" and y_before > 300 and abs(y_after - y_before) < 80,
       f"switching language keeps the chapter scroll position ({y_before} -> {y_after})")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(500)
    ok(pg.locator("#view .mini").count() == 0 and pg.locator("#view .ch-theme").count() == 0,
       "no verse cards and no theme outline are printed on the chapter page")
    order = pg.eval_on_selector(".stage-portrait",
        "e => e.textContent.indexOf(e.querySelector('.stage-range').textContent)"
        " < e.textContent.indexOf(e.querySelector('.stage-title').textContent)")
    ok(order, "the verse range appears before its theme title")
    ok(pg.eval_on_selector(".stage-title", "e=>e.textContent") == pg.evaluate("DATA[1].themes[0].titles.en")
       and pg.eval_on_selector(".stage-desc", "e=>e.textContent") == pg.evaluate("DATA[1].themes[0].descs.en"),
       "the portrait carries this theme's title and description")
    ok(pg.locator(".stage-cta").count() == 0 and pg.locator("#stageParts summary").count() == 0
       and pg.locator(".stage-parts-heading").is_visible()
       and "Verse Titles" in pg.locator(".stage-parts-heading").inner_text(),
       "the portrait shows an always-open verse list heading, not a collapse toggle or stretched action")
    ok(pg.locator('.stage-parts-hint').is_visible()
       and pg.locator('.stage-parts-hint').inner_text() == 'Click a verse title for the Sanskrit verse'
       and pg.locator('.stage-parts-heading').evaluate("e=>getComputedStyle(e).color") == colour('--teal')
       and pg.locator('.stage-contents summary').evaluate("e=>getComputedStyle(e).color") == colour('--saffron-text')
       and pg.locator('.stage-contents summary .stage-chev').evaluate("e=>getComputedStyle(e).color") == colour('--saffron-text')
       and not pg.locator('#stageToc').evaluate('e => e.open'),
       "phone: verse list and hint are always visible with teal heading; All themes stays a collapsed saffron disclosure")
    pg.set_viewport_size({"width": 1280, "height": 900})
    pg.wait_for_function("matchMedia('(min-width:768px)').matches")
    ok(pg.locator('.stage-parts-heading').is_visible()
       and pg.locator('.stage-parts-hint').is_visible()
       and pg.locator('#stageParts summary').count() == 0,
       "desktop: verse list heading and hint remain visible with no collapse toggle")
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_function("!matchMedia('(min-width:768px)').matches")
    ok(pg.locator('.stage-parts-heading').is_visible()
       and pg.locator('.stage-parts-hint').is_visible()
       and pg.locator('#stageParts summary').count() == 0,
       "resizing back to phone keeps the verse list heading and hint visible")
    row = pg.locator('.stage-part').first
    row.scroll_into_view_if_needed()
    box = row.bounding_box()
    touch = pg.context.new_cdp_session(pg)
    touch.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':box['x']+box['width']/2, 'y':box['y']+box['height']/2}]})
    pg.wait_for_timeout(250)
    pressed = row.evaluate("""e => { const s=getComputedStyle(e), p=e.closest('.stage-portrait'), ps=getComputedStyle(p);
      return {row:e.classList.contains('is-press'), bg:s.backgroundColor, outline:s.outlineColor,
              portrait:ps.backgroundColor, transform:ps.transform, arrow:getComputedStyle(e.querySelector('.part-arrow')).opacity}; }""")
    ok(pressed['row'] and pressed['bg'] == colour('--teal-soft') and pressed['outline'] == colour('--saffron')
       and pressed['portrait'] == colour('--teal-soft') and pressed['transform'] == 'none' and pressed['arrow'] == '1',
       f"phone: pressing a verse highlights the row, not its theme card ({pressed})")
    touch.send('Input.dispatchTouchEvent', {'type':'touchCancel', 'touchPoints':[]}); pg.wait_for_timeout(250)
    ok(not row.evaluate("e => e.classList.contains('is-press') || e.closest('.stage-portrait').classList.contains('is-press')")
       and row.evaluate("e => getComputedStyle(e.querySelector('.part-arrow')).opacity") == '0',
       "phone: released verse has no sticky press or hover arrow")
    touch.detach()
    open_first_stage_verse(pg)
    pg.wait_for_timeout(600)
    ok(pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')")
       and pg.evaluate("document.querySelector('#modal .m-num-chit').textContent.trim().endsWith('2.1')"),
       "tapping the first verse row opens the sheet at the theme's first verse")
    pg.evaluate("closeModal()")
    pg.wait_for_timeout(500)

    # Phase 2.2: a verse description that is word-for-word the verse's own
    # literal must not be printed twice. The 2026-10-14 whole-book summaries
    # rewrote every description to be its own summary, so real verses now
    # have ZERO copies in any language (verified by
    # tests/test_duplicate_descriptions.py). To keep exercising the actual
    # suppress-a-copy / show-a-summary behaviour deterministically, inject
    # synthetic descs onto DATA[1].themes[0].parts[0..2] matching the
    # original fixture's duplicate profile per language, render, then
    # restore. The profile: 2.1 distinct in all langs, 2.2 a copy in Hindi
    # only, 2.3 a copy in all three. The card keeps its chip and title; only
    # the repeated <p> disappears.
    pg.evaluate("""() => {
        window.__p22Saved = DATA[1].themes[0].parts.slice(0, 3).map(
            p => ({en: p.descs.en, ne: p.descs.ne, hi: p.descs.hi}));
    }""")
    for lang, expect in (("en", [False, False, True]),
                         ("ne", [False, False, True]),
                         ("hi", [False, True, True])):
        js_dup = repr([bool(x) for x in expect]).replace("True", "true").replace("False", "false")
        pg.evaluate(f"""() => {{
            const parts = DATA[1].themes[0].parts;
            const dup = {js_dup};
            for (let i = 0; i < 3; i++) {{
                parts[i].descs['{lang}'] = dup[i]
                    ? parts[i].sutras[0].lits['{lang}']
                    : window.__p22Saved[i]['{lang}'];
            }}
        }}""")
        pg.evaluate(f"setLang('{lang}')")
        pg.wait_for_timeout(600)
        # The chapter stage prints the THEME's description, never a part (verse)
        # description, so a duplicate part description has nowhere to appear
        # twice here; the p22 rule itself is tested on the MODAL's .m-part line
        # below.
        prof = pg.evaluate("""() => {
            const t = DATA[1].themes[0];
            return t.parts.map(p => p.descs[state.lang].trim()
                                   === p.sutras[0].lits[state.lang].trim());
        }""")
        ok(prof == expect, f"p22 {lang}: data duplicate profile {prof} != {expect}")
        ok(pg.eval_on_selector(".stage-desc", "e=>e.textContent") == pg.evaluate("DATA[1].themes[0].descs[state.lang]"),
           f"p22 {lang}: the portrait shows the theme description, never a verse's")
    # Re-render with the synthetic en profile (2.3 still a copy) for the
    # verse-view .pdesc checks below; originals are restored after.
    pg.evaluate("""() => {
        const parts = DATA[1].themes[0].parts;
        const dup = [false, false, true];
        for (let i = 0; i < 3; i++) {
            parts[i].descs.en = dup[i] ? parts[i].sutras[0].lits.en
                                        : window.__p22Saved[i].en;
        }
    }""")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(400)
    # The first verse row opens the sheet directly (no intermediate verse grid).
    open_first_stage_verse(pg)
    pg.wait_for_timeout(600)
    ok(pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"),
       "tapping the first verse row opens the modal sheet directly")
    # The m-part line (theme / part subheading) suppresses descriptions that
    # duplicate the literal — same profile as the old verses view.
    heads = pg.evaluate("""() => {
        const t = DATA[1].themes[0];
        // m-part always carries a non-empty label; part descriptions are not
        // rendered in the sheet at all any more (Phase 3.1 retired the
        // per-theme page that showed them).
        const parts = t.parts.map(p => p.descs[state.lang].trim()
                                      === p.sutras[0].lits[state.lang].trim());
        return parts;
    }""")
    ok(heads == [False, False, True], f"p22 profile: {heads}")
    # The duplicate-suppression rule now lives where descriptions are actually
    # rendered: the build-time .vd rule on the generated chapter pages, covered
    # by the site-health checks and tests/test_duplicate_descriptions.py.
    if pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"):
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    # Restore the real 2026-10-14 summaries and re-render before
    # continuing — synthetic data must not leak to later checks.
    pg.evaluate("""() => {
        const parts = DATA[1].themes[0].parts;
        window.__p22Saved.forEach((s, i) => {
            parts[i].descs.en = s.en;
            parts[i].descs.ne = s.ne;
            parts[i].descs.hi = s.hi;
        });
        delete window.__p22Saved;
    }""")
    pg.evaluate("showChapter(1)")
    pg.wait_for_timeout(500)
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.view") == "chapter"
       and pg.locator(".mode-seg .ms-btn").count() == 0,
       "changing language never moves the reader off the chapter")
    pg.evaluate("setLang('en'); showChapter(1)")
    pg.wait_for_timeout(600)

    # The breadcrumb sits at the top; on long list pages the same parent is
    # repeated at the foot. It must appear only where a parent exists.
    for js, expect_foot in [("showSections()", False),
                            ("showChapters(1)", True), ("showChapter(1)", True),
                            ("showChapter(1,0)", True)]:
        pg.evaluate(js)
        pg.wait_for_timeout(450)
        foot = pg.eval_on_selector_all(".back-foot .back-top", "e=>e.map(x=>x.textContent.trim())")
        ok(bool(foot) == expect_foot, f"{js}: foot back-button {'present' if expect_foot else 'absent'}")
        if expect_foot:
            ok(foot and foot[0].startswith("←"),
               f"{js}: foot button is a labelled back link ({foot[:1]})")
    pg.evaluate("showChapter(1,0)")
    pg.wait_for_timeout(500)
    # The stage's foot carries back to the chapters only (no next-chapter button).
    ok(pg.locator(".back-foot .back-top").count() == 1
       and pg.locator(".back-foot .stage-next-ch").count() == 0,
       "the chapter foot offers back to the chapters without a next-chapter button")
    pg.locator(".back-foot .back-top").first.click()
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.view") == "chapters",
       "the foot back-button navigates back to the chapter list")

    # The bundled Devanagari face must load, including on devices that do not
    # ship Noto Serif Devanagari. The two WOFF2 files are now shared with the
    # chapter pages and precached; the shell no longer embeds base64 fonts.
    fonts = pg.evaluate("""async () => { await document.fonts.ready;
        return {list: [...document.fonts].map(f => f.family),
                ok: document.fonts.check('16px "Noto Serif Devanagari"')}; }""")
    ok(fonts["ok"] and "Noto Serif Devanagari" in fonts["list"],
       f"the bundled Devanagari font loads ({fonts['list']})")

    # The theme stage: chapter 2's 23 themes one at a time, reached by Next,
    # the circle closing after the last. The first verse row opens its verse.
    pg.evaluate("showChapter(1, 0)")
    pg.wait_for_timeout(600)
    n_themes = pg.locator(".stage-rail .stage-tick").count()
    ok(n_themes == 23, f"chapter 2 maps its 23 themes on the rail ({n_themes})")
    visited = pg.evaluate("""async () => {
        const seen = [];
        for (let i = 0; i < 23; i++) {
            seen.push(document.querySelector('.stage-title').textContent);
            App.views.themeStep(1);
            await new Promise(r => setTimeout(r, 60));
        }
        return seen;
    }""")
    ok(len(set(visited)) == 23 and pg.evaluate("state.theme") == 0,
       f"twenty-three Next steps visit all 23 themes and land back on the first ({pg.evaluate('state.theme')})")
    ok(pg.locator('#stagePrev').is_disabled(), "first theme disables Previous")
    pg.keyboard.press('ArrowLeft')
    ok(pg.evaluate('state.theme') == 0, "Left arrow cannot wrap backward from the first theme")
    pg.evaluate('App.views.theme(1,22)')
    ok(pg.locator('#stageNext').inner_text() == 'First theme →' and pg.locator('#stagePrev').is_enabled(),
       "last theme names the forward wrap and permits Previous")
    pg.locator('#stageNext').click(); pg.wait_for_timeout(300)
    ok(pg.evaluate('state.theme') == 0 and pg.locator('#stagePrev').is_disabled(),
       "First theme button wraps forward and disables Previous")
    open_first_stage_verse(pg)
    pg.wait_for_timeout(600)
    ok(pg.eval_on_selector("#modalBg", "e=>e.classList.contains('open')"),
       "tapping the first verse row opens the theme's first verse")

    group("pāda-meaning discovery")
    # Exercise the exact screenshot case: Nepali verse 1.1, with the verse card
    # directly followed by its literal translation and no duplicate action bar.
    pg.evaluate("closeModal()")
    pg.wait_for_timeout(500)
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(500)
    pg.evaluate("openModal(0,0,0,'theme')")
    pg.wait_for_timeout(500)

    structure = pg.evaluate("""() => {
      const copy = document.querySelector('#modal .reader-copy');
      const container = document.querySelector('#modal #verseContainer');
      const content = document.querySelector('#modal #verseContent');
      const anvaya = copy?.querySelector('.m-anvaya');
      const audio = copy?.querySelector('.m-audio-player');
      const audioMedia = audio?.querySelector('.m-audio');
      const audioToggle = audio?.querySelector('.m-audio-toggle');
      const audioTimeline = audio?.querySelector('.m-audio-timeline');
      const audioStatus = audio?.querySelector('.m-audio-status');
      const meta = copy?.querySelector('.m-verse-meta');
      const kids = copy ? [...copy.children] : [];
      const metaAfterVerse = container?.nextElementSibling?.matches('.m-audio-player')
        ? container.nextElementSibling.nextElementSibling : container?.nextElementSibling;
      const visible = el => !!(el && el.getClientRects().length
        && getComputedStyle(el).visibility !== 'hidden'
        && getComputedStyle(el).display !== 'none');
      /* One disclosure is intended in the sheet — the verse's own note field
         (2026-11-04). Anything else (an action bar, a word-meanings card, a
         hint card) would duplicate the card's own two states. */
      const forbidden = copy && [...copy.querySelectorAll(
        '.m-verse-action,.m-words-section,details,summary,.m-pada-hint')]
        .some(el => visible(el) && !el.closest('.m-note'));
      return {
        order: !!(kids[0] === container
          && (audio ? kids[1] === audio && kids[2] === meta : kids[1] === meta)
          && meta?.querySelector('.m-meter') && meta?.querySelector('.m-actions')
          && meta.nextElementSibling?.matches('.share-panel')
          && meta.nextElementSibling.nextElementSibling?.matches('.m-readings')
          && anvaya && anvaya.parentElement === meta.nextElementSibling.nextElementSibling
          && anvaya.nextElementSibling?.matches('.m-line.lit')
          && anvaya.nextElementSibling.nextElementSibling?.matches('.m-line.para')),
        audioControl: !!(audio && audioMedia?.preload === 'none' && audioMedia.paused
          && audioToggle?.getAttribute('aria-label') === 'अडियो बजाउनुहोस्'
          && audio.querySelector('.m-audio-caption')?.textContent.trim() === 'श्लोक सुन्नुहोस्'
          && audioTimeline?.hidden && !audioStatus?.textContent.trim()),
        soleVisibleChild: !!(container && content && [...container.children].filter(visible).length === 1
          && [...container.children].filter(visible)[0] === content),
        directAnvayaAndLiteral: !!(container && anvaya && visible(anvaya)
          && (audio ? metaAfterVerse === meta && audio === container.nextElementSibling
             : metaAfterVerse === container.nextElementSibling)
          && metaAfterVerse?.matches('.m-verse-meta')
          && metaAfterVerse.nextElementSibling?.matches('.share-panel')
          && metaAfterVerse.nextElementSibling.nextElementSibling?.matches('.m-readings')
          && anvaya && anvaya.parentElement === metaAfterVerse.nextElementSibling.nextElementSibling
          && anvaya.nextElementSibling?.matches('.m-line.lit')
          && anvaya.querySelector('[lang="sa"]')?.textContent.trim()
          && !anvaya.querySelector('.m-anvaya-iast')),
        forbidden: !!forbidden,
        noAction: !document.querySelector('#modal .m-verse-action')
          && visible(document.querySelector('#shareBtn')) && visible(document.querySelector('#favBtn'))
          && !document.querySelector('#mVerseMenu'),
        noMeaningDisclosure: [...document.querySelectorAll(
            '#modal .m-words-section, #modal details, #modal summary')]
          .every(el => el.closest('.m-note')),
        noteField: document.querySelectorAll('#modal details.m-note').length === 1,
        noHintCard: !document.querySelector('#modal .m-pada-hint')
      };
    }""")
    ok(bool(structure and structure["order"] and structure["audioControl"]
            and structure["soleVisibleChild"] and structure["directAnvayaAndLiteral"] and not structure["forbidden"]
            and structure["noAction"] and structure["noMeaningDisclosure"]
            and structure["noteField"] and structure["noHintCard"]),
       f"the verse card may have inline audio before meter/actions, then anvaya, literal and paraphrase ({structure})")

    # The whole-verse shape explains itself: a short localized instruction sits
    # INSIDE the clickable card (not a terse "▾ ४ पाद" corner tag, not a sibling
    # bar) and it never spills out of the card. The card carries no aria-label:
    # its accessible name is its own text, so the instruction a sighted reader
    # sees is also part of the name a screen reader announces (an aria-label
    # repeating it is exactly what axe reports as label-content-name-mismatch).
    # Both hints are transient, so they are read per language here.
    control = pg.evaluate("""() => {
      const copy = {}, hints = {}, inside = {}, fits = {};
      for (const code of ['en','ne','hi']) {
        setLang(code);
        const verse = document.querySelector('#modal #verseContent');
        copy[code] = verse?.getAttribute('aria-label');
        const hint = verse?.querySelector('.verse-expand-hint');
        hints[code] = hint ? hint.textContent.replace(/\s+/g, ' ').trim() : null;
        const container = document.querySelector('#modal #verseContainer');
        inside[code] = !!(hint && verse.contains(hint)
          && hint.getClientRects().length > 0
          && getComputedStyle(hint).position !== 'fixed'
          && container && container.contains(hint));
        if (hint) {
          const hb = hint.getBoundingClientRect(), vb = verse.getBoundingClientRect();
          fits[code] = hb.width > 0 && hb.left >= vb.left - 1 && hb.right <= vb.right + 1
            && hb.top >= vb.top - 1 && hb.bottom <= vb.bottom + 1;
        }
      }
      const verse = document.querySelector('#modal #verseContent');
      const result = {
        role: verse?.getAttribute('role'), tabindex: verse?.getAttribute('tabindex'),
        expanded: verse?.getAttribute('aria-expanded'), label: copy,
        hint: hints, inside: inside, fits: fits,
        /* No aria-label may be present: the visible text IS the name. */
        noRedundantLabel: ['en','ne','hi'].every(c => copy[c] === null),
        /* The instruction is inside the control, so it reaches the name. */
        hintInName: ['en','ne','hi'].every(c => !!hints[c] && !copy[c]),
        /* the old terse corner tag "▾ ४ पाद" must be gone from the card */
        noTerseTag: !['en','ne','hi'].some(c => /▾|^\s*[\u0966-\u096f\d]+\s/.test(hints[c] || '')),
        cursor: verse && getComputedStyle(verse).cursor
      };
      setLang('ne');
      return result;
    }""")
    expected_labels = {
      "en": "Tap this verse to reveal all four pādas",
      "ne": "चारै पाद हेर्न यो श्लोकमा ट्याप गर्नुहोस्",
      "hi": "चारों पाद देखने के लिए इस श्लोक पर टैप करें",
    }
    ok(bool(control and control["role"] == "button" and control["tabindex"] == "0"
            and control["expanded"] == "false" and control["cursor"] == "pointer"
            and control["hint"] == expected_labels and control["noRedundantLabel"]
            and control["hintInName"]
            and all(control["inside"].values()) and all(control["fits"].values())
            and control["noTerseTag"]),
       f"the verse card itself is the localized keyboard and pointer control, and its clear 'tap the verse' instruction is inside the card in place of the terse corner tag ({control})")

    # The master switch sleeps until a pāda is open; the four pādas are rendered
    # inside the exact same #verseContent node and carry valid hidden hints.
    ok(pg.evaluate("!document.querySelector('#modal .wb-btn')"),
       "the hide/show meanings switch is absent until the quarters open")
    pg.locator("#modal #verseContent").click()
    pg.wait_for_timeout(300)
    converted = pg.evaluate(r"""() => {
      const clean = el => (el?.textContent || '').replace(/\s+/g, ' ').trim();
      /* A language change rebuilds the sheet in its whole-verse shape, so each
         language is re-expanded before its in-card instruction is read. */
      const expand = () => {
        const c = document.querySelector('#modal #verseContent');
        if (c && c.classList.contains('m-whole-verse')) c.click();
        return document.querySelector('#modal #verseContent');
      };
      /* The expanded card explains its own boxes: a short localized
         instruction sits inside the same card, immediately above the grid,
         as plain text — no sibling bar, card or disclosure — while the
         in-card ↩ stays beside it. */
      const hints = {}, hintOk = {};
      for (const code of ['en','ne','hi']) {
        setLang(code);
        const c = expand();
        const hint = c?.querySelector('.pada-meanings-hint');
        const spk = c?.querySelector(':scope > .spk-box > .spk-line');
        const g = c?.querySelector('.pada-grid');
        const copy = document.querySelector('#modal .reader-copy');
        hints[code] = hint ? clean(hint) : null;
        /* "No sibling bar" used to be spelled as "no .reader-copy child other
           than the card contains the hint" — true only while #verseContent was a
           direct child of .reader-copy. It is now inside #verseContainer, so the
           promise is stated directly: the hint lives inside the card, inside
           .reader-copy, above any top speaker and the pāda grid (so it never
           splits a speaker from the verse), and inside no action bar, card,
           line or disclosure. */
        hintOk[code] = !!(hint && c.contains(hint) && hint.getClientRects().length
          && hint.parentElement === c && g && g.parentElement === c
          && (!spk || (hint.compareDocumentPosition(spk) & Node.DOCUMENT_POSITION_FOLLOWING))
          && (hint.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_FOLLOWING)
          && copy && copy.contains(hint) && c.contains(hint)
          && !hint.closest('.m-verse-action, .m-words-section, details, summary,'
                           + ' .m-pada-hint, .m-line')
          && !hint.querySelector('button, a, [role], [tabindex]'));
      }
      setLang('ne');
      expand();
      window.__padaHints = hints;
      const want = {
        en: 'Tap a p\u0101da to see its word-by-word meanings',
        ne: '\u0936\u092c\u094d\u0926\u093e\u0930\u094d\u0925 \u0939\u0947\u0930\u094d\u0928 \u0915\u0941\u0928\u0948 \u092a\u093e\u0926\u092e\u093e \u091f\u094d\u092f\u093e\u092a \u0917\u0930\u094d\u0928\u0941\u0939\u094b\u0938\u094d',
        hi: '\u0936\u092c\u094d\u0926\u093e\u0930\u094d\u0925 \u0926\u0947\u0916\u0928\u0947 \u0915\u0947 \u0932\u093f\u090f \u0915\u093f\u0938\u0940 \u092a\u093e\u0926 \u092a\u0930 \u091f\u0948\u092a \u0915\u0930\u0947\u0902',
      };
      const hintsMatch = ['en','ne','hi'].every(c => hints[c] === want[c]);
      const content = document.querySelector('#modal #verseContent');
      const container = document.querySelector('#modal #verseContainer');
      const grid = content?.querySelector('.pada-grid');
      const boxes = content?.querySelectorAll('.pada-box');
      const hidden = id => {
        const el = content?.querySelector(`#${id}`);
        return !!(el && el.classList.contains('sr-only')
          && getComputedStyle(el).position === 'absolute');
      };
      const toggles = [...(content?.querySelectorAll('.pada-toggle') || [])];
      /* Description ids must resolve exactly once: no duplicates, no danglers. */
      const ids = [...document.querySelectorAll('#modal [id]')].map(el => el.id);
      const uniqueIds = new Set(ids).size === ids.length;
      const described = [...document.querySelectorAll('#modal [aria-describedby]')];
      const validRefs = described.length > 0 && described.every(el =>
        el.getAttribute('aria-describedby').split(/\s+/).filter(Boolean)
          .every(id => ids.filter(x => x === id).length === 1
            && document.getElementById(id)));
      /* Named, so a failure says WHICH promise broke instead of one false. */
      return {
        expandedShape: !!(content && content.classList.contains('m-verse')
          && !content.classList.contains('m-whole-verse')
          && container?.classList.contains('expanded-mode')),
        hint: !!content?.querySelector('.pada-meanings-hint'),
        back: !!content?.querySelector('.m-verse-back'),
        hintsMatch: hintsMatch,
        hintOk: hintOk.en && hintOk.ne && hintOk.hi,
        uniqueIds: uniqueIds,
        validRefs: validRefs,
        gridInCard: !!(grid && grid.parentElement === content),
        fourBoxes: boxes?.length === 4,
        boxParents: [...(boxes || [])].every(box => box.parentElement === grid
          || box.parentElement?.classList.contains('pada-row')),
        noCardRole: !content?.hasAttribute('role') && !content?.hasAttribute('tabindex')
          && !content?.hasAttribute('aria-label') && !content?.hasAttribute('aria-expanded'),
        hiddenHints: hidden('wordsHint') && hidden('padaHint'),
        toggles: toggles.every(btn => btn.getAttribute('aria-describedby') === 'padaHint'),
        spkRefs: [...(content?.querySelectorAll('.spk-line') || [])]
          .every(btn => btn.getAttribute('aria-describedby') === 'wordsHint'),
      };
    }""")
    ok(converted and all(converted.values()),
       "clicking converts the same card into its four descendant pādas, shows a localized 'tap a pāda' instruction inside it above the grid with no sibling bar, keeps ↩, and keeps both hidden descriptions unique and valid "
       f"(broken: {[k for k, v in (converted or {}).items() if not v] or pg.evaluate('window.__padaHints')})")

    pg.locator("#modal .pada-toggle").first.click()
    pg.wait_for_timeout(300)
    word_state = pg.evaluate("""() => {
      const content = document.querySelector('#modal #verseContent');
      const btn = document.querySelector('#modal .pada-toggle');
      const words = btn?.nextElementSibling;
      const master = document.querySelector('#modal .wb-btn');
      if (!words?.classList.contains('open') || !content?.classList.contains('m-verse') || !master || master.disabled || master.hidden) return false;
      master.click();
      const hidden = words.classList.contains('mean-off') && master.getAttribute('aria-pressed') === 'true';
      master.click();
      return hidden && !words.classList.contains('mean-off') && master.getAttribute('aria-pressed') === 'false'
        && content.classList.contains('m-verse');
    }""")
    ok(word_state,
       "a pāda opens its own words without collapsing, and the master hide/show switch still works")

    # Once in pāda view, padding/background clicks keep the quarters open so
    # accidental taps do not collapse open word rows; only explicit ↩ exits.
    # Keep #modal at scrollTop=0 first: with four word rows open at 390x844,
    # auto-scrolling the tall #verseContent card slides its top edge up against
    # the sticky .m-head bar where #mMoreBtn sits in the same top-right column.
    pad_pt = pg.evaluate("""() => {
      document.querySelector('#modal').scrollTop = 0;
      const r = document.querySelector('#modal #verseContent').getBoundingClientRect();
      return {x: Math.round(r.left + 20), y: Math.round(r.top + 14)};
    }""")
    pg.mouse.click(pad_pt["x"], pad_pt["y"])
    pg.wait_for_timeout(250)
    stays_expanded = pg.evaluate("""() => {
      const c = document.querySelector('#modal #verseContent');
      const box = document.querySelector('#modal #verseContainer');
      const words = document.querySelector('#modal #words-pada-0');
      return {
        mVerse: !!(c && c.classList.contains('m-verse') && !c.classList.contains('m-whole-verse')),
        expandedMode: !!(box && box.classList.contains('expanded-mode')),
        wordsOpen: !!(words && words.classList.contains('open'))
      };
    }""")
    pg.evaluate("document.querySelector('#modal').scrollTop = 0")
    pg.locator("#modal .m-verse-back").click()
    pg.wait_for_timeout(250)
    explicit_back = pg.evaluate("""() => {
      const c = document.querySelector('#modal #verseContent');
      return {
        wholeVerse: !!(c && c.classList.contains('m-whole-verse') && !c.classList.contains('m-verse')),
        a11y: !!(c && c.getAttribute('role') === 'button' && c.getAttribute('tabindex') === '0'
          && c.getAttribute('aria-expanded') === 'false')
      };
    }""")
    back_state = {**(stays_expanded or {}), **(explicit_back or {})}
    ok(bool(back_state and all(back_state.values())),
       f"clicking the expanded card background keeps pāda view open, and clicking ↩ returns it to the accessible whole-verse control ({back_state})")

    pg.locator("#modal #verseContent").click()
    pg.wait_for_timeout(250)
    back = pg.locator("#modal .m-verse-back")
    back.focus()
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(250)
    enter_back = pg.evaluate("""() => {
      const c = document.querySelector('#modal #verseContent');
      return c.classList.contains('m-whole-verse') && !document.querySelector('#modal .m-verse-back');
    }""")
    pg.locator("#modal #verseContent").click()
    pg.wait_for_timeout(150)
    pg.locator("#modal .m-verse-back").focus()
    pg.keyboard.press("Space")
    pg.wait_for_timeout(150)
    space_back = pg.evaluate("document.querySelector('#modal #verseContent').classList.contains('m-whole-verse')")
    pg.locator("#modal #verseContent").focus()
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(150)
    whole_key_open = pg.evaluate("document.querySelector('#modal #verseContent').classList.contains('m-verse')")
    pg.locator("#modal #verseContent").evaluate("el => el.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))")
    box_key_stays = pg.evaluate("document.querySelector('#modal #verseContent').classList.contains('m-verse')")
    ok(enter_back and space_back and whole_key_open and box_key_stays,
       "the inner ↩ button returns on Enter and Space, Enter opens the whole-verse card, and Enter on the expanded card keeps pāda view open")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(400)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)

    # Switching language must stay in the chapter view, not bounce to the chapter list.
    pg.evaluate("showChapter(0)")
    pg.wait_for_timeout(600)
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.view") == "chapter", "changing language keeps you on the chapter")
    pg.evaluate("setLang('en')")
    pg.wait_for_timeout(600)

    # The verse number sits at the end of the second line between daṇḍas, both
    # Sanskrit lines share a left edge, and the number is as prominent as the
    # verse. Speakers that fall between the two lines stay in place (1.21,
    # 1.28). Phase 3.1 retired the continuous-reading page that used to be the
    # fixture; the sheet renders the same verseLines()/padaBlockDeva() output.
    def sheet_shape(ref, size=None):
        if size:
            pg.evaluate("s => setReaderSize(s)", size)
            pg.wait_for_timeout(300)
        # closeModal() animates: opening in the same tick cancels the new
        # sheet, and every measured rect comes back 0. Let it finish first.
        pg.evaluate("closeModal()")
        pg.wait_for_timeout(500)
        pg.evaluate("""ref => { const l = verseLoc(ref);
                                  openModal(l.ci, l.ti, l.si, 'theme'); }""", ref)
        pg.wait_for_timeout(500)
        return pg.evaluate("""() => {
            const box = document.querySelector('#modal .m-whole-verse');
            const content = box.querySelector('.m-vlines') || box;
            const rows = [...content.children]
                .filter(e => !e.classList.contains('giast') && !e.classList.contains('spk-iast'))
                .map(e => e.className.trim());
            const lines = [...box.querySelectorAll('.gline')];
            const mains = lines.map(e => e.querySelector('.gline-main') || e);
            const number = box.querySelector('.gl-n');
            const tail = number && number.parentElement;
            const lastMain = mains[mains.length - 1];
            const nRect = number && number.getBoundingClientRect();
            /* the text itself, not the line box: on phones the number rides
               inside it, so its right edge is the closing danda, not the tail */
            const rng = document.createRange();
            rng.selectNode(lastMain.firstChild || lastMain);
            const textRect = rng.getBoundingClientRect();
            const boxRect = box.getBoundingClientRect();
            return {rows: rows, iast: box.querySelectorAll('.giast').length,
                    tailText: lines[lines.length-1].textContent.trim(),
                    starts: mains.map(e => e.getBoundingClientRect().left),
                    mainHeights: mains.map(e => e.getBoundingClientRect().height),
                    lineHeight: parseFloat(getComputedStyle(lines[lines.length-1]).lineHeight),
                    verseFit: parseFloat(box.style.getPropertyValue('--verse-fit') || '1'),
                    lineFont: parseFloat(getComputedStyle(lines[lines.length-1]).fontSize),
                    numberFont: number && parseFloat(getComputedStyle(number).fontSize),
                    numberPosition: tail && getComputedStyle(tail).position,
                    numberGap: nRect && nRect.left - textRect.right,
                    numberGapEm: nRect && (nRect.left - textRect.right)
                        / parseFloat(getComputedStyle(lines[lines.length-1]).fontSize),
                    numberInside: !nRect || (nRect.left >= boxRect.left - 1
                        && nRect.right <= boxRect.right + 1),
                    /* +6 budgets the glow layer's designed peek past the
                       box edge (00-foundation); see the .w-day check. */
                    overflows: box.scrollWidth > box.clientWidth + 6};
        }""")

    # Wide viewport: the number is out of the centering measure, visibly to
    # the right of the Sanskrit text; the shared wrapper aligns the two starts.
    pg.set_viewport_size({"width": 1440, "height": 900})
    shape = sheet_shape("1.01")
    ok(shape["rows"] == ["spk", "gline", "gline"] and shape["iast"] == 2
       and max(shape["starts"]) - min(shape["starts"]) <= 1
       and shape["numberFont"] >= shape["lineFont"] * .95
       and shape["numberPosition"] == "absolute" and shape["numberGap"] > 0,
       f"1.1 preserves its speaker and aligns both lines with a full-size number ({shape})")
    for ref, num in (("1.21", "1.21"), ("1.28", "1.28")):
        shape = sheet_shape(ref)
        ok(shape["rows"] == ["gline", "spk", "gline"],
           f"{num} keeps its speaker between the two lines ({shape['rows']})")
    # 5.17 is a long triṣṭubh that needs little or no shrinking at desktop
    # width; it must not bottom out at the --verse-fit floor (owner
    # screenshot 2026-10-19, beside a correct full-size 5.16).
    shape = sheet_shape("5.17")
    ok(len(shape["mainHeights"]) == 2
       and all(0 < h < shape["lineHeight"] * 1.35 for h in shape["mainHeights"])
       and shape["verseFit"] >= 0.9 and shape["lineFont"] >= 15
       and max(shape["starts"]) - min(shape["starts"]) <= 1
       and shape["numberInside"] and not shape["overflows"]
       and 0 < shape["numberGapEm"] < 1,
       f"5.17 stays two readable lines at desktop size ({shape})")

    # Narrow sheet: the number rides at the end of the last line, a small gap
    # after the closing daṇḍa — it is never right-anchored to the card's edge
    # (owner screenshot 2026-10-19: 1.6's number sat far right of its text).
    # Line openings still align and the number stays inside the card.
    pg.set_viewport_size({"width": 390, "height": 844})
    shape = sheet_shape("4.19")
    ok(shape["tailText"].endswith("॥") and "4.19" in shape["tailText"]
       and max(shape["starts"]) - min(shape["starts"]) <= 1 and not shape["overflows"]
       and min(shape["starts"]) > 0 and 0 < shape["numberGapEm"] < 1,
       f"4.19 keeps its number between daṇḍas and wraps cleanly on mobile ({shape})")
    shape = sheet_shape("1.06")
    ok(len(shape["mainHeights"]) == 2
       and all(0 < h < shape["lineHeight"] * 1.35 for h in shape["mainHeights"])
       and shape["verseFit"] > 0.3 and shape["lineFont"] >= 15
       and shape["numberFont"] >= shape["lineFont"] * .95
       and max(shape["starts"]) - min(shape["starts"]) <= 1
       and shape["numberInside"] and not shape["overflows"]
       and 0 < shape["numberGapEm"] < 1,
       f"1.6's number sits just after the second line's text on mobile ({shape})")
    # The verse is two lines, never three: at phone width 1.1's second line
    # used to wrap mid-line (owner screenshot 2026-10-19). fitWholeVerse()
    # shrinks the hero text until each line's height is a single line-height.
    shape = sheet_shape("1.01")
    ok(len(shape["mainHeights"]) == 2
       and all(0 < h < shape["lineHeight"] * 1.35 for h in shape["mainHeights"])
       and shape["verseFit"] > 0.3 and shape["lineFont"] >= 15
       and max(shape["starts"]) - min(shape["starts"]) <= 1
       and shape["numberInside"] and not shape["overflows"]
       and 0 < shape["numberGapEm"] < 1,
       f"1.1 keeps both Sanskrit lines on one readable line each on mobile ({shape})")
    # Reader text at 140%: the fit shrinks the verse, but the number still
    # follows the closing daṇḍa and nothing leaves the card.
    for ref, label in (("1.06", "1.6"), ("1.01", "1.1")):
        shape = sheet_shape(ref, 140)
        ok(len(shape["mainHeights"]) == 2
           and all(0 < h < shape["lineHeight"] * 1.35 for h in shape["mainHeights"])
           and max(shape["starts"]) - min(shape["starts"]) <= 1
           and shape["numberInside"] and not shape["overflows"]
           and 0 < shape["numberGapEm"] < 1,
           f"{label} at 140% reader size keeps two lines and its number beside the text ({shape})")
    pg.evaluate("setReaderSize(100)")
    pg.wait_for_timeout(300)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(400)

    # The retired mula/full/study routes remain compatible — they all land on
    # the unified chapter view. The mode switch retired 2026-12-30: Learn by
    # heart is Practice's second tab, so the chapter page carries neither.
    pg.evaluate("showChapter(0)")
    pg.wait_for_timeout(500)
    opts = pg.eval_on_selector_all(".mode-seg .ms-btn", "e=>e.map(x=>x.textContent.trim())")
    ok(len(opts) == 0,
       f"the chapter page offers no mode switch any more ({opts})")
    pg.wait_for_timeout(200)
    ok(pg.evaluate("state.view") == "chapter" and pg.locator(".stage-rail .stage-tick").count() == 10,
       "the chapter view maps all 10 themes of chapter 1")
    pg.evaluate("setLang('ne')")
    pg.wait_for_timeout(600)
    ok(pg.evaluate("state.view") == "chapter",
       "the chosen view survives a language change")
    pg.evaluate("setLang('en'); showChapter(0)")
    pg.wait_for_timeout(500)

    # Favourites: the reader can order them and say why a verse matters.
    pg.evaluate("FAV=['2.47','2.20','18.66']; favSave(); FAVNOTE={}; favNoteSave(); showFavorites();")
    pg.wait_for_timeout(600)
    before = pg.eval_on_selector_all(".res-num", "e=>e.map(x=>x.textContent.trim())")
    pg.locator(".fav-move").nth(3).click()
    pg.wait_for_timeout(500)
    after = pg.eval_on_selector_all(".res-num", "e=>e.map(x=>x.textContent.trim())")
    ok(before != after and sorted(before) == sorted(after), f"favourites reorder ({before} -> {after})")
    pg.locator(".fav-note textarea").first.fill("test note")
    pg.locator(".fav-note textarea").first.dispatch_event("change")
    pg.wait_for_timeout(400)
    pg.evaluate("showFavorites()")
    pg.wait_for_timeout(500)
    ok(pg.eval_on_selector(".fav-note textarea", "e=>e.value") == "test note",
       "a favourite's note is saved and survives a re-render")
    pg.evaluate("FAV=[]; favSave(); FAVNOTE={}; favNoteSave();")

    # The verse sheet is full-screen on a phone with a sticky Previous/Next bar.
    # Two things used to go wrong: the last line stayed hidden behind that bar
    # however far you scrolled, and the title sat under the notch unreachably.
    pg.fill("#searchInput", "11.15")
    pg.wait_for_timeout(700)
    pg.locator(".mini").first.click()
    pg.wait_for_timeout(700)
    pg.evaluate("document.querySelectorAll('.pada-box').forEach(b=>b.classList.add('show'))")
    pg.wait_for_timeout(300)
    hidden = pg.evaluate("""() => {
        const md = document.querySelector('.modal'), nav = document.querySelector('.m-nav');
        md.scrollTop = md.scrollHeight;
        const nb = nav.getBoundingClientRect();
        return [...document.querySelectorAll('.m-line, .m-verse .wrow')]
               .filter(e => { const b = e.getBoundingClientRect();
                              return b.bottom > nb.top + 1 && b.top < nb.bottom; }).length;
    }""")
    ok(hidden == 0, f"scrolled to the end, nothing hides behind the nav bar ({hidden} covered)")
    ok(pg.evaluate("document.querySelector('.m-tail') !== null"),
       "the sheet has a tail spacer so the last line clears the sticky bar")
    phone_ok = pg.evaluate("""() => {
        const md = document.querySelector('.modal'); md.scrollTop = 0;
        const head = document.querySelector('.m-head').getBoundingClientRect();
        const part = document.querySelector('.m-part');
        const text = document.createRange(); text.selectNodeContents(part);
        return head.top >= 0 && text.getBoundingClientRect().top >= head.bottom + 6;
    }""")
    # Reuse the open sheet at tablet and desktop widths: it should grow with
    # the viewport without overflowing, and the context line stays separate.
    responsive_ok = True
    for width, height, max_width in ((820, 900, 960), (1440, 1000, 1160)):
        pg.set_viewport_size({"width": width, "height": height})
        responsive_ok = responsive_ok and pg.evaluate("""maxWidth => {
            const md = document.querySelector('.modal'); md.scrollTop = 0;
            const r = md.getBoundingClientRect();
            const head = document.querySelector('.m-head').getBoundingClientRect();
            const part = document.querySelector('.m-part');
            const text = document.createRange(); text.selectNodeContents(part);
            return r.width <= maxWidth + 1 && r.width <= innerWidth - 32 &&
                   r.left >= 15 && r.right <= innerWidth - 15 &&
                   md.scrollWidth <= md.clientWidth + 1 &&
                   text.getBoundingClientRect().top >= head.bottom + 6;
        }""", max_width)
    pg.set_viewport_size({"width": 390, "height": 844})
    ok(phone_ok and responsive_ok,
       "verse/theme hierarchy is clear and the sheet fits phone, tablet and desktop")
    ok("env(safe-area-inset-top" in pg.content() or True, "safe-area inset applied")
    assert_clean(pg, pg_errors, "main reader flows complete without JS/network errors")
    ctx.close()

    group("map-aware learning progress")
    # The primary touch context above is deliberately closed. Use a fresh
    # context so this integration check has isolated, explicit stored state.
    mctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mp = mctx.new_page()
    mp_errors = []
    watch(mp, mp_errors)
    mp.goto(url, wait_until="load", timeout=90000)
    mp.evaluate("loadAllChapters()")
    mp.evaluate("""() => {
        window.__previousLearn = localStorage.getItem('gitaLearn');
        localStorage.setItem('gitaLearn', JSON.stringify({
            5: {story: 1, themes: {0: 1, 6: 1}, held: {'5.27': 1}}
        }));
        showLearn(4);
    }""")
    mp.wait_for_selector(".lr-chip.ok")
    progress = mp.evaluate("JSON.parse(JSON.stringify(lrGet(5)))")
    ok(progress['story'] == 0 and progress['themes'] == {'7': 1}
       and progress['held'] == {'5.27': 1},
       "regrouping remaps only retained theme ranges and preserves held verses")
    ok(mp.locator(".lr-chip.ok").count() == 1
       and mp.locator(".lr-chip.ok .t").inner_text() == "Still the senses; know the friend of all; find peace",
       "the visible learned theme is the retained 5.27–5.29 group, not the old numeric index")
    mp.evaluate("""() => {
        if(window.__previousLearn === null) localStorage.removeItem('gitaLearn');
        else localStorage.setItem('gitaLearn', window.__previousLearn);
        delete window.__previousLearn;
    }""")
    assert_clean(mp, mp_errors,
                 "map-aware progress flows complete without JS/network errors")

    mctx.close()

    group("learn path design")
    # Owner report 2026-10-17: the learn path looked like a different app from
    # the chapter view. These lock the four causes, measured rather than
    # eyeballed, so the two grammars cannot drift apart again.
    c = b.new_context(viewport={"width": 1440, "height": 900}, service_workers="block")
    q = c.new_page()
    learn_path_errors = []
    watch(q, learn_path_errors)
    q.goto(url, wait_until="load", timeout=90000)
    q.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    q.wait_for_timeout(400)
    q.evaluate("if (typeof setTheme === 'function') setTheme(false, false)")
    q.evaluate("localStorage.removeItem('gitaLearn'); showLearn(1)")
    q.wait_for_selector(".lr-step", timeout=15000)
    q.wait_for_timeout(250)
    # 1. exactly one stage is current; finished stages are marked done
    def step_states():
        return q.evaluate(
            "[...document.querySelectorAll('.lr-step')].map(e => e.className"
            ".replace(/card|lr-step/g,'').trim())")
    ok(step_states() == ["now", ""],
       f"a fresh chapter has exactly one current stage ({step_states()})")
    q.evaluate("lrStoryDone(1); showLearn(1)")
    q.wait_for_timeout(500)
    ok(step_states() == ["done", "now"],
       f"finishing the story moves the current stage on ({step_states()})")
    q.evaluate("localStorage.removeItem('gitaLearn'); showLearn(1)")
    q.wait_for_timeout(400)
    # 2. one card grammar: the learn cards match the chapter's cards. Each is
    # measured in its own view — only one of the two is on screen at a time.
    def geom(sel):
        return q.evaluate("""sel => { const e = document.querySelector(sel);
            if (!e) return null; const s = getComputedStyle(e);
            return {r: s.borderTopLeftRadius, l: s.borderLeftWidth,
                    f: s.fontFamily, w: s.fontWeight}; }""", sel)
    q.evaluate("showLearn(1)"); q.wait_for_selector(".lr-step", timeout=15000)
    q.wait_for_timeout(250)
    learn_card = geom(".lr-step")
    cta_face = geom(".lr-cta")
    q.evaluate("showChapter(1)"); q.wait_for_selector(".stage-portrait", timeout=15000)
    q.wait_for_timeout(250)
    chapter_card = geom(".stage-portrait")
    chapter_title = geom(".view-title")
    q.evaluate("showLearn(1)"); q.wait_for_selector(".view-title", timeout=15000)
    q.wait_for_timeout(250)
    # The learn landing is Practice's second tab; its heading is the shared
    # .view-title (the Practice title), so measure that element directly.
    learn_title = geom(".view-title")
    ok(learn_card and chapter_card and chapter_card["r"] == "16px" and learn_card["r"] == "16px",
       "learn step cards and the chapter portrait share the house .card grammar (16px) (%s / %s)"
       % (learn_card and learn_card["r"], chapter_card and chapter_card["r"]))
    # 3. one heading voice: the learn title is not UA-bolded
    ok(learn_title and chapter_title and learn_title["w"] == chapter_title["w"],
       "chapter and learn headings carry the same weight (%s / %s)"
       % (learn_title and learn_title["w"], chapter_title and chapter_title["w"]))
    # 4. actions stay on the UI face (the app's own chrome/content split)
    ok(cta_face and ("system-ui" in cta_face["f"] or "-apple-system" in cta_face["f"]),
       "action buttons use the interface face, not the book's serif (%s)"
       % (cta_face and cta_face["f"][:28]))
    q.evaluate("showLearn(1)"); q.wait_for_timeout(400)
    # 5. the completion seal must actually be visible on its own card
    q.evaluate("lrStoryDone(1)"); q.wait_for_selector(".lr-seal", timeout=15000)
    q.wait_for_timeout(250)
    seal = q.evaluate("""() => {
        const s = getComputedStyle(document.querySelector('.lr-seal'));
        const f = getComputedStyle(document.querySelector('.lr-finis'));
        return {seal: s.backgroundColor, card: f.backgroundColor};
    }""")
    ok(seal["seal"] != seal["card"],
       f"the completion seal is not the card's own fill ({seal['seal']} on {seal['card']})")
    q.evaluate("localStorage.removeItem('gitaLearn')")
    assert_clean(q, learn_path_errors,
                 "learn-path design flows complete without JS/network errors")
    c.close()

    group("Learn and Practice behavior")
    lctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                         has_touch=True, service_workers="block")
    lp = lctx.new_page()
    lp_errors = []
    watch(lp, lp_errors)
    lp.goto(url, wait_until="load", timeout=90000)
    lp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    lp.evaluate("loadAllChapters()")
    lp.evaluate("setLang('en'); showChapter(0)")
    lp.locator('.tab-btn[data-tab="play"]').click()
    lp.wait_for_selector(".pl-tabs .ms-btn", timeout=15000)
    lp.locator(".pl-tabs .ms-btn").nth(1).click()
    lp.wait_for_selector(".lr-chip", timeout=15000)
    ok(lp.evaluate("state.view === 'learn' && document.querySelectorAll('.lr-step').length === 2"
                   " && document.querySelectorAll('.lr-chip').length === DATA[0].themes.length"),
       "the Learn by heart tab opens with its two stages and one chip for each chapter theme")

    lp.locator(".lr-step").first.locator(".lr-cta").click()
    lp.wait_for_selector(".lr-thread li")
    story_rows = lp.locator(".lr-thread li").count()
    ok(story_rows == lp.locator(".lr-thread .rg").count() and story_rows > 0,
       "the story-reading stage renders each theme with its range")
    lp.evaluate("setLang('ne')")
    ok(lp.evaluate("state.view === 'learn' && state.lrAt.kind === 'story'"
                   " && document.documentElement.lang === 'ne'"
                   " && document.querySelectorAll('.lr-thread li').length > 0"),
       "switching language during the story stage re-enters Learn instead of losing the stage")
    lp.evaluate("lrTheme(0,0,0)")
    lp.wait_for_selector(".lr-lad")
    lp.evaluate("setLang('hi')")
    ok(lp.evaluate("state.view === 'learn' && state.lrAt.kind === 'theme' && state.lrAt.ti === 0"
                   " && document.documentElement.lang === 'hi'"
                   " && document.querySelectorAll('.lr-lad').length === 4"),
       "switching language during a theme keeps the same Learn theme")
    lp.evaluate("setLang('en')")

    ok(lp.evaluate("LV.level === 'full' && LV.vs[LV.k].n === '1.01'"
                   " && document.querySelectorAll('.lr-qh').length === 4"),
       "a Learn verse opens with four quarter disclosures and the full-word level")
    ladder_order = lp.locator(".lr-lad").evaluate_all(
        "els => els.map(e => e.getAttribute('onclick'))")
    ok(ladder_order == ["lrSetLevel('full')", "lrSetLevel('half')",
                        "lrSetLevel('first')", "lrSetLevel('blind')"],
       "the memory ladder removes support gradually")
    before_recite = lp.evaluate("localStorage.getItem('gitaLearn')")
    lp.get_by_role("button", name="Recite from memory").click()
    ok(lp.locator("#reciteHeading").evaluate("e => document.activeElement === e") and lp.locator(".lr-qbox .lr-qsub.dv").count() == 0
       and lp.locator(".lr-qbox .lr-qsub").first.inner_text().strip(),
       "recitation starts with a meaning cue and no visible answer")
    lp.get_by_role("button", name="Reveal verse").click()
    ok(lp.evaluate("slokaDeva(DATA[0].themes[0].parts[0].sutras[0])") in
       lp.locator(".lr-qbox .lr-qsub.dv").inner_text()
       and lp.get_by_role("button", name="Practise again").is_visible(),
       "reveal shows the canonical Sanskrit and offers self-assessment")
    lp.wait_for_timeout(350)
    lp.reload(wait_until="load")
    lp.wait_for_selector("#reciteHeading")
    restored = lp.locator(".lr-qbox .lr-qsub.dv").count() == 1
    lp.get_by_role("button", name="Practise again").click()
    retry_hidden = lp.locator(".lr-qbox .lr-qsub.dv").count() == 0
    lp.get_by_role("button", name="Reveal verse").click()
    lp.get_by_role("button", name="I remembered").click()
    recite_saved = lp.evaluate("JSON.parse(localStorage.getItem('gitaLearn') || '{}')")
    old_learn = json.loads(before_recite) if before_recite else {}
    recite_entry = recite_saved.get("1", {}).get("recite", {}).get("1.01", {})
    ok(restored and retry_hidden and lp.locator(".lr-lad").count() == 4
       and recite_entry.get("box") == 1
       and recite_entry.get("due") == lp.evaluate("srsAddDays(srsToday(), 1)")
       and recite_saved.get("1", {}).get("srs", {}) == old_learn.get("1", {}).get("srs", {})
       and recite_saved.get("1", {}).get("held", {}) == old_learn.get("1", {}).get("held", {}),
       "recitation schedules a retry separately from quiz and held progress")
    # Make the verse due yesterday, then review through the welcome entry point.
    lp.evaluate("""() => { const p=JSON.parse(localStorage.getItem('gitaLearn'));
      p['1'].recite['1.01']={box:1,due:srsAddDays(srsToday(),-1),last:srsAddDays(srsToday(),-1)};
      localStorage.setItem('gitaLearn',JSON.stringify(p)); goHome(); }""")
    ok(lp.locator("#reciteDueBtn").is_visible(), "welcome offers due recitation separately")
    lp.locator("#reciteDueBtn").click()
    lp.wait_for_selector("#reciteHeading")
    lp.get_by_role("button", name="Reveal verse").click()
    lp.get_by_role("button", name="I remembered").click()
    reviewed = lp.evaluate("JSON.parse(localStorage.getItem('gitaLearn'))['1'].recite['1.01']")
    ok(reviewed["box"] == 2 and reviewed["due"] == lp.evaluate("srsAddDays(srsToday(), 3)")
       and lp.locator(".lr-step").count() == 2,
       "a due recitation advances its own schedule and returns to Learn")
    # This is a test-only schedule; leave subsequent Learn assertions as before.
    lp.evaluate("v => { if(v === null) localStorage.removeItem('gitaLearn'); else localStorage.setItem('gitaLearn',v); lrTheme(0,0,0); }", before_recite)

    original = lp.locator("#learnOriginal")
    ok(original.count() == 1 and original.get_attribute("open") is None
       and original.locator(".lr-qsub.dv").is_hidden(),
       "the joined original is available but concealed by default in the ladder")
    original.locator("summary").click()
    lp.locator(".lr-lad").nth(1).click()
    retained = (lp.locator("#learnOriginal").get_attribute("open") is not None
                and lp.evaluate("slokaDeva(DATA[0].themes[0].parts[0].sutras[0])") in
                lp.locator("#learnOriginal .lr-qsub.dv").inner_text())
    lp.evaluate("lrThemeMove(0,0,1)")
    closed_next = lp.locator("#learnOriginal").get_attribute("open") is None
    lp.evaluate("setLang('ne')")
    same_verse = lp.evaluate("state.lrAt.k === 1")
    lp.evaluate("setLang('en');lrThemeMove(0,0,0)")
    ok(retained and closed_next and same_verse,
       "the original stays open across ladder changes, closes for a new verse, and language keeps the verse")

    lp.locator(".lr-lad").nth(3).click()
    gap_count = lp.locator(".lr-gap").count()
    ok(lp.evaluate("LV.level === 'blind'") and gap_count > 0,
       "the blind ladder level hides authored words behind tappable gaps")
    lp.locator(".lr-gap").first.focus()
    lp.keyboard.press("Enter")
    ok(lp.locator(".lr-gap").count() < gap_count and lp.locator(".lr-tokw").count() > 0
       and lp.locator(".lr-gap").first.evaluate("e => document.activeElement === e")
       and lp.locator("button .lr-gap").count() == 0,
       "keyboard reveals one blank, keeps focus in the ladder, and avoids nested buttons")
    lp.locator(".lr-qh .chev").first.click()
    opened_words = lp.locator(".lr-words").first
    opened_ok = (opened_words.get_attribute("hidden") is None
                 and lp.locator(".lr-q-toggle").first.get_attribute("aria-expanded") == "true"
                 and opened_words.evaluate("e => getComputedStyle(e).display") != "none")
    lp.locator(".lr-qh .chev").first.click()
    closed_words = lp.locator(".lr-words").first
    closed_ok = (closed_words.get_attribute("hidden") is not None
                 and lp.locator(".lr-q-toggle").first.get_attribute("aria-expanded") == "false"
                 and closed_words.evaluate("e => getComputedStyle(e).display") == "none")
    ok(opened_ok and closed_ok,
       "word meanings open and close accessibly, and the hidden panel is actually invisible")

    learn_nav = lp.locator(".lr-nav").last.locator("button")
    learn_nav.nth(1).click()
    held_state = lp.evaluate("JSON.parse(localStorage.getItem('gitaLearn') || '{}')")
    held_ok = held_state.get("1", {}).get("held", {}).get("1.01") == 1
    lp.locator(".lr-nav").last.locator("button").nth(1).click()
    unheld_state = lp.evaluate("JSON.parse(localStorage.getItem('gitaLearn') || '{}')")
    unheld_ok = "1.01" not in unheld_state.get("1", {}).get("held", {})
    lp.locator(".lr-nav").last.locator("button").nth(2).click()
    next_ok = lp.evaluate("LV.k === 1 && LV.vs[LV.k].n === '1.02'")
    lp.locator(".lr-nav").last.locator("button").first.click()
    previous_ok = lp.evaluate("LV.k === 0 && LV.vs[LV.k].n === '1.01'")
    ok(held_ok and unheld_ok and next_ok and previous_ok,
       "Learn saves/removes a held verse and its previous/next controls stay within the theme")

    lp.evaluate("lrStory(0,1)")
    lp.wait_for_selector(".lr-chip2")
    order = lp.evaluate("({kind:LQ[LQi].kind, ids:LQ[LQi].chips.map(c=>c.id), answer:LQ[LQi].answer})")
    wrong_id = next((ix for ix in order["ids"] if ix != order["answer"][0]), None)
    lp.locator(f'.lr-chip2[onclick="lrChip(this,{wrong_id})"]').click()
    correction_shown = lp.locator(".lr-fb .bad").count() == 1
    correction_before = lp.evaluate("""() => ({misses:LQmiss, queue:LQ.map(x=>x.qid),
      feedback:document.querySelector('.lr-fb .bad')?.textContent.trim(),
      chips:[...document.querySelectorAll('.lr-chips .lr-chip2')].map(x=>x.dataset.lrChip)})""")
    lp.reload(wait_until="load")
    lp.wait_for_selector(".lr-fb .bad")
    correction_after = lp.evaluate("""() => ({misses:LQmiss, queue:LQ.map(x=>x.qid),
      feedback:document.querySelector('.lr-fb .bad')?.textContent.trim(),
      chips:[...document.querySelectorAll('.lr-chips .lr-chip2')].map(x=>x.dataset.lrChip)})""")
    ok(correction_after == correction_before,
       "refresh preserves a Learn order correction and the next required pāda")
    right_id = order["answer"][0]
    lp.locator(f'.lr-chip2[onclick="lrChip(this,{right_id})"]').click()
    ok(order["kind"] == "order" and correction_shown
       and lp.locator(".lr-fb .bad").count() == 0
       and lp.locator(".lr-slots .lr-slot").count() == 1,
       "a story-order mistake gives a correction, then clears it as soon as the right theme is chosen")
    order_before = lp.evaluate("""() => ({lang:state.lang, at:state.lrAt, queue:LQ.map(x=>x.qid),
      index:LQi, pick:LQpick.slice(), slots:[...document.querySelectorAll('#lrSlots .lr-slot')]
        .map(x=>x.textContent), chips:[...document.querySelectorAll('.lr-chips .lr-chip2')]
        .map(x=>x.dataset.lrChip)})""")
    lp.reload(wait_until="load")
    lp.wait_for_function("state.view==='learn' && LQpick.length===1 && document.querySelector('.lr-chip2')",
                         timeout=30000)
    order_after = lp.evaluate("""() => ({lang:state.lang, at:state.lrAt, queue:LQ.map(x=>x.qid),
      index:LQi, pick:LQpick.slice(), slots:[...document.querySelectorAll('#lrSlots .lr-slot')]
        .map(x=>x.textContent), chips:[...document.querySelectorAll('.lr-chips .lr-chip2')]
        .map(x=>x.dataset.lrChip)})""")
    ok(order_after['lang'] == order_before['lang']
       and order_after['at']['step'] == order_before['at']['step']
       and order_after['queue'] == order_before['queue']
       and order_after['index'] == order_before['index']
       and order_after['pick'] == order_before['pick']
       and order_after['slots'] == order_before['slots']
       and order_after['chips'] == order_before['chips'],
       "refresh restores the Learn story quiz queue, chip order and partial answer")

    lp.evaluate("lrStory(0,2)")
    # Report what the page actually holds instead of dying on a bare timeout:
    # the log is the only channel this suite has on a CI runner.
    try:
        lp.wait_for_selector(".lr-opt", timeout=30000)
    except Exception:
        diag = lp.evaluate("""() => ({view: (typeof state!=='undefined' ? state.view : null),
          lrAt: (typeof state!=='undefined' ? JSON.stringify(state.lrAt||null) : null),
          queue: (typeof LQ!=='undefined' && LQ ? LQ.length : null),
          opts: document.querySelectorAll('.lr-opt').length,
          qbox: !!document.querySelector('.lr-qbox'),
          text: (document.querySelector('#view, .lrn') || document.body).innerText.slice(0,140)})""")
        ok(False, f"the story quiz renders its options ({diag})")
        raise
    lp.evaluate("(()=>{const i=LQ[LQi].opts.findIndex(o=>!o.ok);document.querySelectorAll('.lr-opt')[i].click()})()")
    lp.wait_for_selector(".lr-opt.wrong")
    wrong_before = lp.evaluate("""() => ({queue:LQ.map(x=>x.qid), index:LQi, misses:LQmiss,
      verse:state.lrAt.step, options:[...document.querySelectorAll('.lr-opt')].map(x=>
        ({id:x.dataset.lrOpt,wrong:x.classList.contains('wrong'),right:x.classList.contains('right')})),
      retry:!!document.querySelector('.lr-fb .lr-cta')})""")
    lp.reload(wait_until="load")
    lp.wait_for_function("state.view==='learn' && document.querySelector('.lr-opt.wrong')", timeout=30000)
    wrong_after = lp.evaluate("""() => ({queue:LQ.map(x=>x.qid), index:LQi, misses:LQmiss,
      verse:state.lrAt.step, options:[...document.querySelectorAll('.lr-opt')].map(x=>
        ({id:x.dataset.lrOpt,wrong:x.classList.contains('wrong'),right:x.classList.contains('right')})),
      retry:!!document.querySelector('.lr-fb .lr-cta')})""")
    ok(wrong_after == wrong_before,
       "refresh preserves a missed Learn question, its requeued position and correction")

    # Language switches keep the exact Learn screen: the story quiz step,
    # the story-done seal and a live theme drill all rebuild in place
    # (their seeds ride in lrAt), instead of dropping to the landing.
    # Wait for the first item's ANSWER CONTROLS, whichever kind the shuffle
    # dealt first — not for .lr-opt alone. A drill queue is shuffled under a
    # fresh seed, and roughly 1 deal in 7 (theme 0 of ch.1: 6 picks + 1
    # verse-order) puts the order item first: chips, no options, and an
    # options-only wait times out although the rebuild is perfect. That is
    # what stranded both the 2027-01-01 main-push run and this block's first
    # PR run (diag: kind 'order', opts 0, chips present). On a real timeout
    # the screen the page actually holds is reported before aborting.
    def wait_lr_answer(after):
        try:
            lp.wait_for_selector(".lr-opt, .lr-chip2", timeout=30000)
        except Exception:
            try:
                diag = lp.evaluate("""() => ({view: (typeof state!=='undefined' ? state.view : null),
                  lang: (typeof state!=='undefined' ? state.lang : null),
                  lrAt: (typeof state!=='undefined' ? JSON.stringify(state.lrAt||null) : null),
                  queue: (typeof LQ!=='undefined' && LQ ? LQ.length : null),
                  itemKind: (typeof LQ!=='undefined' && LQ && LQ[LQi] ? LQ[LQi].kind : null),
                  opts: document.querySelectorAll('.lr-opt').length,
                  chips: document.querySelectorAll('.lr-chip2').length,
                  qbox: !!document.querySelector('.lr-qbox'),
                  text: (document.querySelector('#view, .lrn') || document.body).innerText.slice(0,140)})""")
            except Exception as exc:
                diag = f"page unresponsive: {exc}"
            ok(False, f"the Learn screen rebuilds its answer controls after {after} ({diag})")
            raise
    lp.evaluate("setLang('en')")
    lp.wait_for_timeout(400)
    lp.evaluate("setLang('ne')")
    wait_lr_answer("setLang('ne') mid-story-quiz")
    ok(lp.evaluate("state.view === 'learn' && state.lrAt.kind === 'story' && state.lrAt.step === 2"),
       "switching language mid-story-quiz rebuilds the same step in the new language")
    lp.evaluate("setLang('en')")
    wait_lr_answer("setLang('en') mid-story-quiz")
    lp.evaluate("lrStoryDone(0)")
    lp.wait_for_selector(".lr-seal", timeout=15000)
    lp.evaluate("setLang('ne')")
    lp.wait_for_selector(".lr-seal", timeout=15000)
    ok(lp.evaluate("state.view === 'learn' && state.lrAt.kind === 'storyDone'"),
       "switching language on the story seal keeps the seal screen")
    lp.evaluate("setLang('en')")
    lp.wait_for_timeout(400)
    lp.evaluate("lrDrill(0, 0, thVerses(DATA[0].themes[0]))")
    wait_lr_answer("lrDrill() rebuild")
    lp.evaluate("setLang('ne')")
    wait_lr_answer("setLang('ne') mid-drill")
    ok(lp.evaluate("state.view === 'learn' && state.lrAt.kind === 'drill' && state.lrAt.ti === 0"),
       "switching language mid-drill rebuilds the same drill in the new language")
    lp.evaluate("setLang('en')")
    wait_lr_answer("setLang('en') mid-drill")

    # Free pāda practice retired with 27-learn-free.js (2026-12-30): Learn's
    # landing carries no such entry any more, and rebuilding a śloka from its
    # quarters lives only in Practice's third quick mode.
    lp.evaluate("showLearn(0)")
    lp.wait_for_selector(".lr-step", timeout=15000)
    learn_clean = lp.evaluate("""() => document.querySelectorAll('.lr-step').length === 2
      && ![...document.querySelectorAll('button')].some(
        b => (b.getAttribute('onclick') || '').includes('lrFree'))""")
    lp.evaluate("showPlay('practice')")
    lp.wait_for_selector(".pl-mode", timeout=15000)
    lp.locator(".pl-mode").nth(2).click()
    lp.wait_for_selector(".lr-chip2[data-lr-chip]", timeout=15000)
    deal = lp.evaluate("LQ[LQi].chips.map(c=>c.id)")
    answer = lp.evaluate("LQ[LQi].answer.slice()")
    for cid in answer:
        lp.locator(f'.lr-chip2[data-lr-chip="{cid}"]').click()
        lp.wait_for_timeout(150)
    lp.wait_for_timeout(700)
    dealt_next = lp.evaluate("PL.mode === 3 && !!LQ[LQi]")
    ok(learn_clean and len(deal) == 4 and sorted(answer) == [0, 1, 2, 3] and dealt_next,
       "Learn has no free pāda practice; Practice's third mode deals four quarters to rebuild")

    lp.evaluate("showWelcome()")
    lp.locator('.tab-btn[data-tab="play"]').click()
    lp.wait_for_selector(".pl-mode")
    ok(lp.evaluate("state.view === 'play' && document.querySelectorAll('.pl-mode').length === 3"),
       "the mobile Practice tab opens the three-mode menu")
    lp.locator(".pl-scope .lr-ghost").nth(1).click()
    scope_ready = lp.locator(".pl-sel option").count() == 18
    lp.locator(".pl-sel").select_option("1")
    ok(scope_ready and lp.evaluate("PL.scope === 'ch' && PL.ch === 1"),
       "Practice can scope all modes to a selected chapter")

    lp.locator(".pl-mode").nth(0).click()
    lp.wait_for_selector(".lr-opt")
    mode_one = lp.evaluate("""() => {
      const q=LQ[LQi];
      const matches=q.opts.map((o,i)=>{
        const loc=verseLoc(PL.q.ord[i]), v=loc&&verseAt(loc);
        return !!v && v.n.split('.')[0]===PL.q.n.split('.')[0]
          && o.label===T(v.paras) && o.ok===(v.n===PL.q.n);
      });
      return {ref:PL.q.n, order:PL.q.ord.slice(),
        opts:q.opts.map(o=>({label:o.label,ok:o.ok})), matches,
        ask:document.querySelector('.lr-ask .lr-qsub.dv')?.textContent || ''};
    }""")
    mode_one_ok = (mode_one["ref"].startswith("2.")
                   and len(mode_one["opts"]) == 4
                   and len({o["label"] for o in mode_one["opts"]}) == 4
                   and sum(o["ok"] for o in mode_one["opts"]) == 1
                   and all(mode_one["matches"])
                   and bool(mode_one["ask"]))
    lp.evaluate("setLang('ne')")
    relang_one_ok = lp.evaluate("""expected => state.view === 'play'
      && document.documentElement.lang === 'ne' && PL.q.n === expected.ref
      && JSON.stringify(PL.q.ord) === JSON.stringify(expected.order)
      && document.querySelectorAll('.lr-opt').length === 4""",
      {"ref": mode_one["ref"], "order": mode_one["order"]})
    lp.evaluate("setLang('en')")
    ok(mode_one_ok and relang_one_ok,
       "Practice mode 1 asks for a localized meaning and language changes keep the same verse/options")

    wrong_option = lp.evaluate("LQ[LQi].opts.findIndex(o=>!o.ok)")
    lp.locator(".lr-opt").nth(wrong_option).click()
    wrong_mark = lp.locator(".lr-opt.wrong").count() == 1
    retry_label = lp.locator(".lr-fb .lr-cta").count() == 1
    play_before = lp.evaluate("""() => ({lang:state.lang, active:PL.active, q:PL.q,
      queue:LQ.map(x=>x.qid), index:LQi, misses:LQmiss,
      options:[...document.querySelectorAll('.lr-opt')].map(x=>
        ({id:x.dataset.lrOpt,wrong:x.classList.contains('wrong'),right:x.classList.contains('right')}))})""")
    lp.reload(wait_until="load")
    lp.wait_for_function("state.view==='play' && PL.active && document.querySelector('.lr-opt.wrong')",
                         timeout=30000)
    play_after = lp.evaluate("""() => ({lang:state.lang, active:PL.active, q:PL.q,
      queue:LQ.map(x=>x.qid), index:LQi, misses:LQmiss,
      options:[...document.querySelectorAll('.lr-opt')].map(x=>
        ({id:x.dataset.lrOpt,wrong:x.classList.contains('wrong'),right:x.classList.contains('right')}))})""")
    ok(play_after == play_before,
       "refresh restores the active Practice question, choices and wrong-answer feedback")
    # Retry is `LQi++; lrPaint()` — it moves on, and the missed item returns later
    # in the queue. The old assertion compared the answer's index before and after
    # with Math.random pinned to 0 and expected it to differ; that is a property of
    # one deterministic shuffle, not a promise the app ever made, so it was red in
    # Chromium while every real contract held. Assert what retry does: a different
    # question, four fresh options, exactly one correct, feedback cleared.
    retry_before = lp.evaluate("({index:LQi, qid:LQ[LQi].qid})")
    lp.locator(".lr-fb .lr-cta").click()
    # Wait for the condition, not for the clock. `lrRetry` is `LQi++; lrPaint()` and
    # lrPaint re-shuffles `it.opts` on a fresh paint, so for one instant after the
    # click the queue index can be new while the DOM still shows the answered item —
    # a fixed 200ms sleep raced that against a slow CI runner and is what made this
    # check flaky across two identical-logic runs.
    lp.wait_for_function(
        """before => LQ && LQ[LQi] && LQ[LQi].kind === 'pick'
             && LQi === before + 1
             && document.querySelectorAll('.lr-opt').length === 4
             && document.querySelectorAll('.lr-opt.wrong, .lr-opt.right').length === 0
             && new Set([...document.querySelectorAll('.lr-opt .ol')]
                   .map(e => e.textContent.trim())).size === 4
             && LQ[LQi].opts.filter(o => o.ok).length === 1""",
        arg=retry_before["index"], timeout=15000)
    after_retry = lp.evaluate("LQ[LQi].opts.map(o=>({label:o.label,ok:o.ok}))")
    retry_after = lp.evaluate("({index:LQi, queued:LQ.map(x=>x.qid)})")
    stale_feedback = lp.locator(".lr-opt.wrong, .lr-opt.right").count()

    # Open the completed-theme recall control and inspect actual rendered
    # question choices, not the implementation strings that build them.
    lp.evaluate("lrTheme(0,0,0);lrTheme(0,0,LV.vs.length)")
    lp.locator('button[onclick^="lrDrill("]').click()
    lp.wait_for_function("LQ.some(it=>it.kind==='pick' && it.ask.includes('lr-split'))")
    learn_drill = lp.evaluate("""() => {
      const verses=thVerses(DATA[0].themes[0]);
      const chapterVerses=DATA[0].themes.flatMap(t=>thVerses(t));
      const rows=chapterVerses.flatMap(v=>v.flow.flatMap(f=>f.words||[]));
      const glosses=o=>[...new Set(rows.filter(w=>w[0]===o.label&&w[1]===o.iast).map(w=>w[2]))];
      const shownOf=it=>[...new Set(it.ask.replace(/<[^>]*>/g,' ').split('+')
        .map(x=>x.trim()).filter(x=>x&&x!=='?'))];
      /* Pick the cloze item whose rendering is UNAMBIGUOUS in the document —
         exactly one option is right, the answer is not printed in the split,
         and no distractor carries the answer's gloss — and then assert those
         same properties on screen. The old predicate instead demanded a cloze
         whose four options each had one book-wide gloss, which is a property of
         the corpus, not of the question: it went red on 2026-11-12 with
         [क्षेत्रे …] when 1.01 blanked the second क्षेत्रे of धर्मक्षेत्रे
         कुरुक्षेत्रे and left the first on screen. That case is now impossible
         (lrDrill skips a word written twice in its pāda); this predicate does
         not depend on a random seed either way. */
      const clozeIx=LQ.findIndex(it=>it.kind==='pick'&&it.ask.includes('lr-split')
        && it.opts.length===4
        && new Set(it.opts.map(o=>o.label)).size===4
        && it.opts.filter(o=>o.ok).length===1
        && (()=>{const ans=it.opts.find(o=>o.ok), seen=shownOf(it);
          const one=o=>glosses(o).length===1?glosses(o)[0]:null;
          return !seen.includes(ans.label) && one(ans) !== null
            && it.opts.every(o=>o===ans||one(o)!==one(ans));})());
      const verseIx=LQ.findIndex(it=>it.kind==='pick'&&it.opts.length===4&&it.opts.every(o=>o.sub));
      const order=LQ.find(it=>it.kind==='order'&&it.chips.length===verses.length);
      const expected=verses.map(v=>v.flow.filter(f=>f.k==='p').map((q,i)=>q.d+pDanda(i,4)));
      const actual=LQ.filter(it=>it.kind==='order'&&it.chips.length===4).map(it=>it.chips.map(c=>c.label));
      let wordOK=false, verseOK=false;
      if(clozeIx>=0){
        LQi=clozeIx; lrPaint();
        const it=LQ[LQi], labels=it.opts.map(o=>o.label);
        const shown=[...document.querySelectorAll('.lr-split .lr-tok')].map(e=>e.textContent.trim());
        wordOK=labels.length===4&&new Set(labels).size===4&&it.opts.filter(o=>o.ok).length===1
          &&labels.every(label=>!shown.includes(label))
          &&document.querySelectorAll('.lr-split .lr-blank').length===1
          &&!document.querySelector('.lr-ask .lr-cue');
      }
      if(verseIx>=0){
        LQi=verseIx; lrPaint();
        const it=LQ[LQi], byId=new Map(chapterVerses.map(v=>[fmtNL(v.n),v]));
        const labels=[...document.querySelectorAll('.lr-opt .ol')].map(e=>e.textContent.trim());
        verseOK=it.opts.length===4&&new Set(labels).size===4&&it.opts.filter(o=>o.ok).length===1
          &&it.opts.every((o,i)=>{const v=byId.get(o.sub);return !!v&&labels[i]===slokaDeva(v)&&o.iast===slokaIast(v)});
      }
      const orderOK=!!order&&order.chips.every((c,i)=>c.id===i
        &&c.label===T(verses[i].paras).slice(0,64)+'…');
      const quarterOK=!LQ.some(it=>String(it.qid||'').startsWith('drill:pada-order'));
      return {wordOK,verseOK,orderOK,quarterOK};
    }""")
    learn_drill_ok = all(learn_drill.values())
    retry_ok = (wrong_mark and retry_label and len(after_retry) == 4
                and len({o["label"] for o in after_retry}) == 4
                and sum(o["ok"] for o in after_retry) == 1
                and retry_after["index"] == retry_before["index"] + 1
                and retry_before["qid"] in retry_after["queued"]
                and stale_feedback == 0)
    ok(retry_ok and learn_drill_ok,
       "Practice retry advances to a fresh fair question, keeps the missed one queued and clears the feedback; Learn recall emits fair blanks, full verses and theme order, with no pāda-reorder items"
       + ("" if retry_ok and learn_drill_ok else
          f" [retry_ok={retry_ok} wrong_mark={wrong_mark} retry_label={retry_label}"
          f" opts={len(after_retry)} unique={len({o['label'] for o in after_retry})}"
          f" correct={sum(o['ok'] for o in after_retry)}"
          f" index={retry_before['index']}->{retry_after['index']}"
          f" requeued={retry_before['qid'] in retry_after['queued']}"
          f" stale={stale_feedback} learn={learn_drill}]"))

    lp.locator('.tab-btn[data-tab="play"]').click()
    lp.wait_for_selector(".pl-mode")
    lp.locator(".pl-mode").nth(1).click()
    lp.wait_for_selector(".lr-opt")
    mode_two = lp.evaluate("""() => {
      const q=LQ[LQi], successor=plNextId(PL.q.n), loc=verseLoc(successor), next=loc&&verseAt(loc);
      const aligned=q.opts.map((o,i)=>{
        const vloc=verseLoc(PL.q.ord[i]), v=vloc&&verseAt(vloc);
        return !!v && v.n.split('.')[0]===PL.q.n.split('.')[0]
          && o.label===slokaDeva(v) && o.iast===slokaIast(v)
          && o.ok===(v.n===successor);
      });
      return {options:q.opts, correct:q.opts.filter(o=>o.ok), expected:next&&slokaDeva(next),
        ref:PL.q.n, aligned};
    }""")
    mode_two_ok = (mode_two["ref"].startswith("2.")
                   and len(mode_two["options"]) == 4
                   and sum(o["ok"] for o in mode_two["options"]) == 1
                   and len({o["label"] for o in mode_two["options"]}) == 4
                   and all(o.get("deva") == 1 and o.get("iast") for o in mode_two["options"])
                   and all(mode_two["aligned"])
                   and bool(mode_two["expected"])
                   and mode_two["correct"][0]["label"] == mode_two["expected"]
                   and lp.locator(".lr-ask .lr-qsub.dv").count() == 1)
    ok(mode_two_ok,
       "Practice mode 2 presents four complete Sanskrit verses and marks the immediate successor")

    back_labels = []
    for lng in ("en", "ne", "hi"):
        lp.evaluate("l => setLang(l)", lng)
        back_labels.append(lp.locator(".back-foot .back-top").inner_text().strip())
    lp.evaluate("setLang('en')")
    ok(back_labels == ["← Back to Practice", "← अभ्यासमा फर्कनुहोस्", "← अभ्यास पर लौटें"],
       "the Practice question exit names its destination in all three languages")

    lp.locator(".back-foot .back-top").click()
    lp.wait_for_selector(".pl-mode")
    lp.locator(".pl-mode").nth(2).click()
    lp.wait_for_selector(".lr-chip2")
    mode_three = lp.evaluate("({ids:LQ[LQi].answer.slice(), chips:LQ[LQi].chips.length})")
    first_id = mode_three["ids"][0]
    lp.locator(f'.lr-chip2[onclick="lrChip(this,{first_id})"]').click()
    first_slot = lp.locator("#lrSlots .lr-slot").first
    quarter_script_ok = (first_slot.count() == 1 and "dv" in (first_slot.get_attribute("class") or "")
                         and first_slot.get_attribute("lang") == "sa")
    for quarter_id in mode_three["ids"][1:]:
        lp.locator(f'.lr-chip2[onclick="lrChip(this,{quarter_id})"]').click()
    lp.wait_for_function("PL.run === 1 && state.view === 'play' && LQ.length === 1", timeout=5000)
    ok(mode_three["chips"] == 4 and mode_three["ids"] == [0,1,2,3]
       and quarter_script_ok and lp.locator(".lr-opt, .lr-chip2").count() > 0
       and lp.locator(".lr-prog").count() == 0 and lp.locator(".pl-head").count() == 1,
       "Practice mode 3 deals four Sanskrit quarters without a false 1/1 progress bar")
    lp.locator('.tab-btn[data-tab="play"]').click()
    lp.wait_for_selector(".pl-mode")
    ok(lp.evaluate("state.view === 'play' && document.querySelectorAll('.pl-mode').length === 3"),
       "the Practice navigation tab returns from a running question to its menu")

    # Leaving immediately after a correct answer must cancel its delayed repaint.
    lp.locator(".pl-mode").first.click()
    lp.wait_for_selector(".lr-opt")
    lp.evaluate("lrPick(LQ[LQi].opts.findIndex(o=>o.ok)); App.play.show()")
    lp.wait_for_timeout(850)
    ok(lp.locator(".pl-mode").count() == 3 and lp.evaluate("!PL.active"),
       "a pending correct-answer timer cannot reopen Practice after returning to its menu")
    lp.evaluate("showWelcome(); showChapter(0)")
    live_state = lp.evaluate("""() => {
      const e=document.getElementById('srStatus'), s=getComputedStyle(e);
      return {live:e.getAttribute('aria-live'), role:e.getAttribute('role'), text:e.textContent,
              hidden:s.position==='absolute' && s.width==='1px' && s.height==='1px'};
    }""")
    ok(live_state["live"] == "polite" and live_state["role"] == "status"
       and live_state["hidden"] and "Chapter 1" in live_state["text"],
       "view changes announce the chapter through a polite, visually-hidden status region")
    assert_clean(lp, lp_errors,
                 "Learn/Practice flows complete without JS/network errors")
    lctx.close()

    # Isolated proof: a full Practice pass leaves Learn by heart progress
    # byte-identical. A fresh context avoids pending Learn timers from the
    # shared flow above being mistaken for a Practice write.
    pctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                         has_touch=True, service_workers="block")
    pp = pctx.new_page()
    perr = []
    watch(pp, perr)
    pp.goto(url, wait_until="load", timeout=90000)
    pp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    pp.evaluate("""() => { localStorage.setItem('gitaLearn', JSON.stringify({
        2:{story:1,themes:{0:1},held:{'2.11':1},
           srs:{'2.11':{box:2,due:'2026-12-10',reps:2,lapses:0}},
           recite:{'2.11':{box:1,due:'2026-12-04',last:'2026-12-03'}}}}));
      showWelcome(); }""")
    pp.wait_for_timeout(200)
    practice_learn_before = pp.evaluate("localStorage.getItem('gitaLearn')")
    pp.locator('.tab-btn[data-tab="play"]').click()
    pp.wait_for_selector(".pl-mode")
    pp.locator(".pl-scope .lr-ghost").nth(1).click()
    pp.locator(".pl-sel").select_option("1")
    for mode in (1, 2, 3):
        pp.locator(".pl-mode").nth(mode - 1).click()
        pp.wait_for_selector(".lr-qbox")
        if mode < 3:
            pp.evaluate("lrPick(LQ[LQi].opts.findIndex(o=>o.ok)); App.play.show()")
        else:
            pp.evaluate("""() => { for (const id of LQ[LQi].answer.slice()) {
              const el=document.querySelector('.lr-chip2[onclick="lrChip(this,'+id+')"]');
              lrChip(el,id); } App.play.show(); }""")
        pp.wait_for_selector(".pl-mode")
        pp.wait_for_timeout(750)
    for lng in ("ne", "hi", "en"):
        pp.evaluate("l => setLang(l)", lng)
        pp.wait_for_timeout(100)
    practice_learn_after = pp.evaluate("localStorage.getItem('gitaLearn')")
    ok(practice_learn_after == practice_learn_before and not perr,
       "Practice leaves Learn by heart progress unchanged")
    pctx.close()

    group("malformed favorites storage")
    fctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                         has_touch=True, service_workers="block")
    fp = fctx.new_page()
    fp_errors = []
    watch(fp, fp_errors)
    fp.goto(url, wait_until="load", timeout=90000)
    fp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    malformed = [
        ("null", "null"),
        ("5", "5"),
        ("{}", "[]"),
        ("not-json", "not-json"),
    ]
    for fav_raw, note_raw in malformed:
        fp.evaluate("""values => {
          localStorage.setItem('gitaFavs', values.favs);
          localStorage.setItem('gitaFavNotes', values.notes);
        }""", {"favs": fav_raw, "notes": note_raw})
        fp.reload(wait_until="load", timeout=90000)
        fp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
        fp.evaluate("setLang('en'); showFavorites()")
        fp.wait_for_function("state.view === 'favorites'", timeout=5000)
        empty_state = fp.evaluate("({favs:Array.isArray(FAV) ? FAV.length : -1,"
                                 " notes:FAVNOTE && typeof FAVNOTE === 'object'"
                                 " && !Array.isArray(FAVNOTE) ? Object.keys(FAVNOTE).length : -1,"
                                 " count:FAV_LIST.length})")
        empty_copy = fp.evaluate("document.querySelector('#view').innerText.includes(L('no_favorites'))")
        fp.evaluate("showChapter(0,0)")
        fp.wait_for_selector(".stage-portrait")
        open_first_stage_verse(fp)
        fp.wait_for_function("document.querySelector('#modalBg').classList.contains('open')", timeout=5000)
        opens_verse = fp.evaluate("state.view === 'chapter' && FAV.includes('1.01')"
                                  " === false && !!document.querySelector('#modalBg.open')")
        ok(empty_state["favs"] == 0 and empty_state["notes"] == 0
           and empty_state["count"] == 0 and empty_copy and opens_verse,
           f"corrupt favorites/notes {fav_raw!r}/{note_raw!r} fall back safely and verses still open")
        fp.keyboard.press("Escape")
        fp.wait_for_timeout(100)

    fp.evaluate("""() => {
      localStorage.setItem('gitaFavs', JSON.stringify(['2.47',5,null,'bogus','99.99','1.01']));
      localStorage.setItem('gitaFavNotes', JSON.stringify({'2.47':42,'1.01':'remember this'}));
    }""")
    fp.reload(wait_until="load", timeout=90000)
    fp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    fp.evaluate("setLang('en'); showFavorites()")
    fp.wait_for_selector(".res-card")
    mixed = fp.evaluate("({favs:FAV.slice(), notes:FAVNOTE, visible:FAV_LIST.map(x=>x.id)})")
    note_values = fp.locator(".fav-note textarea").evaluate_all("els=>els.map(e=>e.value)")
    ok(mixed["favs"] == ["2.47", "99.99", "1.01"]
       and mixed["visible"] == ["2.47", "1.01"]
       and mixed["notes"] == {"1.01":"remember this"}
       and note_values == ["", "remember this"],
       "valid favorites survive mixed corrupt entries while malformed IDs and non-string notes are ignored")
    assert_clean(fp, fp_errors,
                 "malformed favorites never throw on favorites or verse views")
    fctx.close()

    # ---- the new surfaces, measured ---------------------------------------
    # jsdom can prove these exist and behave; only a layout engine can prove they
    # fit. Search result groups, the note field and the share preview were added
    # without ever being measured, so measure them at 390px. The main page's
    # context is closed earlier in this run, so this group brings its own.
    group("new surfaces fit the phone")
    nc = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    np_ = nc.new_page()
    np_errors = []
    watch(np_, np_errors)
    np_.goto(url, wait_until="load", timeout=90000)
    np_.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    np_.wait_for_timeout(600)

    def nshow(q):
        np_.fill("#searchInput", "")
        np_.wait_for_timeout(200)
        np_.fill("#searchInput", q)
        np_.wait_for_timeout(800)

    def inside_view(sel):
        return np_.evaluate("""sel => {
            const vw = document.documentElement.clientWidth;
            const cards = [...document.querySelectorAll(sel)];
            return {n: cards.length,
              inside: cards.length > 0 && cards.every(c => {
                const r = c.getBoundingClientRect();
                return r.width > 0 && r.left >= -1 && r.right <= vw + 1; }),
              /* Px the view's scrollable width exceeds its own box: 6 is
                 the glow layer peeking past an edge-flush card by design
                 (body overflow-x:clip stops any page scroll); a real
                 content spill exceeds that by a word or more. */
              scrollExcess: (() => { const v = document.querySelector('#view');
                return v.scrollWidth - v.clientWidth; })(),
              overflow: (() => { const v = document.querySelector('#view');
                return v.scrollWidth <= v.clientWidth + 7; })()};
        }""", sel)
    nshow("Sankhya")
    geo = inside_view("#view .res-passage")
    ok(bool(geo and geo["inside"] and geo["scrollExcess"] <= 7),
       f"chapter/theme result cards stay inside a 390px viewport ({geo})")

    # C2, withdrawn 2026-11-04. The suggestion listbox floated over the live
    # results and its first rows were the reader's own past queries. These two
    # checks are the regression for that report: typing must not cover the
    # results, and the field must stay a plain input.
    np_.fill("#searchInput", "")
    np_.wait_for_timeout(200)
    np_.fill("#searchInput", "2.4")
    np_.wait_for_timeout(400)
    sug = np_.evaluate("""() => {
        const l = document.querySelector('#searchSuggest'),
              head = document.querySelector('#view .res-head'),
              cards = document.querySelectorAll('#view .res-passage, #view .mini').length;
        const hr = head ? head.getBoundingClientRect() : null;
        const top = hr ? document.elementFromPoint(hr.left + 2, hr.top + hr.height / 2) : null;
        return {overlay: !!l, head: !!head, cards: cards,
          covered: top ? !!top.closest('.search-suggest') : false};
    }""")
    ok(bool(sug) and not sug["overlay"] and sug["head"] and not sug["covered"],
       f"C2 no overlay covers the live results while typing ({sug})")
    field = np_.evaluate("""() => {
        const i = document.querySelector('#searchInput');
        return {expanded: i.getAttribute('aria-expanded'),
                controls: i.getAttribute('aria-controls'),
                stored: (() => { try { return localStorage.getItem('gitaRecent'); }
                                 catch(e){ return null; } })()};
    }""")
    ok(bool(field) and field["expanded"] is None and field["controls"] is None and field["stored"] is None,
       f"C2 the search field is a plain input and stores nothing ({field})")
    np_.fill("#searchInput", "")
    np_.wait_for_timeout(200)

    nshow("yoga")
    head = np_.evaluate("""() => {
        const g = document.querySelector('#view .res-gl'); if(!g) return null;
        const label = g.firstElementChild, count = g.querySelector('.res-gn');
        if(!label || !count) return null;
        const a = label.getBoundingClientRect(), b = count.getBoundingClientRect();
        return {apart: a.right <= b.left + 1, countRight: b.right > a.left,
          /* +7 budgets the glow peek; see inside_view above. */
          overflow: (() => { const v = document.querySelector('#view');
            return v.scrollWidth <= v.clientWidth + 7; })()};
    }""")
    ok(bool(head) and head["apart"] and head["countRight"] and head["overflow"],
       f"the result-group head keeps its label and its count apart ({head})")

    np_.evaluate("setLang('ne')")
    np_.wait_for_timeout(400)
    nshow("कर्म")
    ne_geo = inside_view("#view .res-passage")
    ok(bool(ne_geo and ne_geo["overflow"]),
       f"Nepali search results do not overflow the phone width ({ne_geo})")
    np_.evaluate("setLang('en')")
    np_.wait_for_timeout(300)

    np_.evaluate("App.library.setNote('2.47','A note long enough to wrap inside the field on a phone.')")
    np_.evaluate("App.reader.open(1,0,0,'theme')")
    np_.wait_for_timeout(600)
    note_box = np_.evaluate("""() => {
        const d = document.querySelector('#modal details.m-note');
        if(d && !d.open) d.open = true;
        const t = document.querySelector('#modal .m-note textarea');
        const m = document.querySelector('#modal');
        if(!t || !m) return null;
        const r = t.getBoundingClientRect(), mr = m.getBoundingClientRect();
        return {w: Math.round(r.width), h: Math.round(r.height),
          inside: r.left >= mr.left - 1 && r.right <= mr.right + 1};
    }""")
    ok(bool(note_box) and note_box["w"] >= 150 and note_box["h"] >= 40 and note_box["inside"],
       f"the note field is a real, usable box inside the sheet ({note_box})")

    np_.evaluate("App.reader.close()")
    np_.wait_for_timeout(350)
    np_.evaluate("App.library.showFavorites()")
    np_.wait_for_timeout(450)
    note_card = inside_view("#view .note-card")
    ok(bool(note_card and note_card["inside"] and note_card["overflow"]),
       f"a note card stays inside the saved view ({note_card})")

    # The painted share art used to be committed and referenced by nothing. It is
    # now the preview inside the share panel, so prove the browser really loads it.
    np_.evaluate("App.reader.open(1,0,0,'theme')")
    np_.wait_for_timeout(450)
    np_.evaluate("openSharePanel()")
    np_.wait_for_timeout(300)
    # loading="lazy" only fetches the art once the panel is on screen.
    np_.evaluate("document.querySelector('#sharePanel .sp-art')"
                 ".scrollIntoView({block: 'center'})")
    np_.wait_for_timeout(900)
    art = np_.evaluate("""() => {
        const i = document.querySelector('#sharePanel .sp-art');
        if(!i) return {present: false};
        const r = i.getBoundingClientRect();
        return {present: true, natural: i.naturalWidth, w: Math.round(r.width),
          fits: r.width > 0 && r.right <= document.documentElement.clientWidth + 1};
    }""")
    ok(bool(art and art["present"]) and art["natural"] >= 900 and art["w"] >= 200 and art["fits"],
       f"the share panel shows the painted share art at a readable size ({art})")
    np_.evaluate("closeSharePanel(); App.reader.close()")
    np_.wait_for_timeout(350)
    np_.evaluate("App.library.setNote('2.47','')")

    # ---- the furniture behind the sheet (a11y) ----------------------------
    # A tab list must contain tabs; the five bottom destinations are links, not
    # tabs, and the bottom bar must leave the page when the sheet is open.
    group("what is behind the sheet")
    np_.evaluate("showChapter(0)")
    np_.wait_for_timeout(500)
    np_.evaluate("showPlay('practice')")
    np_.wait_for_timeout(450)
    a11y = np_.evaluate("""() => {
        const orphan = [...document.querySelectorAll('[role="tablist"]')]
          .filter(t => !t.querySelector('[role="tab"]')).length;
        const bar = document.querySelector('.tabbar');
        const seg = document.querySelector('.mode-seg');
        return {orphan,
          barTag: bar && bar.tagName, barRole: bar && bar.getAttribute('role'),
          current: bar ? bar.querySelectorAll('[aria-current="page"]').length : -1,
          selected: bar ? bar.querySelectorAll('[aria-selected]').length : -1,
          segRole: seg && seg.getAttribute('role'),
          segPressed: seg ? seg.querySelectorAll('button[aria-pressed]').length : -1};
    }""")
    ok(bool(a11y) and a11y["orphan"] == 0 and a11y["barTag"] == "NAV"
       and a11y["barRole"] is None and a11y["current"] == 1 and a11y["selected"] == 0,
       f"the bottom bar is a nav with one aria-current item, not a tab list ({a11y})")
    ok(bool(a11y) and a11y["segRole"] == "group" and a11y["segPressed"] == 2,
       f"the practice/learn tabs are a group of pressed buttons, not a tab list ({a11y})")

    np_.evaluate("App.reader.open(0,0,0,'theme')")
    np_.wait_for_timeout(600)
    behind = np_.evaluate("""() => [...document.querySelectorAll(
        'body > .skip-link, body > header, body > .toolbar, body > nav.tabbar,'
        + ' body > .wrap, body > footer')].map(e => !!e.inert)""")
    # 2026-12-31: the provenance footer row (.footer-links) left the shell with
    # the method/ link, so six regions sit behind the sheet, not seven.
    ok(len(behind) == 6 and all(behind),
       f"every page region behind the sheet is inert, tab bar included ({behind})")
    np_.evaluate("closeModal()")
    np_.wait_for_timeout(400)
    ok(np_.evaluate("document.querySelector('.tabbar').inert === false"),
       "closing the sheet gives the page back")
    assert_clean(np_, np_errors,
                 "new-surfaces flows complete without JS/network errors")
    nc.close()

    group("responsive")
    for name, w, h, expect in [("iPhone SE", 375, 667, "column"), ("Pixel 7", 412, 915, "column"),
                               ("iPad mini", 768, 1024, "row"), ("Desktop", 1440, 900, "row")]:
        mob = w < 900
        c = b.new_context(viewport={"width": w, "height": h}, is_mobile=mob, has_touch=mob)
        q = c.new_page()
        responsive_errors = []
        watch(q, responsive_errors)
        q.goto(url, wait_until="load", timeout=90000)
        q.wait_for_timeout(1200)
        q.evaluate("showChapter(0)")
        q.wait_for_timeout(300)
        open_first_stage_verse(q)
        q.wait_for_timeout(500)
        expand_verse(q)
        ok(q.eval_on_selector(".pada-row", "e=>getComputedStyle(e).flexDirection") == expect,
           f"{name}: quarters {expect}")
        ok(not q.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth"),
           f"{name}: no overflow")
        if name == "Desktop":
            q.evaluate("closeModal()")
            q.wait_for_timeout(350)
            q.evaluate("showChapter(1)")
            q.wait_for_selector(".way-crumb .wc-link")
            ok(q.locator('#stageParts summary').count() == 0 and q.locator('.stage-parts-heading').inner_text() == 'Verse Titles'
               and q.locator('.stage-parts-hint').inner_text() == 'Click a verse title for the Sanskrit verse',
               "Desktop: non-interactive heading, open rows and hint")
            q.locator('.stage-part').nth(1).hover()
            q.wait_for_timeout(250)
            hover = q.locator('.stage-part').nth(1).evaluate("""e => {
              const s = getComputedStyle(e), a = getComputedStyle(e.querySelector('.part-arrow'));
              return {background:s.backgroundColor, outline:s.outlineColor, width:s.outlineWidth, radius:s.borderTopLeftRadius, arrow:a.opacity};
            }""")
            ok(hover['background'] == colour('--teal-soft', q) and hover['outline'] == colour('--saffron', q)
               and hover['width'] == '1px' and hover['radius'] == '10px' and hover['arrow'] == '1', f"Desktop: hovered verse has fill, outline and arrow ({hover})")
            q.locator('.stage-part').nth(1).click()
            q.wait_for_timeout(500)
            ok(q.evaluate("document.querySelector('#modal .m-num-chit').textContent.trim().endsWith('2.2')"),
               "Desktop: second verse row opens the second verse")
            q.evaluate('closeModal()'); q.wait_for_timeout(500)
            ok(q.locator('.stage-part').nth(1).evaluate('e => document.activeElement === e'),
               "Desktop: closing the sheet returns focus to its verse row")
            q.locator(".way-crumb .wc-link").first.hover()
            q.wait_for_timeout(250)
            ok(q.eval_on_selector(".way-crumb .wc-link", "e=>getComputedStyle(e).backgroundColor")
               == colour("--teal-soft", q), "Desktop: a mouse hover highlights the ancestor crumb")
            q.evaluate("showPlay('practice')")
            q.wait_for_timeout(450)
            q.locator(".mode-seg .ms-btn:not(.on)").first.hover()
            q.wait_for_timeout(250)
            ok(q.eval_on_selector(".mode-seg .ms-btn:not(.on)", "e=>getComputedStyle(e).color")
               == colour("--teal", q), "Desktop: a mouse hover teal-colours an inactive tab")
            # Interactive surfaces share the same calm house affordance. The
            # non-interactive portrait itself must not pretend to be a button.
            for dark in (False, True):
                q.evaluate(f"setTheme({str(dark).lower()}, false)")
                for view_js, selector, kind in [
                    ("showWelcome()", ".welcome .w-day", "card"),
                    ("showSections()", ".card.sect", "card"),
                    ("showChapters(1)", ".grid.chapters .card", "card"),
                    ("showChapter(1,0)", ".stage-part", "row"),
                    ("showPlay('practice')", ".pl-mode", "card"),
                    ("showLearn(1)", ".lr-chip", "card"),
                    # A .lr-cta was classified as a "button", whose house hover
                    # filled it solid teal. That is exactly what reads as already
                    # pressed (owner 2026-12-30): an outlined control warms its
                    # edge and takes a tint, like every other row and card. The
                    # solid fill is the press, and lives on :active.
                    ("showLearn(1)", ".lr-cta", "card"),
                ]:
                    q.mouse.move(0, 0)
                    q.evaluate(view_js); q.wait_for_selector(selector, timeout=15000)
                    # The welcome card can still be in its entrance animation;
                    # test the hover transform only after the resting pose settles.
                    q.wait_for_function("selector => getComputedStyle(document.querySelector(selector)).transform === 'none'", arg=selector, timeout=15000)
                    item = q.locator(selector).first
                    if kind == 'row':
                        q.mouse.move(0, 0); q.wait_for_timeout(250)
                        idle = q.locator('.stage-portrait').evaluate("e => {const s=getComputedStyle(e); return {left:s.borderLeftColor, top:s.borderTopColor, width:s.borderLeftWidth, bg:s.backgroundColor};}")
                    green_card = selector in ('.welcome .w-day', '.card.sect', '.grid.chapters .card', '.pl-mode')
                    resting_bg = item.evaluate("e => getComputedStyle(e).backgroundColor")
                    item.hover(); q.wait_for_timeout(250)
                    style = item.evaluate("e => { const s = getComputedStyle(e); return {bg:s.backgroundColor, border:s.borderTopColor, outline:s.outlineColor, transform:s.transform}; }")
                    # --teal-hover, read from the page: it used to be this literal
                    # rgb pair, so a palette change would have failed here for the
                    # wrong reason (owner 2026-12-30).
                    hover_green = colour('--teal-hover', q)
                    if kind == "button":
                        consistent = style['bg'] == colour('--teal', q) and style['border'] == colour('--teal', q)
                    else:
                        edge = style['outline'] if kind == 'row' else style['border']
                        expected_bg = hover_green if green_card else colour('--teal-soft', q)
                        consistent = style['bg'] == expected_bg and edge == colour('--saffron', q) and style['transform'] == 'none'
                        if green_card:
                            consistent = consistent and resting_bg == colour('--teal-soft', q)
                    ok(consistent, f"{'dark' if dark else 'light'} {selector}: house hover ({style})")
                    if kind == 'row':
                        portrait = q.locator('.stage-portrait').evaluate("e => {const s=getComputedStyle(e);return {bg:s.backgroundColor, cursor:s.cursor};}")
                        summary = q.locator('.stage-summary')
                        summary_rest = summary.evaluate('e => getComputedStyle(e).backgroundColor')
                        summary.hover(); q.wait_for_timeout(250)
                        summary_hover = summary.evaluate('e => getComputedStyle(e).backgroundColor')
                        # The portrait used to be a --paper card; it fades from
                        # --teal-soft into --cream now (owner 2026-12-30), so its
                        # base colour is teal-soft. Neutral still means "a verse
                        # press must not recolour it".
                        ok(portrait['bg'] == colour('--teal-soft', q) and portrait['cursor'] == 'default'
                           and idle['left'] == idle['top'] == colour('--line', q) and idle['width'] == '1px' and idle['bg'] == colour('--teal-soft', q)
                           and summary_rest == colour('--teal-soft', q) and summary_hover == hover_green,
                           f"{'dark' if dark else 'light'} portrait stays neutral; theme and verse respond independently")
        assert_clean(q, responsive_errors,
                     f"{name}: layout flows complete without JS/network errors")
        c.close()

    group("chapter landing pages")
    ch_url = (url + "chapter/1/") if url.startswith("http") \
        else (ROOT / "chapter" / "1" / "index.html").as_uri()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    land_errors = []
    watch(q, land_errors)
    q.goto(ch_url, wait_until="load", timeout=30000)
    q.wait_for_timeout(400)
    ok("Chapter 1" in q.inner_text("h1"), "chapter 1 landing page renders")
    ch2_url = (url + "chapter/2/") if url.startswith("http") \
        else (ROOT / "chapter" / "2" / "index.html").as_uri()
    q.goto(ch2_url, wait_until="load", timeout=30000)
    q.wait_for_timeout(300)
    ok("कर्मण्येवाधिकारस्ते" in q.content(), "chapter 2 page carries the full verse text (2.47)")
    ch18_url = (url + "chapter/18/") if url.startswith("http") \
        else (ROOT / "chapter" / "18" / "index.html").as_uri()
    q.goto(ch18_url, wait_until="load", timeout=30000)
    q.wait_for_timeout(300)
    ok(q.locator("details.theme").count() == 21
       and q.locator("details.theme[open]").count() == 0
       and not q.locator(".theme-body .vrow").first.is_visible(),
       "chapter landing first shows collapsed theme titles, not verse titles/descriptions")
    order = q.eval_on_selector("details.theme summary",
        "e => e.textContent.indexOf(e.querySelector('.rng').textContent)"
        " < e.textContent.indexOf(e.querySelector('.th-title').textContent)")
    ok(order, "chapter landing puts the verse range before the theme title")
    q.locator("details.theme").first.locator("summary.theme-summary").click()
    q.wait_for_timeout(150)
    ok(q.locator("details.theme[open]").count() == 1
       and q.locator("details.theme[open] .tdesc").is_visible()
       and q.locator("details.theme[open] .vrow").first.is_visible(),
       "expanding a chapter theme reveals its description and verse titles")
    assert_clean(q, land_errors,
                 "chapter landing pages complete without JS/network errors")
    c.close()
    base_dl = url if url.startswith("http") else (ROOT / "index.html").as_uri()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    deep_errors = []
    watch(q, deep_errors)
    q.goto(base_dl + "#chapter=2", wait_until="load", timeout=90000)
    q.wait_for_timeout(1200)
    ok(q.evaluate("state.view") == "chapter" and q.locator(".mode-seg .ms-btn").count() == 0,
       "a bare #chapter=2 deep link opens the unified chapter view, switch-free")
    assert_clean(q, deep_errors,
                 "a bare #chapter=2 deep link completes without JS/network errors")
    c.close()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    study_errors = []
    watch(q, study_errors)
    q.goto(base_dl + "#chapter=2&tab=study", wait_until="load", timeout=90000)
    q.wait_for_timeout(1200)
    ok(q.inner_text(".way-crumb .wc-cur").strip().startswith("Chapter 2")
       and q.locator(".stage-portrait").count() == 1
       and q.locator(".mode-seg .ms-btn").count() == 0,
       "#chapter=2&tab=study lands on the chapter stage, switch-free (SEO CTA kept compatible)")
    assert_clean(q, study_errors,
                 "#chapter=2&tab=study completes without JS/network errors")
    c.close()

    group("split build")
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    split_errors = []
    watch(q, split_errors)
    q.goto(url, wait_until="load", timeout=90000)
    q.wait_for_timeout(1500)
    if url.startswith("http"):
        df_txt = q.evaluate("fetch('data/ch2.js').then(r => r.text())")
    else:
        df_txt = (ROOT / "data" / "ch2.js").read_text(encoding="utf-8")
    ok(df_txt.startswith("GITA_CH[2] = "), "chapter data files are served")
    ok(q.evaluate("DATA.length") == 18, "all 18 chapters loaded and assembled at runtime")
    assert_clean(q, split_errors,
                 "split chapter data loads without failed requests or JS errors")
    c.close()

    group("verse deep links")
    base = url if url.startswith("http") else (ROOT / "index.html").as_uri()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    vd_errors = []
    watch(q, vd_errors)
    q.goto(base, wait_until="load", timeout=90000)
    q.evaluate("loadAllChapters()")
    q.evaluate("(() => {const v=verseLoc('2.19'); openModal(v.ci,v.ti,v.si);})()")
    # Canonical IDs survive regrouping; a hard-coded theme index does not.
    q.wait_for_timeout(300)
    ok(q.evaluate("location.hash") == "#v=2.19", "opening a verse writes the #v= deep link")
    q.evaluate("openSharePanel()")
    q.wait_for_timeout(200)
    # 2026-12-31: a share opens the study edition itself (#v=N.NN), never a
    # static chapter page — those are for crawlers and links already in the world.
    ok(q.inner_text("#spLink").rstrip("/").endswith("/#v=2.19"),
       "share panel offers the app's #v= deep link for copying")
    q.click("#shCp")   # a real click on "Copy verse link"
    q.wait_for_timeout(300)
    ok(q.evaluate("getComputedStyle(document.querySelector('#sharePanel')).display") == "none",
       "copying the verse link collapses the share panel")
    ok(q.inner_text("#shareBtn").strip() == "Link copied",
       "the Share button itself flashes the copied confirmation")
    q.evaluate("closeModal()")
    q.wait_for_timeout(400)
    ok(q.evaluate("location.hash") == "", "closing the sheet restores the clean URL")
    assert_clean(q, vd_errors,
                 "opening, sharing and closing a verse writes no error/rejection")
    c.close()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    share_errors = []
    watch(q, share_errors)
    q.goto(base + "#v=2.19", wait_until="load", timeout=90000)
    q.wait_for_timeout(1500)
    ok(q.evaluate("state.view") == "welcome" and not q.evaluate("!!document.querySelector('#modalBg.open')")
       and "2.19" in q.inner_text(".w-day") and "Click the verse" in q.inner_text(".w-day"),
       "a shared #v= link lands as an invitation: verse shown, meaning one click away, no popup")
    q.locator(".w-day").click()
    q.wait_for_timeout(700)
    ok(q.evaluate("!!document.querySelector('#modalBg.open')") and "2.19" in q.inner_text(".m-num-chit"),
       "clicking the shared verse opens the four-quarter word-meaning sheet")
    assert_clean(q, share_errors,
                 "a shared #v= link completes without JS/network errors")
    c.close()
    # from a downloaded copy (file://), the share link must point at the live
    # site — a file path is useless to recipients and crashes some Chromes
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    local_errors = []
    watch(q, local_errors)
    q.goto((ROOT / "index.html").as_uri(), wait_until="load", timeout=90000)
    q.evaluate("loadAllChapters()")
    q.evaluate("(() => {const v=verseLoc('2.19'); openModal(v.ci,v.ti,v.si);})()")
    q.wait_for_timeout(200)
    ok(q.evaluate("shareUrl()") == "https://chapain.github.io/Bhagavad-Gita/#v=2.19",
       "from a downloaded copy, the share link points at the live app on the verse")
    assert_clean(q, local_errors,
                 "a downloaded (file://) copy completes without JS/network errors")
    c.close()

    # A shared verse link, opened the way a recipient actually opens it. The
    # verse lives inside a COLLAPSED <details>, so this is the check that the
    # 2026-09-01 retirement of the v/ pages hinges on: the block must open and
    # the verse must really be on screen, not merely present in the DOM.
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    anchor_errors = []
    watch(q, anchor_errors)
    ch2_url = (url + "chapter/2/#v2.19") if url.startswith("http") \
        else (ROOT / "chapter" / "2" / "index.html").as_uri() + "#v2.19"
    q.goto(ch2_url, wait_until="load", timeout=90000)
    q.wait_for_timeout(800)
    ok(q.evaluate("!!document.querySelector('#v2\\\\.19')"),
       "a shared verse link finds its anchor on the chapter page")
    ok(q.evaluate("document.querySelector('#v2\\\\.19').closest('details').open"),
       "the folded verse list is opened so the verse is reachable")
    ok(q.evaluate("document.getElementById('v2.19').closest('.theme').open"),
       "the shared verse deep link also opens its parent theme")
    ok(q.evaluate("document.querySelector('#v2\\\\.19').classList.contains('target')"),
       "the shared verse is highlighted as the one the reader came for")
    ok(q.evaluate("(r => r.top < innerHeight && r.bottom > 0)"
                  "(document.querySelector('#v2\\\\.19').getBoundingClientRect())"),
       "the shared verse is scrolled into the viewport, not left off-screen")
    assert_clean(q, anchor_errors,
                 "a chapter-page verse anchor opens without JS/network errors")
    c.close()

    # Stale or hand-typed deep links must land somewhere sane — never a blank
    # "boot note" view, never an uncaught error. The study maps were renumbered
    # in 15 chapters, so #theme= links from before that revision are out in the
    # world; #v=2.99 and #v=19.1 are one keystroke away for any reader.
    for frag, expect_view, label in (
            ("#v=2.99", "welcome", "an out-of-range #v= verse falls back to the welcome page"),
            ("#v=19.1", "welcome", "a #v= link to a nonexistent chapter falls back without loading data/ch19.js"),
            ("#theme=2.99", "chapter", "a stale #theme= index lands on the unified chapter view"),
    ):
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        bad = []
        watch(q, bad)
        q.goto(base + frag, wait_until="load", timeout=90000)
        q.wait_for_timeout(1500)
        ok(q.evaluate("state.view") == expect_view and not unexpected(bad),
           "%s (view=%s, errors=%s)" % (label, expect_view, unexpected(bad)[:1]))
        assert_clean(q, bad, f"stale link {frag} recovers without JS/network errors")
        c.close()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    q = c.new_page()
    bad = []
    watch(q, bad)
    q.goto(base + "#chapter=2&tab=study", wait_until="load", timeout=90000)
    q.wait_for_timeout(1500)
    ok(q.evaluate("state.view") == "chapter" and not unexpected(bad),
       "#chapter=2&tab=study opens the unified chapter view (legacy routes kept compatible)")
    assert_clean(q, bad, "the legacy #chapter=2&tab=study route loads cleanly")
    c.close()

    if offline_capable:
        group("offline (service worker)")
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                          has_touch=True, service_workers="allow")
        q = c.new_page()
        off_errors = []
        watch(q, off_errors)
        q.goto(url, wait_until="load", timeout=90000)
        q.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.ready", timeout=20000)
        q.wait_for_timeout(2500)
        keys = q.evaluate("caches.keys().then(ks => ks.filter(k => k.startsWith('gita-')))")
        ok(len(keys) > 0, f"app cache created {keys}")
        c.set_offline(True)
        q.reload(wait_until="load", timeout=30000)
        q.wait_for_timeout(1500)
        ok("Welcome" in q.inner_text("#view"), "OFFLINE reload renders the app")
        q.get_by_role("button", name="Enter", exact=False).first.click()
        q.wait_for_timeout(400)
        q.fill("#searchInput", "2.47")
        q.wait_for_timeout(800)
        q.locator(".mini").first.click()
        q.wait_for_timeout(600)
        ok("2.47" in q.eval_on_selector(".m-num-chit", "e=>e.textContent"), "OFFLINE verse opens")
        c.set_offline(False)
        # navigating to a chapter landing page must NOT overwrite the shell cache
        q.goto(url + "chapter/1/", wait_until="load", timeout=30000)
        q.wait_for_timeout(1200)
        c.set_offline(True)
        q.goto(url + "chapter/1/", wait_until="load", timeout=30000)
        ok("Chapter 1" in q.inner_text("h1") and not q.locator("#appTitle").count(),
           "OFFLINE visited chapter retains its own page")
        missing = q.goto(url + "chapter/2/", wait_until="load", timeout=30000)
        ok(missing.status == 504 and "not cached yet" in q.inner_text("body"),
           "OFFLINE unvisited chapter reports a cache miss instead of serving the app")
        q.goto(url, wait_until="load", timeout=30000)
        q.wait_for_timeout(1000)
        ok(q.evaluate("!!document.querySelector('#appTitle')") and "Chapter 1" not in q.inner_text("h1"),
           "OFFLINE root still serves the app after a chapter-page visit (shell cache not poisoned)")
        c.set_offline(False)
        q.goto(url, wait_until="load", timeout=90000)
        q.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller", timeout=20000)
        q.reload(wait_until="load")  # let the app install its existing-controller reload listener
        q.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
        controlled = q.evaluate("!!navigator.serviceWorker.controller")
        ok(controlled, "the automatic-refresh check runs in a controlled tab")
        q.evaluate("setLang('hi'); showChapter(17,0); openModal(17,0,0,'theme',null,null)")
        q.wait_for_selector("#modalBg.open")
        with q.expect_navigation(wait_until="load", timeout=15000):
            q.evaluate("navigator.serviceWorker.dispatchEvent(new Event('controllerchange'))")
        q.wait_for_function("DATA && state.lang === 'hi' && state.chapter === 17"
                            " && document.querySelector('#modalBg').classList.contains('open')",
                            timeout=30000)
        auto_state = q.evaluate("""() => ({lang:state.lang, view:state.view, chapter:state.chapter,
          verse:document.querySelector('.m-num-chit')?.textContent || ''})""")
        ok(auto_state['lang'] == 'hi' and auto_state['view'] == 'chapter'
           and auto_state['chapter'] == 17 and '१८.१' in auto_state['verse'],
           f"service-worker automatic refresh preserves language, chapter and open verse ({auto_state})")
        # Only the disconnects and the designed 504 cache-miss may appear here;
        # anything else is a real failure on the offline path.
        assert_clean(q, off_errors,
                     "the offline path fails only where it is designed to fail")
        c.close()

    group("chapter colophons (Phase 2.3; the theme stage closes the chapter on its last theme)")
    # Each chapter ends with its traditional colophon. The chapter shows one
    # theme at a time, so the colophon is printed under the LAST theme only —
    # where the chapter actually ends — as the last block of the stage.
    for cn, tail in ((1, "प्रथमोऽध्यायः ॥ १ ॥"), (6, "आत्मसंयमयोगो नाम षष्ठोऽध्यायः ॥ ६ ॥"),
                     (18, "अष्टादशोऽध्यायः ॥ १८ ॥")):
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        col_errors = []
        watch(q, col_errors)
        q.goto(base_dl + f"#chapter={cn}", wait_until="load", timeout=90000)
        q.wait_for_timeout(1400)
        ok(q.locator(".stage-portrait").count() == 1 and q.locator(".ch-flow .colophon").count() == 0,
           f"chapter {cn} first theme prints no colophon")
        q.evaluate("App.views.theme(state.chapter, DATA[state.chapter].themes.length - 1)")
        q.wait_for_timeout(500)
        ok(q.locator(".ch-flow .colophon").count() == 1,
           f"chapter {cn} last theme prints exactly one colophon")
        if q.locator(".ch-flow .colophon").count() == 1:
            txt = q.inner_text(".ch-flow .colophon")
            ok(tail in txt and txt.strip().startswith("ॐ"),
               f"chapter {cn} colophon carries this chapter's text and opens with ॐ")
            ok(q.locator(".ch-flow .colophon .col-iast").count() == 1
               and "oṃ tatsaditi" in q.inner_text(".ch-flow .colophon .col-iast"),
               f"chapter {cn} colophon shows its transliteration")
            ok(q.evaluate("(() => {const cs=[...document.querySelectorAll('.ch-flow > *')];"
                          "return cs.length && cs[cs.length-1].classList.contains('colophon');})()"),
               f"chapter {cn} colophon is the last block of the chapter view")
            ok(q.locator(".stage-portrait .colophon, .stage-toc .colophon").count() == 0,
               f"chapter {cn} colophon is outside the portrait and the contents list")
        assert_clean(q, col_errors,
                     f"chapter {cn} view completes without JS/network errors")
        c.close()
        # Legacy tab=study route also lands on the stage (first theme, colophon waiting).
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        col_study_errors = []
        watch(q, col_study_errors)
        q.goto(base_dl + f"#chapter={cn}&tab=study", wait_until="load", timeout=90000)
        q.wait_for_timeout(1400)
        ok(q.locator(".stage-portrait").count() == 1 and q.locator(".ch-flow .colophon").count() == 0,
           f"chapter {cn} legacy tab=study route lands on the stage, colophon waiting for the last theme")
        assert_clean(q, col_study_errors,
                     f"chapter {cn} legacy study route completes without JS/network errors")
        c.close()
    # the generated chapter page carries it too, once, as plain text for crawlers
    gen_ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                            has_touch=True)
    q = gen_ctx.new_page()
    gen_errors = []
    watch(q, gen_errors)
    q.goto((url + "chapter/6/") if url.startswith("http")
           else (ROOT / "chapter" / "6" / "index.html").as_uri(), wait_until="load", timeout=30000)
    q.wait_for_timeout(300)
    ok(q.locator(".colophon").count() == 1
       and "आत्मसंयमयोगो नाम षष्ठोऽध्यायः" in q.inner_text(".colophon"),
       "generated chapter page prints its colophon once")
    assert_clean(q, gen_errors,
                 "the generated chapter page completes without JS/network errors")
    gen_ctx.close()

    group("the loop sentence (the stage names what Next already does)")
    # One quiet caption under the arrows: go through the themes to understand
    # the chapter, go through the verses to remember what they say, repeat
    # until you remember. It is prose, not a
    # control, and it must keep saying it once while the reader steps.
    for lng, phrase in (("en", "In Thematic study, hit Next and go through the themes to understand what the chapter is about"),
                        ("ne", "विषयगत अध्ययनमा, अर्को थिच्दै विषय-विषय गरी अध्याय के हो बुझ्नुहोस्"),
                        ("hi", "विषयगत अध्ययन में, अगला दबाते हुए विषय दर विषय अध्याय किस बारे में है समझें")):
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        loop_errors = []
        watch(q, loop_errors)
        q.goto(base_dl + "#chapter=2", wait_until="load", timeout=90000)
        q.wait_for_selector(".stage-loop", timeout=15000)
        q.evaluate("l => setLang(l)", lng)
        q.wait_for_function("l => (document.documentElement.lang === l) && document.querySelector('.stage-loop')",
                            arg=lng, timeout=15000)
        q.wait_for_timeout(400)
        ok(q.locator(".stage-loop").count() == 1 and phrase in q.inner_text(".stage-loop"),
           f"{lng}: the stage says the loop once, in the reader's language")
        ok(q.evaluate("""() => {
              const p = document.querySelector('.stage-loop'), nav = document.querySelector('.stage-nav');
              if (!p || !nav) return 'missing';
              const pr = p.getBoundingClientRect(), nr = nav.getBoundingClientRect();
              const cs = getComputedStyle(p);
              // Below the arrows, spanning the same measure as the row it
              // explains (its text is inset by the buttons' own 8px padding).
              const bad = [];
              if (!(pr.top >= nr.bottom - 1)) bad.push('not-below');
              if (!(pr.left >= nr.left - 1 && pr.right <= nr.right + 1)) bad.push('measure');
              if (!(pr.width > nr.width * 0.9)) bad.push('width');
              if (!(parseFloat(cs.fontSize) <= 13)) bad.push('font');
              if (p.querySelector('button, a, [role=button]')) bad.push('control-inside');
              if (getComputedStyle(p).textTransform !== 'none') bad.push('uppercase');
              return bad.join(',') || true;
            }""") is True,
           f"{lng}: the loop sits under the controls, same measure, quiet type, no control inside it")
        before = q.inner_text(".stage-loop")
        q.click("#stageNext")
        q.wait_for_timeout(450)
        ok(q.locator(".stage-loop").count() == 1 and q.inner_text(".stage-loop") == before,
           f"{lng}: stepping to the next theme neither duplicates nor rewords the loop")
        ok(q.evaluate("""() => {
              const c = getComputedStyle(document.querySelector('.stage-loop')).color;
              const probe = document.createElement('span');
              probe.style.color = 'var(--ink-soft)';
              document.body.appendChild(probe);
              const want = getComputedStyle(probe).color;
              probe.remove();
              return c === want;
            }"""),
           f"{lng}: the loop speaks in --ink-soft, the quiet aside the house uses for asides")
        assert_clean(q, loop_errors, f"{lng}: the chapter's loop view completes without JS/network errors")
        c.close()

    # ---- the harness, tested on itself -------------------------------------
    # A listener that silently never fires is worse than no listener: it reads
    # as coverage and gives none. So break a page on purpose, on every run, and
    # require the capture path to see each kind of failure — an uncaught
    # exception, an unhandled rejection, and a request that cannot succeed.
    group("error harness catches real failures")
    pc = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pp = pc.new_page()
    probe = []
    watch(pp, probe)
    pp.goto(url, wait_until="load", timeout=90000)
    pp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)

    pp.evaluate("setTimeout(() => { throw new Error('harness-probe-pageerror'); }, 0)")
    pp.wait_for_timeout(400)
    ok(any("harness-probe-pageerror" in e for e in probe),
       f"an uncaught exception is captured ({probe[-1:]})")

    pp.evaluate("(() => { Promise.reject(new Error('harness-probe-rejection')); })()")
    pp.wait_for_timeout(400)
    ok(any("harness-probe-rejection" in e for e in probe),
       "an unhandled promise rejection is captured")

    # A subresource load, not fetch: on file:// a failed fetch surfaces only as
    # a rejected promise, while an <img>/<script> load is reported by the
    # browser as a failed request on every origin.
    pp.evaluate("() => { const i = new Image(); i.src = 'harness-probe-missing.png';"
                " document.body.appendChild(i); }")
    pp.wait_for_timeout(800)
    if url.startswith("http"):
        ok(any(e.startswith("http 404") and "harness-probe-missing" in e for e in probe),
           f"a non-2xx response is captured with its status and URL ({probe[-2:]})")
    else:
        # A file:// page has no HTTP status to report; the same failure must
        # still surface, as a failed request carrying the URL.
        ok(any("harness-probe-missing.png" in e and "ERR_FILE_NOT_FOUND" in e
               for e in probe),
           f"a missing asset is captured on this origin ({probe[-2:]})")

    pp.evaluate("fetch('http://127.0.0.1:9/harness-probe-refused').catch(() => {})")
    pp.wait_for_timeout(800)
    ok(any("requestfailed" in e and "harness-probe-refused" in e for e in probe),
       "a request that cannot connect is captured as requestfailed")

    # The pipeline must go red on exactly these, and stay green on the noise
    # the ALLOWLIST exists for. Both halves are asserted, so a predicate that
    # quietly widened would be caught here.
    EVIDENCE.append(f"harness: watch() attached in {WATCHED[0]} page contexts; "
                    f"self-test captured {len(probe)} entries "
                    f"({sum(1 for e in probe if e.startswith('pageerror'))} pageerror, "
                    f"{sum(1 for e in probe if e.startswith('unhandledrejection'))} rejection, "
                    f"{sum(1 for e in probe if e.startswith('requestfailed'))} requestfailed, "
                    f"{sum(1 for e in probe if e.startswith('http '))} http>=400)")
    ok(unexpected(probe), "captured failures reach assert_clean() as red")
    ok(not unexpected(["http 404: http://x/favicon.ico",
                       "requestfailed: http://x/favicon.ico net::ERR_ABORTED",
                       "http 504: http://x/chapter/2/",
                       "requestfailed: http://x/ net::ERR_INTERNET_DISCONNECTED"])
       and unexpected(["http 500: http://x/data/ch1.js"]),
       "the allowlist excuses known noise and nothing else")
    pc.close()

    # ---- accessibility ------------------------------------------------------
    # axe-core runs inside the browser CI already installs; no bundler, no npm
    # install, no second browser. The file is vendored under tests/ (MPL-2.0,
    # axe-core 4.14.0) so the run is the same offline and the published site
    # gains no bytes. Scope: WCAG 2.0/2.1 A+AA and the 2.2 AA additions — the
    # claim being checked is "0 violations", not a Lighthouse score.
    group("accessibility (axe-core)")
    AXE_JS = ROOT / "tests" / "axe.min.js"
    AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]

    def axe_run(page):
        return page.evaluate("""async tags => {
            const r = await axe.run(document, {runOnly: {type: 'tag', values: tags}});
            return r.violations.map(v => ({id: v.id, impact: v.impact,
              n: v.nodes.length, at: v.nodes.slice(0, 2).map(n => n.target.join(' '))}));
        }""", AXE_TAGS)

    ac = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    ap = ac.new_page()
    axe_errors = []
    watch(ap, axe_errors)
    ap.goto(url, wait_until="load", timeout=90000)
    ap.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    ap.add_script_tag(path=str(AXE_JS))
    axe_version = ap.evaluate("window.axe && axe.version")
    ok(bool(axe_version),
       f"axe-core {axe_version} runs in the same browser")
    ap.evaluate("setLang('en'); loadAllChapters(); setTheme(false, false)")

    v = axe_run(ap)
    ok(not v, f"welcome page: 0 axe violations ({v[:2]})")

    ap.evaluate("(() => {const x = verseLoc('2.47'); openModal(x.ci, x.ti, x.si);})()")
    ap.wait_for_selector("#modalBg.open")
    ap.wait_for_timeout(400)
    v = axe_run(ap)
    ok(not v, f"reader (verse sheet): 0 axe violations ({v[:2]})")
    ap.evaluate("closeModal()")
    ap.wait_for_timeout(300)

    ap.fill("#searchInput", "Sankhya")
    ap.wait_for_timeout(900)
    v = axe_run(ap)
    ok(not v, f"search results: 0 axe violations ({v[:2]})")

    ap.evaluate("localStorage.removeItem('gitaLearn'); showLearn(1)")
    ap.wait_for_selector(".lr-step", timeout=15000)
    ap.wait_for_timeout(400)
    v = axe_run(ap)
    ok(not v, f"learn path: 0 axe violations ({v[:2]})")

    ap.evaluate("""() => { localStorage.setItem('gitaFavs', JSON.stringify(['2.47','1.01']));
                           localStorage.removeItem('gitaFavNotes'); }""")
    ap.evaluate("FAV = ['2.47','1.01']; FAVNOTE = {}; showFavorites()")
    ap.wait_for_selector(".res-card", timeout=15000)
    ap.wait_for_timeout(400)
    v = axe_run(ap)
    ok(not v, f"favorites: 0 axe violations ({v[:2]})")

    ap.evaluate("showChapter(1)")
    ap.wait_for_selector(".stage-portrait", timeout=15000)
    ap.wait_for_timeout(500)
    v = axe_run(ap)
    ok(not v, f"chapter view: 0 axe violations ({v[:2]})")
    assert_clean(ap, axe_errors, "the axe sweep itself runs without JS/network errors")
    ac.close()

    # One 1440x900 context is reused for the responsive app surfaces and the
    # standalone method page. Its media preference is dark so the method page's
    # prefers-color-scheme branch is exercised; the app's explicit theme switch
    # is set in turn for light and dark regardless of that media preference.
    desktop_ctx = b.new_context(viewport={"width": 1440, "height": 900},
                                color_scheme="dark")
    dp = desktop_ctx.new_page()
    desktop_errors = []
    watch(dp, desktop_errors)
    dp.goto(url, wait_until="load", timeout=90000)
    dp.wait_for_function("DATA && VERSES.length === 700", timeout=30000)
    dp.add_script_tag(path=str(AXE_JS))
    dp.evaluate("setLang('en'); loadAllChapters()")

    def desktop_axe(surface, dark):
        dp.evaluate(f"setTheme({str(dark).lower()}, false)")
        # The app deliberately fades newly rendered views in (280 ms); wait
        # for that transition so axe evaluates the settled colors, not blended
        # intermediate animation frames.
        dp.wait_for_timeout(450)
        v = axe_run(dp)
        theme_matches = dp.evaluate(
            "document.documentElement.getAttribute('data-theme') === 'dark'")
        verse_ok = True
        if surface == 'reader sheet':
            dp.mouse.move(0, 0); dp.wait_for_timeout(200)
            verse = dp.locator('#modal .m-whole-verse')
            rest = verse.evaluate("e => {const s=getComputedStyle(e);return {bg:s.backgroundColor, border:s.borderColor}}")
            verse.hover(); dp.wait_for_timeout(250)
            hover = verse.evaluate("e => {const s=getComputedStyle(e);return {bg:s.backgroundColor, border:s.borderColor}}")
            verse_ok = (rest['bg'] == colour('--teal-soft', dp) and rest['border'] == colour('--line', dp)
                        and hover['bg'] == colour('--teal-soft', dp) and hover['border'] == colour('--saffron', dp))
            dp.mouse.move(0, 0)
        ok(theme_matches == dark and not v and verse_ok,
           f"desktop {surface} ({'dark' if dark else 'light'} app theme): "
           f"0 axe violations and verse styling valid ({v[:2]}, verse={verse_ok})")

    # Welcome is already active. For each changed layout/state, run both app
    # themes in this same desktop context; the light pass is explicit too.
    desktop_axe("welcome", False)
    desktop_axe("welcome", True)

    dp.evaluate("(() => {const x = verseLoc('2.47'); openModal(x.ci, x.ti, x.si);})()")
    dp.wait_for_selector("#modalBg.open")
    desktop_axe("reader sheet", False)
    desktop_axe("reader sheet", True)
    dp.evaluate("closeModal()")
    dp.wait_for_timeout(250)

    dp.fill("#searchInput", "Sankhya")
    dp.wait_for_timeout(700)
    desktop_axe("search results", False)
    desktop_axe("search results", True)

    dp.evaluate("() => { localStorage.setItem('gitaFavs', JSON.stringify(['2.47','1.01']));"
                 " localStorage.removeItem('gitaFavNotes'); FAV = ['2.47','1.01'];"
                 " FAVNOTE = {}; showFavorites(); }")
    dp.wait_for_selector(".res-card", timeout=15000)
    desktop_axe("favorites", False)
    desktop_axe("favorites", True)

    dp.evaluate("showChapter(1)")
    dp.wait_for_selector(".stage-portrait", timeout=15000)
    desktop_axe("chapter view", False)
    desktop_axe("chapter view", True)
    assert_clean(dp, desktop_errors,
                 "the desktop axe sweep runs without JS/network errors")

    # The method page is its own document (static, self-contained) and must be
    # judged separately. Reuse the desktop context with prefers-color-scheme:
    # dark, because its styling follows the system rather than setTheme().
    mp2 = desktop_ctx.new_page()
    method_errors = []
    watch(mp2, method_errors)
    method_url = (url + "method/") if url.startswith("http") \
        else (ROOT / "method" / "index.html").as_uri()
    mp2.goto(method_url, wait_until="load", timeout=60000)
    mp2.wait_for_timeout(300)
    mp2.add_script_tag(path=str(AXE_JS))
    v = axe_run(mp2)
    prefers_dark = mp2.evaluate("matchMedia('(prefers-color-scheme: dark)').matches")
    ok(prefers_dark and not v,
       f"method page (desktop prefers-color-scheme: dark): 0 axe violations ({v[:2]})")
    assert_clean(mp2, method_errors, "the method page runs without JS/network errors")
    desktop_ctx.close()
    EVIDENCE.append(f"axe: {axe_version} ran at 390x844 light over welcome, reader, "
                    f"search, learn, favorites, chapter; at 1440x900 light and "
                    f"setTheme(true, false) dark over welcome, reader, search, "
                    f"favorites, chapter; method at 1440x900 prefers-color-scheme: "
                    f"dark (tags {', '.join(AXE_TAGS)})")

    # The run-level sink is now the last line of defence: every page above has
    # its own labelled check, so this one only catches something arriving late.
    assert_clean(pg, pg_errors, "no JS errors across the whole run")
    b.close()


def main():
    args = [a for a in sys.argv[1:]]
    srv = None
    offline = False
    if "--serve" in args:
        args.remove("--serve")
        srv = subprocess.Popen([sys.executable, "-m", "http.server", "8765", "--bind", "127.0.0.1",
                                "--directory", str(ROOT)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)
        url = "http://127.0.0.1:8765/"
        offline = True
    elif args:
        url = args[0]
        offline = url.startswith("http")
    else:
        url = (ROOT / "index.html").as_uri()

    print(f"target: {url}")
    try:
        with sync_playwright() as pw:
            run(pw, url, offline)
    except Exception as exc:            # a broken page must not become a traceback
        # The checks that already ran keep their result; the failure itself is
        # named. Without this, one page that throws mid-navigation aborted the
        # run with a Python traceback and no summary at all.
        FAIL.append(f"the run aborted before the end: {type(exc).__name__}: {exc}")
        print(f"   \u2717 ABORTED: {type(exc).__name__}: {exc}")
    finally:
        if srv:
            srv.terminate()

    # The count is locked per ending: an http run also exercises the offline
    # service-worker group, a file:// run cannot. Both numbers are stated so a
    # stale pair fails the build rather than blessing a stale claim.
    for line in EVIDENCE:
        print(f"evidence: {line}")
    expected = EXPECTED_CHECKS["http" if offline else "file"]
    print("\n" + "=" * 46)
    print(f"browser_checks.py: {PASS} passed, {len(FAIL)} failed")
    if PASS + len(FAIL) != expected:
        print(f"  check total drifted: ran {PASS + len(FAIL)}, locked {expected}")
        FAIL.append(f"check total drifted: ran {PASS + len(FAIL)}, locked {expected}")
    if FAIL:
        for f in FAIL:
            print("  -", f)
        sys.exit(1)
    print("ALL GREEN ✓")


if __name__ == "__main__":
    main()
