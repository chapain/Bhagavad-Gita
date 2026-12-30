# -*- coding: utf-8 -*-
"""check_palette.py — one palette, proven on every shipped surface.

Every assertion here is a fault that actually shipped before 2026-12-30:

  * the app icon was #0F4C5C (hue 192°) while the app's teal is #1A5648
    (hue 166°) — 20 ΔE apart, on every home screen, for three months
  * chapter.css, method/index.html and 404.html each carried a hand-copied
    palette, which had drifted into FOUR light page grounds, THREE dark ones and
    THREE saffrons (#E8912C / #B45A24 / #DE8F52)
  * 404.html painted its whole ground in #FFF8EC, the app's "text on a dark
    fill" cream
  * 55-green-surfaces.css hand-mixed a hover green (#CFE0D4) 1 ΔE from
    --teal-soft, four times, so nobody could find it by searching a token name
  * --hdr-c was declared in both themes and never referenced by anything

The rule this file enforces is the one that was missing: a colour exists in
exactly one place (source/css/00-foundation.css), and every other surface is
derived from it. See audit/colour-audit.html for the audit that prompted it.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import palette  # noqa: E402

failures = []


def ok(cond, msg):
    if not cond:
        failures.append(msg)
        print(f"  FAIL {msg}")


def strip_comments(text):
    """Comments are prose about colours — the history above is made of hexes.
    Scanning them would make every explanatory note a false positive."""
    text = re.sub(r"/\*.*?\*/", lambda m: " " * len(m.group(0)), text, flags=re.S)
    text = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), text, flags=re.S)
    text = re.sub(r"(?m)(^|[^:\\])//.*$",
                  lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), text)
    return text


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def css_files():
    """Every app stylesheet, as repo-relative paths.

    Anchored on ROOT, not on the working directory: build.py runs this from
    source/, and a CWD-relative glob silently matched nothing there — which made
    the dead-token scan pass by looking at no files at all."""
    return sorted(os.path.relpath(path, ROOT)
                  for path in glob.glob(os.path.join(ROOT, "source", "css", "*.css")))


def blank_print_blocks(text):
    """The one place a literal is allowed.

    @media print{ body{ background:#FFFFFF !important; color:#000000 } } is a
    printer instruction, not a design colour: a printer renders on white paper
    with black toner, and any warmth we ask for is a warmth the device will
    approximate. Every other rule in the app takes its colour from a token."""
    out, i = [], 0
    while True:
        start = text.find("@media print", i)
        if start < 0:
            out.append(text[i:])
            break
        out.append(text[i:start])
        brace = text.find("{", start)
        depth, j = 0, brace
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(" " * (j + 1 - start))
        i = j + 1
    return "".join(out)


HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
TOKEN_VALUES = ({v.upper() for v in palette.LIGHT.values()}
                | {v.upper() for v in palette.DARK.values()})

# ---------------------------------------------------------------- 0. sanity
print("palette: the single source")
print(f"  {len(palette.LIGHT)} tokens, light and dark both complete")
ok(set(palette.LIGHT) == set(palette.DARK),
   "every token must have a value in both themes")


# ------------------------------------------- 1. generated static pages match
# These three are separate documents on separate URLs: they cannot inherit the
# app's custom properties, which is exactly why they had their own palettes.
print("\ngenerated static pages carry the app's palette, not a copy")
for rel, opener in (("chapter.css", None), ("method/index.html", None), ("404.html", None)):
    body = strip_comments(read(rel))
    for theme in ("light", "dark"):
        want = palette.page_block(theme)
        ok(want in body, f"{rel}: {theme} :root is not palette.page_block('{theme}')")


# --------------------------------- 2. satellites define nothing of their own
print("\nno static page invents a colour")
for rel in ("chapter.css", "method/index.html", "404.html"):
    body = blank_print_blocks(strip_comments(read(rel)))
    strays = sorted({m.group(0).upper() for m in HEX_RE.finditer(body)} - TOKEN_VALUES)
    ok(not strays, f"{rel}: colour literals outside the generated palette: {strays}")


# ------------------------------------------ 3. the app shell is token-driven
print("\nthe app shell takes every colour from a token")
for rel in css_files() + ["source/app.html"]:
    body = blank_print_blocks(strip_comments(read(rel)))
    strays = sorted({m.group(0).upper() for m in HEX_RE.finditer(body)} - TOKEN_VALUES)
    ok(not strays,
       f"{rel}: colour literals that are not a token value: {strays} "
       f"(add a token to 00-foundation.css or use var(--x))")


# ------------------------------------------------------- 4. no dead tokens
print("\nevery token is used")
shell = "".join(strip_comments(read(rel)) for rel in
                css_files() + ["source/app.html"])
used = set(re.findall(r"var\((--[a-z0-9-]+)", shell))
dead = sorted(set(palette.LIGHT) - used)
ok(not dead, f"tokens declared but never referenced: {dead} (--hdr-c was one)")


# ------------------------------------------------- 5. manifest + meta colour
print("\nthe install surfaces agree with the app")
manifest = read("manifest.webmanifest")
ok(f'"background_color": "{palette.value("--cream")}"' in manifest,
   f"manifest background_color must be --cream ({palette.value('--cream')}) — "
   f"the ground the app actually paints, not the chapter-page paper")
ok(f'"theme_color": "{palette.value("--teal")}"' in manifest,
   f"manifest theme_color must be --teal ({palette.value('--teal')})")

shell_html = strip_comments(read("source/app.html"))
ok(f'name="theme-color" content="{palette.value("--teal")}"' in shell_html,
   f"app.html theme-color must be --teal ({palette.value('--teal')})")

# 10-library.js rewrites the meta for dark mode. It cannot read a CSS variable,
# so it carries the two values — which is fine as long as they are the tokens'.
lib = strip_comments(read("source/js/10-library.js"))
m = re.search(r"setAttribute\('content',\s*dark\s*\?\s*'(#[0-9A-Fa-f]{6})'\s*:\s*'(#[0-9A-Fa-f]{6})'\)", lib)
ok(m is not None, "10-library.js: cannot find the theme-color mirror")
if m:
    ok(m.group(2).upper() == palette.value("--teal").upper(),
       f"10-library.js light theme-color {m.group(2)} is not --teal {palette.value('--teal')}")
    ok(m.group(1).upper() == palette.value("--hdr-a").upper(),
       f"10-library.js dark theme-color {m.group(1)} is not --hdr-a {palette.value('--hdr-a')}")


# ------------------------------------------------------------ 6. the icons
# The loudest offender: a blue-teal badge on a green app.
print("\nthe icons sit on the app's teal")
try:
    import make_icons
    for name in ("icon-192.png", "icon-512.png", "icon-maskable-512.png",
                 "apple-touch-icon.png", "og-card.png"):
        path = os.path.join(ROOT, "icons", name)
        if not os.path.exists(path):
            continue
        on_palette, status = make_icons.recolour(path, check_only=True)
        ok(on_palette, f"icons/{name} is off the palette — run python3 source/make_icons.py")
        print("  " + status)
except Exception as exc:                                    # noqa: BLE001
    ok(False, f"icon palette check could not run: {exc}")


print()
if failures:
    print(f"*** {len(failures)} palette problem(s) ***")
    for f in failures:
        print("  -", f)
    raise SystemExit(1)
print("OK: one palette, every surface — tokens, static pages, manifest, meta and icons agree.")
