#!/usr/bin/env python3
"""check_site_health.py — the faults found in the 2026-09-01 audit, locked shut.

This is the static publication audit: generated chapter pages, CSS, metadata,
offline assets, and other output contracts. App interactions (including
Learn/Practice, favorites storage, routing and accessibility announcements) belong
to browser_checks.py; chapter-data shape and types are enforced by source/schema.py.

Run:  python3 source/check_site_health.py      (from anywhere)
Exit code 1 on any failure, so build.py / rebuild.sh can gate on it.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_BASE = "https://chapain.github.io/Bhagavad-Gita"

errors = []
checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        errors.append(label)


def read(*parts):
    """Missing file must be a reported FAILURE, never a traceback: a crash
    hides every check after it, so one deleted artefact could mask the rest."""
    try:
        with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        errors.append(f"cannot read {os.path.join(*parts)}: {e}")
        return ""


def strip_noise(txt):
    """Drop base64 font payloads, CSS comments and HTML comments before any
    static scan. Without this, prose like "every rule keeps using var(--x)"
    inside an explanatory comment reads as a real undefined-variable use."""
    txt = re.sub(r"base64,[A-Za-z0-9+/=]+", "", txt)
    txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    return txt


# ---------------------------------------------------------------- 1. CSS vars
# The bug: chapter.css declared --soft while 12 rules asked for var(--ink-soft).
# Undefined custom properties fail silently — every muted line rendered at full
# ink on all 18 pages. No test resolves CSS, so nothing noticed.
css = read("chapter.css")
css_nofont = strip_noise(css)
defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", css_nofont))
used = set(re.findall(r"var\((--[a-z0-9-]+)", css_nofont))
undefined = sorted(used - defined)
ok(not undefined, f"chapter.css uses undefined custom properties: {undefined}")
# A set union is not enough: the light :root and the dark @media block are two
# INDEPENDENT palettes. If one of them drops a name the other still defines,
# the union stays complete while that theme silently loses the colour — which
# is exactly how --soft/--ink-soft survived. Check each block on its own.
blocks = re.findall(r":root\s*\{([^}]*)\}", css_nofont)
ok(len(blocks) >= 2, "chapter.css should declare a light and a dark palette")
for i, blk in enumerate(blocks):
    names = set(re.findall(r"(--[a-z0-9-]+)\s*:", blk))
    missing = sorted(used - names)
    ok(not missing, f"chapter.css palette #{i + 1} is missing {missing}")
# the app and the chapter pages must name the muted tone identically
ok("--ink-soft" in defined, "chapter.css must define --ink-soft (not --soft)")
ok("--soft:" not in css_nofont, "chapter.css must not reintroduce the --soft alias")

# 2026-12-31 — a reader who chose a theme in the app was dropped into whichever
# theme the device was in as soon as they opened a chapter page (the owner hit
# this: light in the app, dark on the page). Each static page now publishes the
# palette a second time on html[data-theme], which outranks :root, and reads the
# stored choice before the sheet paints. Check both halves, on every page.
_theme_blocks = re.findall(r'html\[data-theme="(light|dark)"\]\{([^}]*)\}', css_nofont)
ok(len(_theme_blocks) == 2, "chapter.css must publish both html[data-theme] palettes")
for _theme, _blk in _theme_blocks:
    _missing = sorted(used - set(re.findall(r"(--[a-z0-9-]+)\s*:", _blk)))
    ok(not _missing,
       f'chapter.css html[data-theme="{_theme}"] palette is missing {_missing}')
for _n in range(1, 19):
    _page = read("chapter", str(_n), "index.html")
    ok("getItem('gitaTheme')" in _page,
       f"chapter/{_n} must open in the reader's stored theme, not the device's")
ok(all(read("chapter", str(_n), "index.html").index("getItem('gitaTheme')")
       < read("chapter", str(_n), "index.html").index('href="../../chapter.css"')
       for _n in range(1, 19)),
   "the theme boot must run before chapter.css, or the page flashes the wrong theme")

# same audit on the app shell
idx = read("index.html")
idx_nofont = strip_noise(idx)
idx_def = set(re.findall(r"(--[a-z0-9-]+)\s*:", idx_nofont))
idx_used = set(re.findall(r"var\((--[a-z0-9-]+)", idx_nofont))
ok(not (idx_used - idx_def), f"index.html uses undefined vars: {sorted(idx_used - idx_def)}")

# A loaded font is not enough: overriding headings with Georgia/serif or
# system-ui/sans alone made localized titles blank on font-poor devices.
_font_stacks = re.findall(r"font-family\s*:\s*([^;{}\n]+);", idx_nofont)
_missing_deva = sorted({stack.strip() for stack in _font_stacks
                        if "Noto Serif Devanagari" not in stack
                        and stack.strip() not in {"inherit", "initial", "unset"}})
ok(not _missing_deva,
   f"all explicit app font stacks must include the bundled Devanagari face: {_missing_deva}")


# ------------------------------------------------- 2. one og:image, one card
# The bug: og:image and twitter:card were each declared TWICE with conflicting
# values. Crawlers take the first og:image, so the homepage previewed with the
# square icon while the 1200x630 dimensions described a different file.
def meta_values(txt, attr, key):
    return re.findall(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)"', txt)


for page, label in [(idx, "index.html")] + \
                   [(read("chapter", str(n), "index.html"), f"chapter/{n}") for n in range(1, 19)]:
    imgs = meta_values(page, "property", "og:image")
    cards = meta_values(page, "name", "twitter:card")
    ok(len(imgs) == 1, f"{label}: expected exactly 1 og:image, found {len(imgs)}")
    ok(len(cards) == 1, f"{label}: expected exactly 1 twitter:card, found {len(cards)}")
    ok(imgs == [f"{SITE_BASE}/icons/og-card.png"], f"{label}: og:image must be icons/og-card.png, got {imgs}")
    ok(cards == ["summary_large_image"], f"{label}: twitter:card must be summary_large_image")
    # the declared dimensions must describe the image actually referenced
    ok(meta_values(page, "property", "og:image:width") == ["1200"], f"{label}: og:image:width")
    ok(meta_values(page, "property", "og:image:height") == ["630"], f"{label}: og:image:height")
    # the card is a picture; without alt text it reaches screen readers and
    # link previews as an unnamed image (chapters carried none until 2026-10-15)
    ok(len(meta_values(page, "property", "og:image:alt")) == 1, f"{label}: og:image:alt")

# Interactive learning/play invariants are exercised against the rendered app
# in browser_checks.py. This script focuses on generated artifacts and static
# publication integrity rather than matching implementation source snippets.


# -------------------------- surfaces use the shared palette consistently
# The current design keeps card fills quiet (paper/cream) and reserves saffron
# and teal for accents, states and hover. Check that surfaces use the shared
# palette rather than hard-coded colours, and that the active quarter slot keeps
# its restrained teal hairline.
_SURFACES = (".card", ".theme", ".res-card", ".lr-step", ".lr-chip",
             ".lr-q", ".pl-mode", ".lr-word", ".lr-finis", ".lr-opt", ".lr-qbox",
             ".lr-chip2", ".lr-slot")
for _sel in _SURFACES:
    _body = " ".join(" ".join(m.split()) for m in
        re.findall(r"(?<![\w.-])" + re.escape(_sel) + r"\{[^}]*\}", idx_nofont, re.S))
    ok(_body != "", f"{_sel} must exist")
    _tok_body = _body
    if _sel == ".lr-step":
        # .lr-step IS .card now (owner 2026-12-30): its elements carry both
        # classes, so its palette comes from the .card rule.
        _tok_body += " ".join(re.findall(r"(?<![\w.-])\.card\{[^}]*\}", idx_nofont, re.S))
    # A nested region carries no fill of its own — it is marked by the teal-leaning
    # hairline — so the token list has to cover the tints as well as the surfaces.
    ok(any(f"var({token})" in _tok_body for token in
           ("--saffron", "--teal", "--paper", "--cream", "--teal-mid", "--teal-soft",
            "--teal-wash", "--line", "--saffron-soft")),
       f"{_sel} must use a shared palette token")
# --saffron-soft is too faint to carry a resting edge; it remains fine for fills.
ok("border-left:2px solid var(--saffron-soft)" not in idx
   and "border-left:3px solid var(--saffron-soft)" not in idx,
   "a resting brand edge must not use low-contrast --saffron-soft")
_slot_edge = re.search(r"\.lr-slot\{[^}]*border-left:2px solid var\(--teal\)", idx_nofont, re.S)
ok(_slot_edge is not None, "the quarter-slot state keeps its teal brand hairline")
_edges = re.findall(r"border-left:(\d)px solid var\(--(?:saffron|teal)\)", idx)
ok(all(int(w) <= 2 for w in _edges),
   f"the brand edge must stay a hairline; found widths {sorted(set(_edges))}")


# Drill retries and option correctness are exercised in browser_checks.py.


# ------------------------------------- the verdict is shown, not narrated
# Owner 2026-09-02: mark the chosen wrong answer in red with a cross, rather
# than printing "Not quite." underneath. A tick and a cross say it faster than
# prose, and in every language at once — so the feedback line now carries only
# what the reader CANNOT see: the right verse and its meaning.
ok('.lr-opt.right::after' in idx and '.lr-opt.wrong::after' in idx,
   "right and wrong options must carry a tick and a cross")
ok('content:"\\2713"' in idx and 'content:"\\2715"' in idx,
   "the marks must be a tick and a cross")
# Check inside the RULE, not the whole file: --danger-soft also appears in the
# palette definition, so a bare substring test passed with the fill removed.
# The shared ".lr-opt.right, .lr-opt.wrong{...}" rule matches a naive pattern
# first. Take the LAST .lr-opt.wrong{...} block, which is the standalone one.
_all_wrong = re.findall(r"\.lr-opt\.wrong\{[^}]*\}", idx_nofont, re.S)
_wr = type("M", (), {"group": lambda self, n=0: _all_wrong[-1]})() if _all_wrong else None
ok(_wr is not None, ".lr-opt.wrong must exist")
if _wr:
    ok("background:var(--danger-soft)" in _wr.group(0),
       "a wrong option needs a red wash, not just a red border")
    ok("opacity" not in _wr.group(0),
       "the wrong option must not be dimmed — the mistake is worth studying")
ok("color:var(--on-danger)" in idx,
   "the cross needs per-theme ink: white is only 3.14:1 on the dark theme's red")
ok("--danger-soft" in idx and "--on-danger" in idx,
   "both danger tokens must be defined in the palette")


# --------------------------------------- the question screen must not be bland
# Options were --paper on a --paper card with no band, so every boundary
# The ramp's top is its own token (--fade-top): the cards deepen on a phone
# while the flat fills that carry text keep a contrast-legal --teal-soft.
_FADE = ("linear-gradient(180deg, var(--fade-top) 0%, "
         "var(--fade-top) 34%, var(--cream) 100%)")
# Read whole rules: selector and body. A selector declared several times (or
# sharing a selector list, as .lr-qbox does with the other sheets in
# 55-green-surfaces) cannot be found by matching "<selector>{" alone.
_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
def _fades(sel):
    return any(_FADE in body and sel in sels for sels, body in _RULE.findall(idx))

# vanished and the screen went flat (owner 2026-09-01). It was a white sheet
# for a while; it carries the book glow outside, so since 2026-12-30 (owner) it
# fades into the page inside like every other glowing box. Options wear the
# question panel's wash (owner 2026-12-31): a page-coloured tint between the
# fade's stops, lifted by hairline and shadow — neither paper nor bare green.
# Aggregate every .lr-qbox block: the foundation book-pages registry carries
# a bare ".lr-qbox{ position:relative; }" that a first-match search would hit.
ok(_fades(".lr-qbox"), "the question card must fade into the page, not paint paper")
_op = re.search(r"\.lr-opt\{[^}]*\}", idx_nofont, re.S)
ok(_op is not None and "box-shadow" in _op.group(0),
   "options need a shadow to lift off the question card")
_ask = re.search(r"\.lr-ask\{[^}]*\}", idx_nofont, re.S)
ok(_ask is not None and "var(--teal-soft)" in _ask.group(0),
   "the prompt must wear its green band, marked as a prompt (owner 2026-12-30)")
ok("border-color:var(--danger)" in idx,
   "a wrong answer must read as wrong, not merely as a darker saffron")
_os = re.search(r"\.lr-opt \.os\{[^}]*\}", idx_nofont, re.S)
ok(_os is not None and "var(--saffron-text)" in _os.group(0),
   "the verse number under an option is a number — saffron like the rest")
# ------------------------------------------- hover must not stick on touch
# A :hover state persists after a tap on a phone, so the last thing touched
# keeps looking selected. The app already answers this with @media (hover:none)
# — but that block listed only the ORIGINAL components. The learn path and Practice
# were added later and never included, which is why their chips and cards
# stayed lit (owner 2026-09-01). Every learn/play hover must be cancelled there.
_hn = re.search(r"@media \(hover:none\)\{(.*?)\n  \}", idx_nofont, re.S)
ok(_hn is not None, "the touch block must exist")
if _hn:
    _blk = _hn.group(1)
    # Match on the HOVER SELECTOR, not the bare class name: a block that merely
    # mentions .lr-opt somewhere does not cancel .lr-opt:hover. The first
    # version of this check passed with the rule deleted.
    _hovered = set(re.findall(r"(\.(?:lr|pl)-[a-z0-9-]+(?:\.[a-z]+)?:hover)", idx_nofont))
    # This selector only reapplies teal to Sanskrit text already teal at rest;
    # it has no touch-only visual state to cancel.
    _dv_base = re.search(r"\.lr-chip2\.dv \.lr-t\{([^}]*)\}", idx_nofont)
    _dv_hover = re.search(r"\.lr-chip2\.dv:hover:not\(:disabled\)\{([^}]*)\}", idx_nofont)
    if (_dv_base and _dv_hover and
            {x.strip() for x in _dv_base.group(1).split(";") if x.strip()} ==
            {x.strip() for x in _dv_hover.group(1).split(";") if x.strip()}):
        _hovered.discard(".lr-chip2.dv:hover")
    _missing = sorted(x for x in _hovered if x not in _blk)
    ok(not _missing,
       f"these learn/play hovers stick on touch: {_missing}")
    # a cancelled hover needs an :active answer, or touch loses all feedback
    _active = set(re.findall(r"(\.(?:lr|pl)-[a-z0-9-]+)(?::active)", _blk))
    ok(len(_active) >= 6, f"touch needs :active feedback, found {len(_active)}")

# Practice's chrome must match the app's, like the learn path's does.
_plm = re.search(r"\.pl-mode\{[^}]*\}", idx_nofont, re.S)
ok(_plm is not None, ".pl-mode must exist")
if _plm:
    for _p in ("background:var(--paper)", "border-radius:16px", "padding:16px 18px", "box-shadow"):
        ok(_p in _plm.group(0), f".pl-mode must match .card on {_p}")
_pls = re.search(r"\.pl-sel\{[^}]*\}", idx_nofont, re.S)
ok(_pls is not None and "color:var(--teal)" in _pls.group(0)
   and "padding:8px 16px" in _pls.group(0),
   ".pl-sel must match .tool-btn geometry and colour")


# Learn drills, free practice and all three Practice modes are tested through user-visible
# browser interactions in browser_checks.py.


# Learn exits and chapter-return navigation are exercised in browser_checks.py.
# The drill's chrome must match the app's, or it reads as a bolted-on quiz.
for _h in re.findall(r"\.lr-cta:hover\{([^}]*)\}", idx):
    ok("background:var(--teal)" not in _h,
       "an outlined CTA must not fill solid on hover — that is the pressed state")
_cta = re.search(r"\.lr-cta\{[^}]*\}", idx_nofont, re.S)
ok(_cta is not None, ".lr-cta must exist")
if _cta:
    for _p in ("font-size:.85rem", "padding:8px 16px", "font-weight:700"):
        ok(_p in _cta.group(0), f".lr-cta must match .tool-btn on {_p}")
_ghost = re.search(r"(?m)^[ \t]*\.lr-ghost\{[^}]*\}", idx_nofont, re.S)
ok(_ghost is not None and "color:var(--teal)" in _ghost.group(0),
   ".lr-ghost must use the app's teal, like .tool-btn")
# .lr-qbox is deliberately --cream so the --paper options read as raised cards
# on top of it (owner: "all black and white, too bland"). Only .lr-step, which
# IS a .card (same class list, owner 2026-12-30), must match .card exactly —
# by literally wearing it: the paper fill and shadow come from the .card rule
# (.lr-step then lays its permanent teal-soft resting wash over the paper).
for _sel in (r"\.lr-step",):
    _m = re.search(_sel + r"\{[^}]*\}", idx_nofont, re.S)
    ok(_m is not None, f"{_sel} must exist")
    if _m:
        _card = re.search(r"(?<![\w.-])\.card\{[^}]*\}", idx_nofont, re.S)
        ok(_card is not None and "var(--paper)" in _card.group(0),
           f"{_sel} must use --paper like .card")
        ok("'card lr-step'" in idx and _card is not None and "box-shadow" in _card.group(0),
           f"{_sel} must carry .card's shadow")


# --------------------------------------------- verse ranges read as numbers
# Theme ranges and story references use the quieter --ink-soft tone in the
# current design. Lock that choice in both the app shell and chapter pages.
for _sel, _want in ((r"\.th-flow h3 \.rng", "--ink-soft"),
                    (r"\.lr-thread \.rg", "--ink-soft")):
    _m = re.search(_sel + r"\{[^}]*\}", idx_nofont, re.S)
    ok(_m is not None, f"index.html must style {_sel}")
    if _m:
        ok(f"color:var({_want})" in _m.group(0), f"{_sel} must use the current range tone")
for _sel, _tone in ((r"ol\.themes \.rng", "--ink-soft"),
                    (r"h2\.th \.rng", "--saffron-text")):
    _m = re.search(_sel + r"\{[^}]*\}", css, re.S)
    ok(_m is not None, f"chapter.css must style {_sel}")
    if _m:
        ok(f"var({_tone})" in _m.group(0), f"{_sel} must use the chapter-page range tone")

# Welcome-screen content is covered by rendered browser checks; UI key parity
# is validated from the structured dictionaries/document tests.


# ------------------------------------------------------ chrome consistency
# The theme toggle sits beside the language pills and intentionally shares their
# hover wash and light foreground so the SVG icon stays visible.
_lb = re.search(r"\.lang-btn:hover\{([^}]*)\}", idx_nofont)
_tb = re.search(r"\.theme-btn:hover\{([^}]*)\}", idx_nofont)
ok(_lb is not None and _tb is not None, "both hover rules must exist")
if _lb and _tb:
    norm = lambda d: {p.strip() for p in d.split(";") if p.strip()}
    ok(norm(_lb.group(1)) == norm(_tb.group(1)),
       f"theme-btn hover must match lang-btn hover exactly "
       f"(lang={sorted(norm(_lb.group(1)))} theme={sorted(norm(_tb.group(1)))})")
ok("background:var(--chip-hover)" in (_tb.group(1) if _tb else ""),
   "the theme button must share the language controls' hover wash")
# the sun/moon glyph is stroke:currentColor, so its hover foreground must stay explicit
# --hdr-ink is the cream that reads on the header. It is a token now because
# the header stays dark in BOTH themes; the literal it replaced looked
# theme-aware (it happens to equal --on-accent in light) but was really the one
# colour that must not follow the theme (owner 2026-12-30).
ok("color:var(--hdr-ink)" in (_tb.group(1) if _tb else ""),
   "theme-btn hover must set the header cream (--hdr-ink) for its icon")

# ---- a control inside the reader sheet owns no surface of its own -----------
# Two owner reports (2026-12-30, from screenshots) were the SAME fault at two
# sizes: a --paper block dropped into a green one. The word-gloss peek painted
# --paper inside the --teal-wash word panel, and the A-/A+ pill painted --paper
# between two outline-only neighbours in the sheet toolbar. Inside a green
# surface a disclosure is marked by a rule and by content arriving, and a
# control is marked by its hairline -- never by a change of surface, which reads
# as a hole punched in the card.
_wp = re.search(r"\.wpeek\{([^}]*)\}", idx)
ok(_wp is not None and "--paper" not in _wp.group(1),
   "the word-gloss peek must not paint --paper inside the green word panel")
ok(".modal .size-ctl{ background:transparent; }" in idx,
   "the sheet's A-/A+ pill must be a ghost control, not a white --paper island")

# ...and the three buttons in that one row must answer a hover the same way.
# The moon used to hover saffron-soft while the language control hovered
# teal-soft, two buttons apart in the same row.
_lang_hov = re.findall(r"\.m-lang-btn:hover\{([^}]*)\}", idx)
_theme_hov = re.findall(r"\.reader-theme-btn:hover\{([^}]*)\}", idx)
ok(any("--teal-soft" in h for h in _lang_hov)
   and any("--teal-soft" in h for h in _theme_hov),
   "the sheet's language and theme controls must share one hover (--teal-soft)")

# The portal cards fade into the page the way the theme portrait does. A flat
# green fill is the old look and one edit away in 55-green-surfaces.css, so pin
# the gradient and, with it, the family the three of them belong to.
_portal = re.findall(r"([^{}]*html \.grid\.sections > \.card[^{}]*)\{([^}]*)\}", idx)
ok(any(_FADE in body for _, body in _portal),
   "the three ways, the chapter list and the welcome day card must fade into the page")
# The glow outside is what makes a box one of the family, so the fade inside
# follows it: practice modes, the way's theme cards and the three learning
# sheets. Repeated rows (.res-card, .res-passage, .mini) stay flat on purpose —
# a gradient repeated down a column reads as a stripe, not as depth.
for _g in (".pl-mode", ".th-flow .theme", ".lr-step", ".lr-qbox", ".lr-sheet",
           ".lr-msheet"):
    ok(_fades(_g), f"{_g} carries the book glow, so it must fade into the page")
# ...and they must NOT also sit in the flat-green :is() lists. They did, and
# :is() takes its strongest argument's specificity, so a 3-class member made the
# whole rule beat the gradient while a 2-class member (.welcome .w-day) lost.
# Presence is the invariant; specificity decides silently otherwise.
ok(not re.search(r":is\([^)]*\.grid\.sections > \.card", idx),
   "the portal cards must not also be in the flat-green :is() list")
# The opened study guide is a disclosure, not a card: it takes a tint of the
# surface it opens on. It painted --paper, i.e. a white sheet on the welcome page.
_guide = " ".join(re.findall(r"\.welcome-guide\[open\]\{([^}]*)\}", idx))
ok(bool(_guide) and "var(--paper)" not in _guide,
   "the opened study guide must not paint paper")
# Nested panels inside those sheets must not paint paper either — a white box
# on a fading sheet is the same bug in a smaller size. --teal-wash sits between
# the fade's stops, so it reads as a panel against either end.
for _p in (".lr-ladder", ".lr-qsub", ".lr-split", ".lr-fb .nt"):
    _rules = re.findall(re.escape(_p) + r"\{([^}]*)\}", idx)
    ok(bool(_rules) and all("var(--paper)" not in r for r in _rules),
       f"{_p} is a panel inside a fading sheet, so it must not paint paper")
# The tiles inside those sheets are marked by their hairline and wear the
# panels' wash tint — never paper, and never the sheet's green showing through.
# They painted --paper, which put nine white
# rectangles inside one green card — and the same fault survived in the answer
# options, match buttons, ladder tiles, closed quarters and word tiles, plus
# the touch-hover resets that repainted paper after a tap (owner screenshot
# 2026-12-31). Every rule of these selectors is checked, hovers included: a
# resting-only pattern is exactly how the touch reset slipped through.
for _t in (".lr-chip", ".lr-chip2", ".lr-opt", ".lr-mbtn", ".lr-lad",
           ".lr-q", ".lr-word"):
    _rules = re.findall(r"(?<![\w-])" + re.escape(_t) + r"[^{}]*\{([^}]*)\}", idx)
    ok(bool(_rules) and all("var(--paper)" not in r for r in _rules),
       f"{_t} is a tile/region on a fading sheet, so no rule for it may paint paper")
# A word and its meaning are one entry and share a line. Stacked, a two-word
# speaker list filled a wide empty panel while the pada list below it stayed a
# compact one — the two never looked like the same thing.
_wrow = re.search(r"\.m-verse \.wrow\{([^}]*)\}", idx)
ok(_wrow is not None and "display:flex" in _wrow.group(1),
   "a word and its meaning must share a line")
# ...and so do the verse sheet's two surfaces, for the same reason.
for _sel in (r"\.m-whole-verse\{", r"\.m-verse-box-container\.expanded-mode #verseContent\.m-verse\{"):
    _rules = re.findall(_sel + r"([^}]*)\}", idx)
    ok(any("linear-gradient(180deg, var(--fade-top) 0%, var(--fade-top) 34%, "
           "var(--cream) 100%)" in r for r in _rules),
       "the verse sheet's surfaces must fade into the page like the portal cards")
# The expanded verse box wears the same book glow as every other card; without
# it the sheet's biggest surface is the only one with a cold edge.
ok(".m-verse-box-container.expanded-mode #verseContent.m-verse::before" in idx,
   "the expanded verse box must carry the book glow, like every other card")

# ---- a control owns no surface ---------------------------------------------
# Owner 2026-12-30, four screenshots, one fault: a --paper pill on a green or
# cream ground reads as a white sticker. It is invisible where it "works" (a
# paper pill on a paper ground is the ground) and wrong everywhere else. A
# control is marked by its hairline, its ink and its hover. A panel nested in a
# green ground is the same story: the pāda card was the last --paper slab in the
# verse sheet, a white page lying on a green field with a green well cut into it.
for _ctl in (".tool-btn", ".lr-cta", ".lr-ghost", ".m-lang-btn",
             ".reader-theme-btn", ".stage-btn", ".m-verse-back", ".pada-box",
             ".verse-expand-hint", ".wb-btn", ".mode-seg", ".srch-chip",
             ".bc-btn", ".size-ctl", ".stage-portrait", ".pl-sel"):
    for _rule in re.finditer(r"(?<![\w-])" + re.escape(_ctl) + r"[^{}]*\{([^}]*)\}", idx):
        ok("background:var(--paper)" not in _rule.group(1),
           f"{_ctl} must not paint --paper — a paper pill on a green or cream "
           f"ground is a white sticker")

# A toolbar button must read as a button at rest (owner 2026-12-31): bare ink
# on transparent read as plain text beside the search pill.
_tb = re.search(r"(?<![\w-])\.tool-btn\{([^}]*)\}", idx_nofont, re.S)
ok(_tb is not None and "background:var(--teal-wash)" in _tb.group(1)
   and "border:1px solid var(--line)" in _tb.group(1),
   "toolbar buttons must wear the wash pill + hairline at rest, like .pl-sel")

# The sheet's A-/A+ kept a saffron hover for months because its only hover rule
# lived in 00-foundation while the row was themed in 50-reader-shell — and the
# override written to fix it landed inside @media (hover:none), where no mouse
# can reach it. One row, one hover: every .size-ctl hover rule must be teal, and
# there must be at least one outside the touch block.
_size_hover = [m for m in re.finditer(r"\.size-ctl button:hover[^{]*\{([^}]*)\}", idx)]
ok(_size_hover, "the sheet's A-/A+ pill must declare a hover")
for _rule in _size_hover:
    ok("--saffron" not in _rule.group(1),
       "the sheet's A-/A+ hover must be teal like the rest of its row, not saffron")

# Phase 3.1: the "How would you like to receive this chapter?" caption is
# removed — with only two modes (Verses / Learn) the tab strip speaks for
# itself. The legacy .mode-lbl rule is gone intentionally; keep an empty
# placeholder so surrounding checks still line up.


# ------------------------------------------- verse titles: one voice, no gaps
# All 700 verse titles were Title Cased while the 222 theme titles are sentence
# case; and 86 leaned on a dangling pronoun or were too terse to mean anything
# alone, with 7 exact duplicates book-wide (owner 2026-09-02).
import json as _json
_vt = []
for _n in range(1, 19):
    _d = read("data", "ch%d.js" % _n)
    _obj = _json.loads(_d[_d.index("=") + 1:].rstrip().rstrip(";"))
    for _t in _obj["themes"]:
        for _p in _t["parts"]:
            _vt.append((_p["sutras"][0]["n"], _p["titles"]))
ok(len(_vt) == 700, f"expected 700 verse titles, found {len(_vt)}")
_en = [t["en"] for _, t in _vt]
ok(len(set(_en)) == len(_en),
   "verse titles must be unique book-wide, or two drill options render alike")
ok(all(t["en"] and t["ne"] and t["hi"] for _, t in _vt),
   "every verse title must exist in all three languages")
ok(max(len(t["en"]) for _, t in _vt) <= 54,
   "a verse title must stay short enough for a card")
# sentence case: at most a couple of Title Case survivors, all proper nouns
_tc = [n for n, t in _vt
       if len([w for w in t["en"].split(" ")[1:] if re.match(r"^[A-Z][a-z]{3,}$", w)]) >= 2]
ok(len(_tc) <= 10, f"verse titles should be sentence case; {len(_tc)} look Title Cased: {_tc[:5]}")


# View routing, theme disclosures, range-first headings and verse deep links
# are exercised against the app and generated chapter pages in browser_checks.py.


# --------------------------------- the shell must not inline fonts either
# chapter.css was de-base64'd on 2026-09-01, but index.html still inlined BOTH
# weights: 116 KB — 38% of the whole shell — for 85 KB of font, since base64
# inflates binary by 33%. The 400 weight was byte-identical to the .woff2
# already published beside it, so every visitor downloaded it twice. Inlining
# was justified as "no round-trip on first paint", but nothing renders until
# the whole document arrives, so it delayed first paint instead
# (owner 2026-09-02). Shell 305 KB -> 188 KB.
ok("base64," not in idx, "index.html must not inline any font as base64")
ok(idx.count('src:url("noto-deva-') == 2,
   "both Devanagari weights must be referenced as real files")
for _f in ("noto-deva-regular.woff2", "noto-deva-bold.woff2"):
    _p = os.path.join(ROOT, _f)
    ok(os.path.exists(_p), f"{_f} must be published at the site root")
    if os.path.exists(_p):
        with open(_p, "rb") as _fh:
            ok(_fh.read(4) == b"wOF2", f"{_f} must be a real woff2")
    ok(f"./{_f}" in read("sw.js"), f"{_f} must be precached, or offline loses it")
    ok(f'rel="preload" href="{_f}" as="font" type="font/woff2" crossorigin' in idx,
       f"{_f} must be preloaded in index.html <head>")
ok('<a href="#view" class="skip-link" id="skipLink">' in idx and ".skip-link{" in idx_nofont,
   "index.html must include a styled skip-to-content link targeting #view")
# Phase 3.1–3.3 (2026-10-16): raised from 250000 to 290000. The mobile
# overhaul adds ~17KB of useful UI (slim two-row header, bottom tabbar,
# m-head/m-menu/m-whole-verse hero, unified chapter view with theme
# headings + direct verse tap targets); the cap is to catch accidental
# bloat, not freeze UI evolution. Phase 2's explicit feature interfaces and
# session ownership bring the maintained baseline to about 293500 characters.
# Phase 5.4 (2026-10-19): data export/import adds ~17KB (backup UI + versioned
# JSON schema + merge logic); Phases A–E (2026-10-19): skip-link, font preloads,
# search v2 highlights/chips, spaced-repetition Learn (SRS + due inbox + streak),
# reader delight (copy verse text, print stylesheet, recent verses), and
# Book/FAQPage JSON-LD bring the maintained shell cap to 350000 characters.
# 2026-11-04: search v3 (chapter/theme/gloss index + grouped results) and the
# per-verse note field add ~13KB, taking the shell from 334,897 to 347,934
# characters — too close to a 350000 cap to leave any room for the next session.
# Raised to 360000: the guard is here to catch accidental bloat, not to freeze
# the UI, and the note/search surfaces are load-bearing, not decoration.
# 2026-11-04 (third batch): A5 (a backup line on the Learn path, 5 strings ×3)
# and C3 (the folded second chance, plus its honest "no exact match" line) add
# 4,799 characters, 350,608 → 355,407. Raised to 370000 — the measured slack,
# not a round number picked in advance: it leaves ~14.7KB for the next feature.
# 2026-12-12: the reader asked to remove the backup/export screen and its
# reminders. Favourites, notes and practice state remain local to the browser;
# the export/import module and its tests are no longer shipped.
# 2026-11-04 (fourth batch): C2 suggestions add 7,086 characters (355,407 →
# 362,493): a real ARIA combobox, the pure row builders, the listbox CSS. That
# left 7.5KB of the 370,000 cap — under the 5KB floor this comment set itself,
# and the code was already trimmed once (a duplicated .sr-only rule, a group
# wrapper that the flat listbox did not need) rather than bumping twice.
# 375,000 keeps a real 12.5KB reserve. Still no module split: the measured
# candidates are below, and the browser suite that would have to be re-locked
# for a lazy-load cannot run in this sandbox.
# 2026-11-04 (fifth batch): no feature asked for this room — the 700-line module
# guard was the thing about to break first. 10-library.js stood at 677 lines and
# 20-learn.js at 686, so a 5KB feature would have breached the guard long before
# it brushed this cap. The search screen moved whole into 12-search.js (10-library
# 677 → 477 lines) and free practice into 27-learn-free.js (20-learn 686 → 589).
# The shipped script is the same script apart from two header comments and two
# accessors — versesMatching() in the index owner (the search screen no longer
# reaches into VERSES) and srchAnnounced() (Library's screen-reader announcement
# asks for the count instead of holding a copy). Shell 363,141 → 364,612
# characters; still one inline script, fetched once, precached by the same name.
# Cap UNCHANGED at 375,000 — 10,388 characters of room, and module headroom now
# 223 (library) / 111 (learn) / 96 (reader, the next tightest) lines.
# 2026-11-04 (eighth batch): the reader got the same treatment, again without a
# feature asking. 50-reader.js was 604 lines — 96 from the guard, and every later
# reader change would have paid that debt. The presentation half moved to
# 48-reader-view.js (184 lines): pāda rendering, fitWholeVerse, setVerseView and
# the expansion toggle, reader text size, the ⋯ menu, the meaning switches, and
# verseViewState, which all of them read. The sheet itself stayed in
# 50-reader.js (426): open/close, fillModal and its note field, history,
# sharing, navSutra. No reordering, no accessor needed — the moved functions
# were already globals and the new file loads before its old home.
# Shell 365,000 → 365,393 characters (the difference is the new header comment),
# cap still 375,000; module headroom 223 (library) / 111 (learn) / 274 (reader),
# so 20-learn.js at 589 lines is now the next tightest.
# 2026-11-04 (fourteenth batch): the suggestion listbox is withdrawn. The owner
# reported it covering the live search results, and its first five rows were the
# reader's own past queries — one search for 11.47 had stored "11", "11.",
# "11.4" and "11.47" as four recents, because every debounced live search was
# saved. Removed outright rather than restyled: 15-suggest.js (105 lines) and
# its APP_JS_FILES entry, the combobox ARIA and the <ul role="listbox">, the
# .search-suggest CSS, the sug* exports, the gitaRecent localStorage key and
# two UI strings (×3 → 230). The field is a plain input again; Enter searches;
# the four real starter chips remain on the zero-result screen only.
# Shell 373,731 → 365,879 characters — 7,852 back, and the cap is unchanged at
# 375,000, so the room is 9,121 characters instead of 1,269. Module headroom:
# 225 (library) / 111 (learn) / 154 (reader); 20-learn.js at 589 lines is still
# the next tightest.
# 2026-11-30: the chapter view became the theme stage — one theme portrait at
# time, a slider rail, Previous/Next, a contents list, its own stylesheet. A
# real feature replacing the all-themes outline, so the cap moves for it, as it
# did twice on 2026-11-04: 42-theme-stage.js + 45-theme-stage.css are new, the
# outline's CSS left 20-learn.css, five strings joined the three dictionaries.
# Shell 372,538 → 395,846 with the stage and its contents list — over even the
# moved cap — until the build stopped shipping CSS comments (2026-11-30, see
# build_gita.py APP_CSS): 24,670 characters of the owner's "why" were riding
# along to every phone. Stripped at build time, the shell is 370,687 — SMALLER
# than before the stage — so the cap returns to the original 375,000 with
# ~4,300 of room. Measure before moving a number; this one did not need to move.
ok(len(idx) < 375000, f"the shell should stay lean; it is {len(idx)} characters")


# ------------------------------------------------ font is a file, not base64
# chapter.css used to inline the Devanagari face as a data: URI: 58 KB, 93%
# font, re-downloaded for the chapter pages even though index.html already
# carries the identical bytes. As a real file it is fetched once and shared by
# all 18 pages. Three things must hold or Devanagari silently breaks.
FONT = "noto-deva-regular.woff2"
ok(os.path.exists(os.path.join(ROOT, FONT)), f"{FONT} must be published at the site root")
if os.path.exists(os.path.join(ROOT, FONT)):
    with open(os.path.join(ROOT, FONT), "rb") as f:
        head = f.read(4)
    ok(head == b"wOF2", f"{FONT} must be a real woff2 (magic bytes)")
    src = os.path.join(ROOT, "source", "fonts", FONT)
    if os.path.exists(src):
        with open(src, "rb") as _a, open(os.path.join(ROOT, FONT), "rb") as _b:
            _match = _a.read() == _b.read()
        ok(_match, f"published {FONT} must match source/fonts/")
ok("base64" not in css, "chapter.css must not inline a font as base64 again")
ok(f'url("{FONT}")' in css, "chapter.css must reference the font by relative URL")
# CSS resolves url() against the STYLESHEET, which sits at the site root — so a
# bare filename is correct for every /chapter/N/ page. A path like ../FONT or
# /FONT would break on a project page. Assert the bare form explicitly.
ok("url(\"./" not in css and "url(\"/" not in css and "url(\"../" not in css,
   "the font URL must stay a bare relative filename (project-page safe)")
ok(len(css) < 8000, f"chapter.css should be lean now, is {len(css)} bytes")
# precached, or the chapter pages lose their font offline
ok(f"./{FONT}" in read("sw.js"), f"sw.js must precache {FONT}")


# ------------------------------------------------- heading outline (a11y/SEO)
# The theme headings were <h3> directly under the page <h1>, skipping a level
# on all 18 pages. Screen-reader users navigate by heading level, and a skipped
# level reads as a missing section.
for n in range(1, 19):
    page = read("chapter", str(n), "index.html")
    levels = [int(m) for m in re.findall(r"<h([1-4])[\s>]", page)]
    ok(levels.count(1) == 1, f"chapter/{n}: must have exactly one <h1>")
    ok(levels and levels[0] == 1, f"chapter/{n}: first heading must be the <h1>")
    skips = [(a, b) for a, b in zip(levels, levels[1:]) if b - a > 1]
    ok(not skips, f"chapter/{n}: heading level skipped {skips[:1]}")


# Corrupt favorites and notes are tested through localStorage and the rendered
# favorites/verse views in browser_checks.py.


# ------------------------------------------- v/ retired, shares go to chapters
# The 700 per-verse pages were retired 2026-09-01 (GitHub's web uploader caps
# at 100 files). Verse links now target /chapter/N/#vN.NN.
ok(not os.path.isdir(os.path.join(ROOT, "v")), "v/ must stay retired")
# every verse must be reachable at its advertised anchor, or shares 404 silently
import json as _json
for n in range(1, 19):
    page = read("chapter", str(n), "index.html")
    ids = set(re.findall(r'<div class="v" id="(v\d+\.\d+)">', page))
    # The canonical chapter JSON carries verse IDs with each verse record;
    # chapter anchors use the same padded form, prefixed with `v`.
    with open(os.path.join(ROOT, "source", f"ch{n}.json"), encoding="utf-8") as f:
        source_chapter = _json.load(f)
    want = {f"v{verse['n']}" for theme in source_chapter["themes"]
            for part in theme["parts"] for verse in part["sutras"]}
    ok(ids == want, f"chapter/{n}: anchor set != verses in ch{n}.json "
                    f"(missing {sorted(want - ids)[:3]})")
# old links must still land somewhere useful
ok("/v/" in read("404.html"), "404.html must forward retired /v/ links")


# ----------------------------------------- 2b. no repeated verse line (Phase 2.2)
# A verse description that is word-for-word the verse's own English literal is
# a copy, not a description, and the chapter page must not print it twice.
# Each verse row therefore carries EITHER a .vd line with its exact distinct
# description OR no .vd line at all — never the literal reprinted, never an
# empty .vd, never a missing row.
import html as _html
for n in range(1, 19):
    page = read("chapter", str(n), "index.html")
    _d = read("data", "ch%d.js" % n)
    _obj = _json.loads(_d[_d.index("=") + 1:].rstrip().rstrip(";"))
    _want = {}
    for _t in _obj["themes"]:
        for _p in _t["parts"]:
            _s = _p["sutras"][0]
            _desc = _p["descs"]["en"].strip()
            _want[_s["n"]] = None if _desc == _s["lits"]["en"].strip() else _p["descs"]["en"]
    ok(len(re.findall(r'class="vrow"', page)) == len(_want),
       f"chapter/{n}: every verse needs exactly one vrow")
    _got = {}
    for _vid, _inner in re.findall(r'<a class="vrow" href="#v([\d.]+)">(.*?)</a>', page):
        _m = re.search(r'<div class="vd">(.*?)</div>$', _inner, flags=re.S)
        if _m:
            _got[_vid] = _html.unescape(_m.group(1))
    _distinct = {v for v, d in _want.items() if d is not None}
    ok(set(_got) == _distinct,
       f"chapter/{n}: .vd rows must be exactly the distinct descriptions "
       f"(stray {sorted(set(_got) - _distinct)[:3]}, missing {sorted(_distinct - set(_got))[:3]})")
    _wrong = [v for v in _distinct if _got.get(v) != _want[v]]
    ok(not _wrong, f"chapter/{n}: a kept .vd line changed text {_wrong[:3]}")


# --------------------------------------------------- 3. numbering doctrine
# PROJECT.md: humans read 1.1, never 1.01. URLs/ids keep the padded form.
# The bug: 700 chapter-page verse links printed "2.01 ↗" and every theme range
# read "2.01-2.03". The doctrine was enforced on share pages only.
pad_num = re.compile(r">(\d+)\.0(\d) ↗<")
pad_rng = re.compile(r'class="rng">[^<]*\.0\d')
pad_bold = re.compile(r"<b>(\d+)\.0(\d)</b>")
for n in range(1, 19):
    page = read("chapter", str(n), "index.html")
    ok(not pad_num.search(page), f"chapter/{n}: verse link shows padded number (2.01, not 2.1)")
    ok(not pad_rng.search(page), f"chapter/{n}: theme range shows padded numbers")
    ok(not pad_bold.search(page), f"chapter/{n}: verse row shows padded number")
    # ...while the machine-facing forms MUST stay padded, or links break
    ok('id="v%d.01"' % n in page, f"chapter/{n}: anchors must keep the padded id (v{n}.01)")
    ok("index.html#v=%d.01" % n in page, f"chapter/{n}: deep links must keep the padded form")


# ------------------------------------------------------ 4. offline integrity
# The bug: chapter.css was never precached, so a chapter page opened offline
# rendered unstyled while the manifest promised "Works offline".
sw = read("sw.js")
assets = re.findall(r"'(\./[^']*)'", re.search(r"ASSETS = \[(.*?)\];", sw, re.S).group(1))
ok("./chapter.css" in assets, "sw.js must precache ./chapter.css")
for a in assets:
    p = a[2:]
    ok(p == "" or os.path.exists(os.path.join(ROOT, p)), f"sw.js precaches missing file: {a}")
# the cache name must change whenever a precached asset changes, or readers are
# served stale files forever. chapter.css is in ASSETS, so it must be in the hash.
ver = re.search(r"const CACHE = 'gita-([0-9a-f]+)'", sw)
ok(ver is not None, "sw.js must carry a content-hashed cache version")
builder = read("source", "build_gita.py")
ok("CHAPTER_CSS" in re.search(r"CACHE_VER = hashlib\.sha256\((.*?)\)\.hexdigest",
                              builder, re.S).group(1),
   "CACHE_VER must hash CHAPTER_CSS, since chapter.css is precached")


# -------------------------------------------------------------- 6. 404 page
# The bug: none existed. Every stale share link was a dead end on GitHub's
# generic 404 with no route back into the app.
ok(os.path.exists(os.path.join(ROOT, "404.html")), "404.html must exist")
nf = read("404.html")
ok('name="robots" content="noindex' in nf, "404.html must be noindex")
ok(SITE_BASE in nf, "404.html must link back into the app")
ok("#chapter=" in nf, "404.html must recover a chapter fragment")
ok("/chapter/' + m[1] + '/#v" in nf,
   "404.html must forward a retired /v/N.NN/ link to the verse's chapter anchor")


# ------------------------------------------------- 7. Sanskrit is marked sa
# The bug: chapter pages emitted Devanagari in unmarked <div>s, so screen
# readers pronounced it with an English voice.
for n in (1, 2, 18):
    page = read("chapter", str(n), "index.html")
    ok('class="vdev" lang="sa"' in page, f"chapter/{n}: Devanagari must carry lang=sa")
    ok('class="viast" lang="sa-Latn"' in page, f"chapter/{n}: IAST must carry lang=sa-Latn")
    ok('class="deva" lang="sa"' in page, f"chapter/{n}: chapter title Devanagari must carry lang=sa")


# --------------------------------------------------- 8/10. app accessibility
# The bug: two <h1> on one document, and no live region — a screen reader user
# heard nothing at all when the single-page app swapped views.
h1_count = len(re.findall(r"<h1[\s>]", idx))
ok(h1_count == 1,
   f"index.html must have exactly one <h1>, found {h1_count}")


# ------------------------------------------------------------ 9. no dead code
# Not a user-facing fault, but it is how rot starts. The two unused helpers
# below are legacy code; continue to catch any additional dead functions.
defs = set(re.findall(r"function\s+([A-Za-z_$][\w$]*)\s*\(", idx_nofont))
dead = sorted(d for d in defs if len(re.findall(r"\b" + re.escape(d) + r"\b", idx_nofont)) < 2)
# dayVerse and lrSkip were the two exemptions here; both were deleted
# 2026-10-15, so nothing is grandfathered any more.
known_legacy_helpers = set()
unexpected_dead = sorted(set(dead) - known_legacy_helpers)
ok(not unexpected_dead, f"unexpected dead functions in index.html: {unexpected_dead}")


# ----------------------------------------------- retired per-verse card cards
# The 2026-09-01 decision: no img/v/ ever again.
ok(not os.path.isdir(os.path.join(ROOT, "img", "v")), "img/v/ must stay retired")
def _has_img_v(p):
    try:
        with open(p, encoding="utf-8") as _fh:
            return "/img/v/" in _fh.read()
    except OSError:
        return False
stale = [p for p in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True) if _has_img_v(p)]
ok(not stale, f"pages still reference retired img/v/ cards: {stale[:3]}")


# ------------------------------------- source-script citations must be real
# chapter.css once promised a dedicated drift script in source/ (named
# check_chapter_css.py) — it was never written; the CSS-var guard lives in
# this file. A comment that names a guard which is not there is worse than no
# comment: it makes the reader trust a check that never runs. Every
# source/<name>.py cited from CODE must exist. Prose is exempt on purpose:
# PROJECT.md and HANDOFF.md record deleted scripts as history.
_cited = set()
_code = [os.path.join(ROOT, "build.py"), os.path.join(ROOT, "run_gita_app.js"),
         os.path.join(ROOT, "browser_checks.py"),
         os.path.join(ROOT, "chapter.css"), os.path.join(ROOT, "sw.js")]
for _pat in ("source/*.py", "tests/*.py", "tests/*.js", "tests/*.sh"):
    _code += glob.glob(os.path.join(ROOT, _pat))
for _p in _code:
    if os.path.isfile(_p):
        try:
            with open(_p, encoding="utf-8", errors="replace") as _fh:
                _txt = _fh.read()
        except OSError:
            continue
        for _m in re.finditer(r"source/([A-Za-z0-9_]+\.py)", _txt):
            _cited.add(_m.group(1))
_missing = sorted(n for n in _cited if not os.path.isfile(os.path.join(ROOT, "source", n)))
ok(not _missing, f"code cites source scripts that do not exist: {_missing}")
ok(bool(_cited), "the citation scan actually found citations to check (sanity)")


# ------------------------------------------------ method/ — the provenance page
# A provenance page states numbers and quotations about THIS edition, so every
# one of them is recomputed from source/ch*.json here. If a verse is re-split, a
# gloss removed or a sixth irregular verse appears, this goes red instead of the
# page quietly lying about how the edition was made. The page is static, has no
# <script>, and is precached: a reader who is offline can still read why the text
# looks the way it does.
import json as _json

_meth = read("method", "index.html")
ok(bool(_meth), "method/index.html must be published (the provenance page)")
ok('<link rel="canonical" href="%s/method/">' % SITE_BASE in _meth,
   "method/index.html must declare its canonical URL")
ok("<title>" in _meth and 'name="description"' in _meth,
   "method/index.html must have a title and a description")
ok('name="robots" content="noindex"' not in _meth,
   "the provenance page is for readers and crawlers, not a noindex dead end")
ok("<style>" in _meth and 'rel="stylesheet"' not in _meth,
   "method/index.html must be self-contained: it reads even if chapter.css fails")
ok("<script" not in _meth,
   "method/index.html must read with JavaScript off — that is the whole point of it")

def _lang_block(page, lang, nxt):
    a = page.index('<section lang="%s"' % lang)
    b = page.index('<section lang="%s"' % nxt) if nxt else page.index("</main>")
    return page[a:b]

_blocks = {"en": _lang_block(_meth, "en", "ne"),
           "ne": _lang_block(_meth, "ne", "hi"),
           "hi": _lang_block(_meth, "hi", None)}
LATIN_IN_PROSE = re.compile(r"[A-Za-z\u00c0-\u024f\u1e00-\u1eff]")
for _lang, _blk in _blocks.items():
    _text = re.sub(r"<[^>]+>", " ", _blk)
    ok(bool(_text.strip()), f"method page: the {_lang} section must not be empty")
    if _lang in ("ne", "hi"):
        _hit = LATIN_IN_PROSE.search(_text)
        ok(_hit is None,
           f"method page: the {_lang} section must carry no Latin letters (found {(_hit.group(0) if _hit else '')})")

# --- the numbers, recomputed from the canonical data -------------------------
_verses = []
for _n in range(1, 19):
    try:
        _ch = _json.loads(read("source", f"ch{_n}.json"))
    except ValueError:
        ok(False, f"source/ch{_n}.json must parse (method page numbers depend on it)")
        continue
    for _t in _ch["themes"]:
        for _part in _t["parts"]:
            for _v in _part["sutras"]:
                _verses.append(_v)

_padas = 0
_glosses = 0
_anustubh = _trishtubh = _irregular = 0
for _v in _verses:
    _pads = [x for x in _v["flow"] if x["k"] == "p"]
    _padas += len(_pads)
    for _x in _v["flow"]:
        _glosses += len(_x.get("words") or [])
    _total = sum(_x["n"] for _x in _pads)
    if _total == 32:
        _anustubh += 1
    elif _total == 44:
        _trishtubh += 1
    else:
        _irregular += 1
_ch13 = len([1 for _v in _verses if _v["n"].startswith("13.")])

ok(len(_verses) == 700, f"method page numbers assume 700 verses (data has {len(_verses)})")

def _deva(s):
    return str(s).translate(str.maketrans("0123456789", "\u0966\u0967\u0968\u0969\u096a\u096b\u096c\u096d\u096e\u096f"))

_facts = [
    ("verses", len(_verses), "700"),
    ("pādas", _padas, "{:,}"),
    ("word glosses", _glosses, "{:,}"),
    ("anuṣṭubh family verses", _anustubh + 1, "{:,}"),
    ("triṣṭubh family verses", _trishtubh + 4, "{:,}"),
    ("verses with differing pāda counts", _irregular, "{:,}"),
]
for _what, _value, _fmt in _facts:
    _en_form = _fmt.format(_value)
    _deva_form = _deva(_en_form)
    ok(_en_form in _blocks["en"],
       f"method page (en) must state {_what} as {_en_form} — the data now says {_en_form}")
    ok(_deva_form in _blocks["ne"],
       f"method page (ne) must state {_what} as {_deva_form}")
    ok(_deva_form in _blocks["hi"],
       f"method page (hi) must state {_what} as {_deva_form}")

# --- the recension and the quotations, tied to the verses they cite ----------
ok("\u015aa\u1e45kara" in _blocks["en"], "method page (en) must name the Śaṅkara-bhāṣya recension")
ok("\u0936\u093e\u0919\u094d\u0915\u0930\u092d\u093e\u0937\u094d\u092f" in _blocks["ne"],
   "method page (ne) must name the Śaṅkara-bhāṣya recension")
ok("\u0936\u093e\u0919\u094d\u0915\u0930\u092d\u093e\u0937\u094d\u092f" in _blocks["hi"],
   "method page (hi) must name the Śaṅkara-bhāṣya recension")
_1_8 = "\u0938\u094c\u092e\u0926\u0924\u094d\u0924\u093f\u0938\u094d\u0924\u0925\u0948\u0935 \u091a"   # saumadattis tathaiva ca
_4_33_pada = "\u092f\u091c\u094d\u091e\u093e\u091c\u094d"                                                    # ...yajñāj
_4_33_word = "\u092f\u091c\u094d\u091e\u093e\u0924\u094d"                                                    # yajñāt
_avagr_a = "\u092d\u093e\u0935\u094b\u093d\u0928\u094d\u092f\u094b"   # bhaavo'nyo - U+093D avagraha, as the data has it
_avagr_b = "\u093d\u0935\u094d\u092f\u0915\u094d\u0924\u094b"         # 'vyakto - the lost vowel sits at the START of this pada
_by_ref = {_v["n"]: _v for _v in _verses}
ok(_1_8 in _by_ref.get("1.08", {}).get("d", ""),
   "method page quotes 1.8 as saumadattis tathaiva ca — and 1.8 in the data must say it")
ok(_1_8 in _blocks["en"] and _1_8 in _blocks["ne"] and _1_8 in _blocks["hi"],
   "method page must quote the 1.8 reading in all three languages")
_p433 = [x for x in _by_ref.get("4.33", {}).get("flow", []) if x["k"] == "p"]
_433_words = [w[0] for x in _p433 for w in (x.get("words") or [])]
ok(_p433 and _p433[0]["d"].rstrip().endswith(_4_33_pada),
   "the 4.33 example must still be true: its first pāda ends as printed")
ok(_4_33_word in _433_words,
   "the 4.33 example must still be true: its word row carries the pre-sandhi form")
ok(_4_33_pada in _blocks["en"] and _4_33_word in _blocks["en"],
   "method page (en) must show the 4.33 printed form beside its word form")
_p820 = [x["d"] for x in _by_ref.get("8.20", {}).get("flow", []) if x["k"] == "p"]
ok(any(_avagr_a in x for x in _p820) and any(x.strip().startswith(_avagr_b) for x in _p820),
   "the 8.20 avagraha example must still be true in the data")
ok(_avagr_a in _blocks["en"] and _avagr_b in _blocks["en"],
   "method page (en) must quote the 8.20 avagraha across the pāda break")

# --- the page still exists and still reads; it is simply not in the reader's
# way. Owner (2026-12-31): "it's not a normal trend to show this to the user."
# The footer link went first, then the 18 chapter footers, then the front door.
# The page keeps its URL, its sitemap entry and its precache entry — it is
# documentation for whoever goes looking, not furniture in the reading path.
# What must stay true is the inverse of what this block used to assert: no
# rendered page hands the reader a link to it.
_ui_html = read("index.html")
ok('method/' not in _ui_html,
   "the app must not link to the method page (it left the reader's path on 2026-12-31)")
ok('footMethodLink' not in _ui_html and "method_link" not in _ui_html,
   "the retired footer link must not come back through the UI strings")
ok('method/' not in read("chapter", "1", "index.html"),
   "chapter pages must not link to the method page (they are for reading, not provenance)")

# 2026-12-31 (owner): the 18 static chapter pages are for search engines and for
# share links already out in the world — never for the reader. Nothing in the app
# may name one, and a share must open the study edition on the verse (#v=N.NN),
# which lands the receiver on the welcome page with that verse as an invitation.
# (matched as a quoted path, so a code comment like "state.chapter/state.theme"
# is not a link and does not trip this)
_static_ch = re.findall(r"""["'](?:\.\./\.\./)?chapter/""", _ui_html)
ok(not _static_ch,
   f"the app must not link to a static chapter page (owner 2026-12-31): {_static_ch}")
