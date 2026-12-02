#!/usr/bin/env python3
"""Focused original-verse disclosure checks against the running app.
GITA_CHROMIUM_EXECUTABLE=/path/to/chromium python tests/check_original_browser.py http://localhost:8000/
"""
import os
import shlex
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8000/'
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
                page.evaluate('([l,d]) => {setLang(l); setTheme(d,false); showLearn(0);}', [lang, dark])
                page.wait_for_selector('.lr-step')
                page.evaluate('lrTheme(0,0,0)')
                original = page.locator('#learnOriginal')
                assert original.count() == 1 and original.get_attribute('open') is None
                assert original.locator('.lr-qsub.dv').is_hidden()
                original.locator('summary').focus()
                page.keyboard.press('Enter')
                assert original.get_attribute('open') is not None
                assert page.evaluate('slokaDeva(DATA[0].themes[0].parts[0].sutras[0])') in original.inner_text()
                assert original.locator('[lang="sa-Latn"]').count() == (1 if lang == 'en' else 0)
                page.locator('.lr-lad').nth(1).click()
                assert page.locator('#learnOriginal').get_attribute('open') is not None
                gaps = page.locator('.lr-gap')
                count = gaps.count()
                assert count > 1 and page.locator('button .lr-gap').count() == 0
                gaps.first.focus()
                page.keyboard.press('Enter')
                assert page.locator('.lr-gap').count() == count - 1
                assert page.locator('.lr-gap').first.evaluate('e => document.activeElement === e')
                page.locator('.lr-q-toggle').first.focus()
                page.keyboard.press('Space')
                assert page.locator('.lr-q-toggle').first.get_attribute('aria-expanded') == 'true'
                page.keyboard.press('Space')
                assert page.locator('.lr-q-toggle').first.get_attribute('aria-expanded') == 'false'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.add_script_tag(path='tests/axe.min.js')
                page.wait_for_timeout(300)
                issues = page.evaluate("""async () => (await axe.run(document.querySelector('.lrn'),
                  {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations""")
                assert not issues, [(v['id'], [n['target'] for n in v['nodes']]) for v in issues]
                if lang == 'en' and width == 390 and not dark:
                    page.screenshot(path='/tmp/gita-original.png', full_page=True)
                page.wait_for_timeout(350)
                page.reload(wait_until='load')
                page.wait_for_selector('#learnOriginal')
                assert page.locator('#learnOriginal').get_attribute('open') is not None, 'restore disclosure'
                other = 'hi' if lang != 'hi' else 'en'
                page.evaluate('l => setLang(l)', other)
                assert page.evaluate("state.lrAt.k === 0")
                assert page.locator('#learnOriginal').get_attribute('open') is not None, 'language keeps disclosure'
                page.evaluate('l => setLang(l)', lang)
                page.evaluate('lrThemeMove(0,0,1)')
                assert page.locator('#learnOriginal').get_attribute('open') is None, 'new verse conceals text'
                other = 'hi' if lang != 'hi' else 'en'
                page.evaluate('l => setLang(l)', other)
                assert page.evaluate("state.lrAt.kind === 'theme' && state.lrAt.k === 1")
                assert page.locator('#learnOriginal').get_attribute('open') is None
                assert not errors, errors
                context.close()
                print(f'PASS original {width}px {lang} {"dark" if dark else "light"}')
    # The shared delayed-answer guard must advance Learn normally, but never
    # repaint over its chapter landing page after the reader leaves.
    page = browser.new_page()
    page.goto(url, wait_until='load')
    page.evaluate('showLearn(0)')
    page.wait_for_selector('.lr-step')
    page.evaluate("""() => { lrDrill(0,0,thVerses(DATA[0].themes[0]));
      LQi=LQ.findIndex(q=>q.kind==='pick'); lrPaint(); }""")
    before = page.evaluate('LQi')
    page.evaluate('lrPick(LQ[LQi].opts.findIndex(o=>o.ok))')
    page.wait_for_timeout(800)
    assert page.evaluate('LQi') == before + 1 and page.locator('.lr-qbox').count() == 1
    page.evaluate("""() => { lrDrill(0,0,thVerses(DATA[0].themes[0]));
      LQi=LQ.findIndex(q=>q.kind==='pick'); lrPaint();
      lrPick(LQ[LQi].opts.findIndex(o=>o.ok)); showLearn(0); }""")
    page.wait_for_timeout(800)
    assert page.locator('.lr-step').count() == 3 and page.locator('.lr-opt').count() == 0
    page.close()
    print('PASS Learn drill advances normally and cannot repaint after navigation')
    browser.close()
