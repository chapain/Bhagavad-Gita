#!/usr/bin/env python3
"""Focused Practice checks against a served build, including leaving during feedback.

GITA_CHROMIUM_EXECUTABLE=/path/to/chromium python tests/check_play_browser.py http://localhost:8000/
"""
import os
import shlex
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
back_labels = {'en': '← Back to Practice', 'ne': '← अभ्यासमा फर्कनुहोस्', 'hi': '← अभ्यास पर लौटें'}
with sync_playwright() as p:
    options = {}
    if os.environ.get('GITA_CHROMIUM_EXECUTABLE'):
        options['executable_path'] = os.environ['GITA_CHROMIUM_EXECUTABLE']
        options['args'] = shlex.split(os.environ.get('GITA_CHROMIUM_ARGS', ''))
    browser = p.chromium.launch(**options)
    for width in (390, 1440):
        for lang in ('en', 'ne', 'hi'):
            for dark in (False, True):
                context = browser.new_context(viewport={'width': width, 'height': 900})
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(url, wait_until='load')
                page.evaluate('([l,d]) => {setLang(l); setTheme(d,false); showPlay();}', [lang, dark])
                page.wait_for_selector('.pl-mode', timeout=30000)
                page.evaluate("plScope('ch'); App.play.chooseChapter(1)")
                for mode in (1, 2, 3):
                    page.evaluate('m => plStart(m)', mode)
                    page.wait_for_selector('.lr-qbox')
                    assert page.locator('.back-foot .back-top').inner_text().strip() == back_labels[lang]
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width,lang,dark,mode)
                    if mode < 3:
                        q = page.evaluate("""() => ({opts:LQ[LQi].opts.map(o=>({label:o.label,ok:o.ok})),
                          ref:PL.q.n, chapter:PL.ch})""")
                        assert len(q['opts']) == 4 and len({o['label'] for o in q['opts']}) == 4
                        assert sum(o['ok'] for o in q['opts']) == 1 and q['ref'].startswith('2.')
                        # Choose correctly, then leave before the delayed repaint.
                        page.evaluate('lrPick(LQ[LQi].opts.findIndex(o=>o.ok)); App.play.show()')
                    else:
                        assert page.locator('.lr-chip2').count() == 4
                        page.evaluate("""() => { for (const id of LQ[LQi].answer.slice()) {
                          const el=document.querySelector('.lr-chip2[onclick="lrChip(this,'+id+')"]');
                          lrChip(el,id);
                        } App.play.show(); }""")
                    page.wait_for_timeout(750)
                    assert page.locator('.pl-mode').count() == 3 and page.evaluate('!PL.active'), (width,lang,dark,mode)
                assert not errors, errors
                context.close()
                print(f'PASS Practice {width}px {lang} {"dark" if dark else "light"}')
    browser.close()