_sh = re.search(r"function shareUrl\(\)\{[\s\S]*?\n\}", _ui_html)
ok(_sh is not None and "'/#v=' + n" in _sh.group(0),
   "a shared verse must open the app on #v=N.NN, not a chapter page")
ok(_sh is not None and "/chapter/" not in _sh.group(0),
   "shareUrl() must not build a /chapter/N/ link")
ok("'./method/'" in read("sw.js"),
   "sw.js must precache './method/' or the page is a 504 the first time it is opened offline")
ok("%s/method/" % SITE_BASE in read("sitemap.xml"),
   "sitemap.xml must list the method page (it is documentation, not a dead URL)")

# --------------------------------- 11. structured data (JSON-LD) -------------
# Nothing used to read these blocks. That is how `"numberOfPages": 18` — the
# chapter count, not a page count — sat in the WebApplication node unnoticed:
# a crawler silently drops invalid or unsupported JSON-LD, so a broken block
# fails nothing a reader can see. Parse it here instead of trusting it.
import json as _json

_ld_raw = re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                     read("index.html"), re.S)
_ld, _ld_bad = [], 0
for _b in _ld_raw:
    try:
        _ld.append(_json.loads(_b))
    except ValueError:
        _ld_bad += 1
ok(len(_ld_raw) == 3 and _ld_bad == 0,
   "the shell carries 3 JSON-LD blocks (WebApplication, Book, FAQPage) and every one parses")

