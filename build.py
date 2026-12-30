#!/usr/bin/env python3
"""build.py — rebuild the app and verify it. Cross-platform alternative to rebuild.sh.

Use this from an IDE (Antigravity, VS Code, PyCharm…) where a .sh file cannot be
launched directly: just press Run on this file, or:

    python3 build.py            build + verify   (what you normally want)
    python3 build.py --fast     build only, skip the tests
    python3 build.py --serve    build, verify, then serve locally at :8000
    python3 build.py --prove    verify, then prove content authorship: eight
                                temporary edits to source JSON / UI wording,
                                each rebuilt and found in the published output,
                                then restored byte-for-byte (adds ~4 s)

It runs, in order:
    1. source/build_gita.py   combines the app templates with one compact
                               source/ch<N>.json per chapter and writes the site
    2. source/check_padas.py  verifies every pāda reconstructs from its split words
    2b. source/check_paraphrase.py  every paraphrase differs enough from its literal
    2c. source/check_translations.py  the translation safety net: readings already
        ruled out (जुताइएको …), shape (Latin in Devanagari, spacing, punctuation),
        and words printed twice in a row; आ-form advice printed, never blocking
    2d. source/check_seo.py   sitemap + robots proof (local; add --live to fetch the site)
    2e. source/check_site_health.py  chapter pages, CSS vars, og tags, SW, a11y
    2e2. source/check_palette.py  one palette: app, static pages, manifest, icons
    2f. source/audit_titles.py  every title/desc against its own verse
    2g. source/check_study_structure.py  approved story maps and verse titles
    2h. tests/  mutation/regression checks for canonical chapter schema, study
        structure and translations (including checker failure proofs)
    3. run_gita_app.js        981 assertions on the compact built document (needs node)
    3a. tests/test_progress_maps.js  saved-learning map migration (needs node)
    3b. tests/test_learn_restore_map.js  a saved learn position is only replayed
        under the theme map it was saved with (needs node)
    3b2. tests/test_recitation.js  canonical recall in all languages (needs node)
    3b3. tests/test_recite_review.js  self-assessed scheduling and navigation (needs node)
    3c. tests/test_search.js   search normalization / result-count regressions (needs node)
    3d. tests/test_theme_stage_navigation.js  the chapter's 190 themes render one at a time and loop (needs node)
    3e. tests/test_touch_feedback.js  touch feedback and release (needs node)
    3f. tests/test_reader_tools.js  reader controls and syllable counts (needs node)
    4. browser_checks.py      436 live-browser checks over http (427 over file://): behaviour
                              plus per-context error capture and desktop/light-dark axe sweeps (needs playwright)
    5. source/check_artifact_drift.py  that the COMMIT reproduces itself: every
                               generated artifact matches its committed copy, so
                               the app and the static pages cannot disagree
    6. source/prove_data_only.py  (only with --prove, and always in CI) that the
                               published site is the source as written

Node-dependent checks (steps 3–3d) and the browser check (step 4) are
skipped with warnings if Node / Playwright are missing — the build itself still
completes.
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "source")
PY = sys.executable or "python3"

FAST = "--fast" in sys.argv
SERVE = "--serve" in sys.argv
PROVE = "--prove" in sys.argv


def run(cmd, cwd, label, tail=None, optional=False):
    """Run a command; print its tail. Returns True on success."""
    print(f"\n--- {label} ---")
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    except FileNotFoundError:
        msg = f"({label} skipped — {cmd[0]} not installed)"
        print(msg if optional else f"ERROR: {msg}")
        return optional
    out = (p.stdout or "") + (p.stderr or "")
    lines = out.strip().splitlines()
    print("\n".join(lines[-tail:] if tail else lines))
    if p.returncode != 0 and not optional:
        print(f"\n*** {label} FAILED (exit {p.returncode}) ***")
        return False
    return True


def clear_pycache():
    """Delete every __pycache__ under the project.

    Python caches compiled source files, and a stale cache can make an edit you
    just made to a source/*.py file appear to have no effect. Clearing it first
    means a hand edit always takes effect on the very next build.
    """
    for dirpath, dirnames, _ in os.walk(ROOT):
        for d in list(dirnames):
            if d == "__pycache__":
                shutil.rmtree(os.path.join(dirpath, d), ignore_errors=True)
                dirnames.remove(d)


def main():
    if not os.path.isdir(SRC):
        sys.exit(f"source/ not found next to {__file__}")

    clear_pycache()
    if not run([PY, "build_gita.py"], SRC, "build", tail=4):
        sys.exit(1)

    if FAST:
        print("\nOK: index.html rebuilt (tests skipped: --fast)")
        return

    ok = True
    ok &= run([PY, "check_padas.py"], SRC, "pāda check", tail=1)
    ok &= run([PY, "check_paraphrase.py"], SRC, "paraphrase check", tail=5)

    # The translations themselves: banned readings, shape, and words printed
    # twice in a row. Runs on the built data/ch*.js, so it sees what ships.
    ok &= run([PY, "check_translations.py"], SRC, "translation safety net", tail=3)

    # Sitemap/robots proof. Local-only by default so a build never needs the
    # network; run  SEO_LIVE=1 python3 build.py  to also fetch the published
    # sitemap and diff it against the build (that is what catches the
    # "Search Console says Couldn't fetch" class of problem).
    seo = [PY, "check_seo.py"] + (["--live"] if os.environ.get("SEO_LIVE") else [])
    ok &= run(seo, SRC, "sitemap / robots proof", tail=4)

    # The generated CHAPTER pages, the CSS and the <head> block — the parts no
    # other suite reads. Every assertion here is a fault that actually shipped.
    ok &= run([PY, "check_site_health.py"], SRC, "site health", tail=6)

    # ONE PALETTE. The app, the 18 chapter pages, the method page, the 404 page,
    # the manifest, the meta theme-color and the PWA icons must all resolve to the
    # tokens in source/css/00-foundation.css. Before this existed they were four
    # hand-maintained palettes, and the icon was a different colour from the app.
    ok &= run([PY, "check_palette.py"], SRC, "one palette", tail=8)

    # Titles and descriptions read against the verses they represent. Blocks
    # only on possessive inversion (the 1.10 class, zero false positives);
    # everything else is advisory and printed for a human to read.
    ok &= run([PY, "audit_titles.py"], SRC, "titles vs verses", tail=3)

    # Story turns must stay trilingual, contiguous, and small enough to learn.
    # The approved longer passages are explicit, not an accidental loophole.
    ok &= run([PY, "check_study_structure.py"], SRC, "study maps / verse titles", tail=4)
    ok &= run([PY, "-m", "unittest", "discover", "-s", "tests"], ROOT,
              "Python mutation/regression tests", tail=4)

    node = shutil.which("node")
    if node:
        ok &= run([node, "run_gita_app.js"], ROOT, "document tests", tail=6)
        ok &= run([node, "tests/test_progress_maps.js"], ROOT,
                  "saved-learning map migration", tail=3)
        ok &= run([node, "tests/test_learn_restore_map.js"], ROOT,
                  "learn position vs theme map", tail=3)
        ok &= run([node, "tests/test_recitation.js"], ROOT,
                  "recitation and memory ladder", tail=3)
        ok &= run([node, "tests/test_recite_review.js"], ROOT,
                  "recitation review", tail=3)
        ok &= run([node, "tests/test_search.js"], ROOT,
                  "search normalization regressions", tail=3)
        ok &= run([node, "tests/test_theme_stage_navigation.js"], ROOT,
                  "theme stage navigation (190 themes)", tail=3)
        ok &= run([node, "tests/test_touch_feedback.js"], ROOT,
                  "touch feedback", tail=3)
        ok &= run([node, "tests/test_reader_tools.js"], ROOT,
                  "reader controls and syllable counts", tail=3)
        ok &= run([node, "tests/test_offline_navigation.js"], ROOT,
                  "offline navigation routing", tail=3)
    else:
        print("\n--- document tests ---\n(skipped — node not installed)")

    try:
        import playwright  # noqa: F401
        target = os.environ.get("GITA_TEST_URL", "--serve")
        args = [PY, "browser_checks.py", target]
        # Once Playwright is installed, failures must fail the build. Marking
        # this run optional used to report success even after failed assertions.
        # A failed browser check names itself in the output; six lines of tail
        # used to cut the failing labels off the end of the run.
        ok &= run(args, ROOT, "browser tests", tail=30)
    except ImportError:
        print("\n--- browser tests ---")
        print("(skipped — pip install playwright && python3 -m playwright install chromium)")

    # Does the COMMIT reproduce itself? The checks above all test the freshly
    # built tree, which is why PR #98 passed while shipping stale data/ch*.js:
    # the source and the chapter pages said शत्रुतापक and the app still said
    # शत्रुतापन. This compares each generated artifact with its committed copy.
    # It skips itself when source/ has uncommitted edits, so ordinary work in
    # progress is never reported as drift.
    ok &= run([PY, os.path.join("source", "check_artifact_drift.py")], ROOT,
              "generated artifacts match their commit", tail=12)

    # The data-only proof edits source files, rebuilds, checks the marker
    # reached the published artifact and restores the bytes, so it is opt-in
    # here (a normal build must not touch the tree) and unconditional in CI.
    if PROVE and ok:
        ok &= run([PY, os.path.join("source", "prove_data_only.py")], ROOT,
                  "prove content edits reach the published site", tail=6)

    print()
    if ok:
        print("OK: index.html is fresh — commit and push to publish.")
    else:
        print("Build finished, but a check FAILED — see above.")
        sys.exit(1)

    if SERVE:
        import http.server
        import socketserver
        os.chdir(ROOT)
        print("\nServing http://localhost:8000/  (Ctrl+C to stop)")
        with socketserver.TCPServer(("", 8000), http.server.SimpleHTTPRequestHandler) as httpd:
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\nstopped.")


if __name__ == "__main__":
    main()
