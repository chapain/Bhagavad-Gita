# -*- coding: utf-8 -*-
"""palette.py — the one colour palette, read from the app's own tokens.

`source/css/00-foundation.css` is the only place a colour is DEFINED: its
`:root` block is the light palette and its `html[data-theme="dark"]` block is
the dark one. This module parses those two blocks and hands the values to the
surfaces that cannot inherit them.

Why the indirection exists (owner 2026-12-30)
---------------------------------------------
`chapter.css`, `method/index.html` and `404.html` are separate documents on
separate URLs. They cannot see the app's custom properties, so each one carried
its own hand-copied `:root`. Over three months those copies drifted into:

  * FOUR page grounds in light      #E8EEE9 / #F1F1EB / #FFF8EC / #F1F1EB
  * THREE page grounds in dark      #28241F / #16120D / #1F1A14
  * THREE saffrons                  #E8912C / #B45A24 / #DE8F52
  * and a blue-black modal scrim that came from the retired first-draft palette

The worst part was naming: in the app `--paper` is the CARD and `--cream` is
the PAGE, while in chapter.css `--paper` was the PAGE. Anyone moving a value
between the two files silently swapped what it meant.

So the satellite pages no longer name colours. They are written from
`page_block()` below, which maps app-token names onto the four roles a static
page actually has. `source/check_palette.py` fails the build if a generated page
ever stops matching, and `source/make_icons.py` recolours the PWA icons from the
same `--teal`, because the icons were the loudest offender: a #0F4C5C blue-teal
sitting on every home screen while the app itself is #1A5648 green.
"""
import os
import re

FOUNDATION = os.path.join(os.path.dirname(os.path.abspath(__file__)), "css", "00-foundation.css")

# token -> the name it is published under on the static pages.
# Keeping these two vocabularies apart is the point: a static page talks about
# a page and a card, never about an app's internal paper/cream split.
PAGE_TOKENS = [
    ("page", "--cream"),
    ("card", "--paper"),
    ("ink", "--ink"),
    ("ink-soft", "--ink-soft"),
    ("line", "--line"),
    ("accent", "--teal"),
    ("saffron", "--saffron"),
    ("saffron-dark", "--saffron-dark"),
    ("saffron-text", "--saffron-text"),
    ("on-accent", "--on-accent"),
    ("on-saffron", "--on-saffron"),
]

_TOKEN_RE = re.compile(r"(--[a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))")


def _block(text, opener, closer):
    start = text.find(opener)
    if start < 0:
        raise SystemExit(f"palette: {opener} not found in {FOUNDATION}")
    start += len(opener)
    end = text.find(closer, start)
    if end < 0:
        raise SystemExit(f"palette: unterminated {opener} block in {FOUNDATION}")
    return text[start:end]


def _parse(block):
    return {name: value for name, value in _TOKEN_RE.findall(block)}


with open(FOUNDATION, encoding="utf-8") as _fh:
    _CSS = _fh.read()

# Strip comments first: both blocks carry prose that names colours, and a
# commented-out value must never become the shipped one.
_CSS = re.sub(r"/\*.*?\*/", "", _CSS, flags=re.S)

LIGHT = _parse(_block(_CSS, ":root{", "}"))
DARK = _parse(_block(_CSS, 'html[data-theme="dark"]{', "}"))

if set(DARK) - set(LIGHT):
    # A name that exists only in dark leaves the light theme with a hole.
    raise SystemExit(f"palette: dark-only tokens {sorted(set(DARK) - set(LIGHT))}")
_missing = sorted(set(LIGHT) - set(DARK))
if _missing:
    raise SystemExit(f"palette: tokens with no dark value {_missing}")


def value(token, theme="light"):
    """The hex/rgba behind an app token, for build-time consumers (icons, manifest)."""
    src = DARK if theme == "dark" else LIGHT
    if token not in src:
        raise SystemExit(f"palette: unknown token {token}")
    return src[token]


def page_values(theme="light"):
    """Ordered (page-name, value) pairs for a static page's :root block."""
    src = DARK if theme == "dark" else LIGHT
    return [(name, src[token]) for name, token in PAGE_TOKENS]


def page_block(theme="light", selector=":root"):
    """A ready-to-inject palette block for chapter.css / method / 404.

    `selector` lets a caller publish the same values twice: once as `:root`
    (the system's preference, via the media query) and once on
    `html[data-theme=...]` — the reader's own choice, stored by the app in
    localStorage and outranking `:root` by specificity."""
    pairs = page_values(theme)
    body = " ".join(f"--{name}:{val};" for name, val in pairs)
    return f"{selector}{{ {body} }}"


def page_names():
    """The custom properties a generated static page is allowed to define."""
    return {"--" + name for name, _ in PAGE_TOKENS}