_by_type = {o.get("@type"): o for o in _ld if isinstance(o, dict)}
_app = _by_type.get("WebApplication") or {}
_book = _by_type.get("Book") or {}
_faq = _by_type.get("FAQPage") or {}

ok(bool(_app.get("name")) and _app.get("isAccessibleForFree") is True
   and {"en", "ne", "hi"} <= set(_app.get("inLanguage") or []),
   "the WebApplication node names the app, declares it free, and carries the three interface languages")
ok((_app.get("about") or {}).get("@id") == SITE_BASE + "/#book",
   "the WebApplication points at the Book node by @id instead of repeating it inline")

ok(_book.get("@id") == SITE_BASE + "/#book"
   and (_book.get("author") or {}).get("name") == "Vyāsa"
   and (_book.get("translator") or {}).get("name") == "Dhruba Chapain",
   "the Book node is identified, attributes the work to Vyāsa by tradition and the translation to Dhruba Chapain")
ok(_book.get("bookFormat") == "https://schema.org/EBook"
   and _book.get("isAccessibleForFree") is True
   and {"sa", "en", "ne", "hi"} <= set(_book.get("inLanguage") or []),
   "the Book node describes a free ebook in Sanskrit plus the three study languages")
ok("numberOfPages" not in _book and "numberOfPages" not in _app,
   "no JSON-LD node claims a page count — this edition is measured in chapters and verses, not pages")

ok(len(_faq.get("mainEntity") or []) >= 2
   and all((q.get("acceptedAnswer") or {}).get("text")
           for q in _faq.get("mainEntity") or []),
   "the FAQPage keeps at least two questions, each with a real answer, for rich results")
ok("__BASE__" not in read("index.html"),
   "no __BASE__ placeholder survives into the published shell")

# ------------------------------- a gloss must follow the sentence it sits under
# Owner 2026-12-30: whatever the marker — लाई, को, से — it has to read natural
# in that language, so the bracket is filled from the literal the app prints for
# that verse, not from the Sanskrit vibhakti. Before this rule the tree held
# both answers: 4.12 had been pinned to the accusative "देवताहरू (लाई)" on the
# argument that देवताः *is* an accusative, while 1.11 carried "भीष्म (लाई)"
# under a sentence that says "भीष्मकै रक्षा". A `changed` row — the sentence
# puts a different marker on that very stem — is a certain defect. `bare` and
# `absent` need a human (the word may sit in a compound), so they are counted
# and reported, not gated. See source/audit_case_markers.py.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_case_markers import rows as _case_rows  # noqa: E402
_case = {}
for _r in _case_rows():
    _case[_r["verdict"]] = _case.get(_r["verdict"], 0) + 1
ok(_case.get("changed", 0) == 0,
   f"every bracketed case marker must match its own sentence "
   f"({_case.get('changed', 0)} disagree)")
print(f"case markers: {_case.get('exact',0)} exact, {_case.get('shared',0)} shared, "
      f"{_case.get('bare',0)} bare, {_case.get('absent',0)} absent "
      f"(worklist: audit/case-markers.md)")

# ---------------------------------- and do the rows add up to the sentence?
# The second half of the owner's rule: a row is meaning + (helper), so the rows
# together should account for the literal. This is a long editorial climb, not
# a gate — the number only has to go up. Worklist: audit/literal-coverage.md.
from audit_literal_coverage import summary as _coverage_summary  # noqa: E402
from verification_summary import summarize as _verification_summary  # noqa: E402
_hit, _tok, _pairs, _clean = _coverage_summary()
_ver = _json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        'verifications.json'), encoding='utf-8'))
_verification = _verification_summary(_ver.get('checked') or {})
_sanskrit = _verification['sanskrit_read']
_any_witness = _verification['any_witness']
_translation = _verification['translation_witness']
print(f"read vs Sanskrit:  {_sanskrit}/700 verses — literals read in all three "
      f"languages against the verse (log: source/verifications.json)")
print(f"public-domain source: {_any_witness}/700 verses have a recorded witness")
print(f"outside translation: {_translation}/700 verses have a recorded translation "
      f"witness; {_verification['translation_gap']} remain unrecorded")

print(f"literal coverage: {_hit}/{_tok} content words answered by a row "
      f"({100.0*_hit/_tok:.1f}%), {_clean}/{_pairs} verse/language pairs complete "
      f"(worklist: audit/literal-coverage.md)")

print(f"site-health checks: {checks}")
print(f"failures:           {len(errors)}")
for e in errors:
    print("  ! " + e)
print("RESULT:", "ALL GREEN" if not errors else "FAILURES", flush=True)
sys.exit(1 if errors else 0)
