#!/usr/bin/env node
'use strict';
/* The theme stage (42-theme-stage.js): the chapter view shows one theme at a
   time. Exercise the BUILT showChapter()/stage helpers against all 169 themes
   of the shipped payloads — not a reimplementation. The sheet's DOM effects
   and the stage's partial in-place updates are stubbed; what is checked is
   what the chapter page emits and where its controls lead. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const lookupStart = html.indexOf('function sutraAt(');
const lookupEnd = html.indexOf('\n', lookupStart) + 1;
const start = html.indexOf('function showChapter(ci, anchorTi){');
const end = html.indexOf('// pāda display:', start);
assert(lookupStart >= 0 && lookupEnd > lookupStart && start >= 0 && end > start,
  'built showChapter(), the stage module and sutraAt() must be present');
const code = html.slice(lookupStart, lookupEnd) + html.slice(start, end);
assert(code.includes('function showThemeStage(') && code.includes('function stagePortraitHtml('),
  'the slice must carry 42-theme-stage.js (it sits between 40-views.js and 45-data.js)');

const DATA = Array.from({length: 18}, (_, ci) => {
  const raw = fs.readFileSync(path.join(ROOT, 'data', `ch${ci + 1}.js`), 'utf8');
  const match = raw.match(/^GITA_CH\[(\d+)\] = ([\s\S]*);\s*$/);
  assert(match && Number(match[1]) === ci + 1, `built chapter ${ci + 1} payload`);
  return JSON.parse(match[2]);
});
const view = {innerHTML: ''};
const store = {};
let opened = [];
function openVerse(ci, ti, si, mode, navIdx, invoker) {
  opened.push({ci, ti, si, mode, navIdx, invoker,
    verse: ctx.sutraAt(DATA[ci].themes[ti], si).s.n});
}
const ctx = vm.createContext({
  DATA,
  GITA_CH: Object.fromEntries(DATA.map(ch => [ch.num, ch])),
  state: {lang: 'en', section: null, view: 'welcome', theme: null},
  view,
  persistView() {}, renderCrumbs() {}, viewHash: () => '',
  goHome() {}, showWelcome() {}, showSections() {}, showChapters() {},
  localStorage: {getItem: k => (k in store ? store[k] : null),
                 setItem: (k, v) => { store[k] = String(v); }},
  document: {getElementById: () => null, querySelector: () => null, querySelectorAll: () => []},
  requestAnimationFrame: fn => fn(),
  GITA_RESTORING: true,
  L: key => ({verse: 'Verse', theme_sg: 'Theme', of: 'of', verses: 'verses'})[key] || key,
  T: text => text.en,
  numL: String, fmtNL: String, fmtRangeL: String, vCount: t => t.parts.reduce((a, p) => a + p.sutras.length, 0), devaDigits: s => String(s).replace(/\d/g, d => '०१२३४५६७८९'[d]),
  esc: text => String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'),
  wayCrumbs: () => '', wayName: () => '', chTitle: () => '', modeSwitch: () => '',
  backFoot: () => '', colophonHtml: ch => ch.colophon && ch.colophon.deva ? '<div class="colophon">ॐ</div>' : '',
  App: {
    session: {update(patch) { Object.assign(ctx.state, patch); }},
    views: {persist() {}},
    reader: {open: openVerse},
  },
  openModal: openVerse,
});
vm.runInContext(code, ctx);

const strip = s => String(s).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const ctaOf = h => /class="stage-cta" onclick="stageRead\((\d+),(\d+)\)"/.exec(h);
const ticks = h => (h.match(/class="stage-tick/g) || []).length;
const tocButtons = h => (h.match(/class="stage-toc-btn/g) || []).length;
const deva = n => String(n).replace(/\d/g, d => '०१२३४५६७८९'[d]);

let themesSeen = 0, portraitsRead = 0;
for (const [ci, ch] of DATA.entries()) {
  const n = ch.themes.length;
  ctx.state.theme = null;
  ctx.showChapter(ci);
  let h = view.innerHTML;
  assert(h.includes('id="themeStage"') && h.includes('class="card stage-portrait"'),
    `chapter ${ch.num}: the chapter view is the theme stage`);
  assert(!h.includes('ch-theme') && !h.includes('class="mini"'),
    `chapter ${ch.num}: no theme outline and no verse-card grid remain`);
  assert.equal(ticks(h), n, `chapter ${ch.num}: one rail tick per theme`);
  assert.equal(tocButtons(h), n, `chapter ${ch.num}: the contents list names every theme`);
  assert(h.includes(`Theme 1 of ${n}`), `chapter ${ch.num}: the counter says where the reader is (1 of ${n})`);
  let cta = ctaOf(h);
  assert(cta && Number(cta[1]) === ci && Number(cta[2]) === 0,
    `chapter ${ch.num}: a fresh chapter opens on its first theme`);
  assert(!h.includes('class="colophon'), `chapter ${ch.num}: the colophon waits for the last theme`);

  for (let ti = 0; ti < n; ti++) {
    ctx.showChapter(ci, ti);
    h = view.innerHTML;
    const t = ch.themes[ti];
    cta = ctaOf(h);
    assert(cta && Number(cta[2]) === ti, `chapter ${ch.num} theme ${ti + 1}: the portrait is this theme`);
    assert(h.includes(`<h3 class="stage-title" id="stageTitle">${ctx.esc(t.titles.en)}</h3>`),
      `chapter ${ch.num} theme ${ti + 1}: the portrait carries the theme's title`);
    assert(h.includes(`>${ctx.fmtRangeL(t.range)} · ${t.parts.reduce((a, p) => a + p.sutras.length, 0)} verses</span>`),
      `chapter ${ch.num} theme ${ti + 1}: range and verse count sit on the folio line`);
    assert(h.includes(`<span class="stage-num" aria-hidden="true">Theme ${ti + 1}</span>`),
      `chapter ${ch.num} theme ${ti + 1}: the folio reads "Theme N" in the reader's script (Latin in English)`);
    assert(h.includes(`aria-valuenow="${ti + 1}" aria-valuetext="Theme ${ti + 1} of ${n} · ${ctx.esc(t.titles.en)}"`),
      `chapter ${ch.num} theme ${ti + 1}: the rail slider says which theme is on`);
    const hasColophon = (h.match(/class="colophon/g) || []).length;
    assert.equal(hasColophon, ti === n - 1 ? 1 : 0,
      `chapter ${ch.num} theme ${ti + 1}: the colophon closes the chapter — last theme only`);
    if(ti === n - 1) assert(h.indexOf('class="colophon') > h.indexOf('</details>'),
      `chapter ${ch.num}: the colophon is the last block of the stage, after the contents list`);
    assert(h.includes(`onclick="App.views.themeStep(-1)"`) && h.includes(`onclick="App.views.themeStep(1)"`),
      `chapter ${ch.num} theme ${ti + 1}: Previous and Next are always offered (the circle has no ends)`);
    themesSeen++;
  }

  /* Reading a portrait opens the sheet at the theme's FIRST verse, in theme
     mode — run the actual inline onclick from the generated HTML. */
  ctx.showChapter(ci, 0);
  const first = ctaOf(view.innerHTML);
  opened = [];
  vm.runInContext(`(function(){stageRead(${first[1]},${first[2]})})()`, ctx);
  assert.equal(opened.length, 1, `chapter ${ch.num}: one sheet per portrait click`);
  assert.equal(opened[0].mode, 'theme', `chapter ${ch.num}: opened from a theme`);
  assert.equal(opened[0].ti, 0);
  assert.equal(opened[0].si, 0, `chapter ${ch.num}: the theme's first verse`);
  assert.equal(opened[0].verse, ch.themes[0].parts[0].sutras[0].n);
  portraitsRead++;

  /* The circle: Next on the last theme is the first; Previous on the first is
     the last. */
  ctx.showChapter(ci, n - 1);
  ctx.themeStep(1);
  assert.equal(ctx.state.theme, 0, `chapter ${ch.num}: Next wraps to the first theme`);
  ctx.themeStep(-1);
  assert.equal(ctx.state.theme, n - 1, `chapter ${ch.num}: Previous wraps to the last theme`);

  /* Where the reader left a chapter is where they find it again; a stale
     #theme= index never wins over a theme that exists. */
  ctx.showChapter(ci, Math.min(2, n - 1));
  assert.equal(ctx.stageRecall(ci), Math.min(2, n - 1), `chapter ${ch.num}: the last theme is remembered`);
  ctx.state.theme = null;
  ctx.showChapter(ci, 99);
  assert(Number(ctaOf(view.innerHTML)[2]) === Math.min(2, n - 1),
    `chapter ${ch.num}: a stale #theme= index lands on the remembered theme, not nowhere`);
  ctx.showChapter(ci);
  assert(Number(ctaOf(view.innerHTML)[2]) === Math.min(2, n - 1),
    `chapter ${ch.num}: returning to a chapter resumes where it was left`);

  /* The exits: back to the six, and on to the next chapter (18 has none). */
  const foot = view.innerHTML.slice(view.innerHTML.indexOf('class="back-foot stage-foot"'));
  assert(foot.includes(`onclick="showChapters(${Math.ceil(ch.num / 6)})"`), `chapter ${ch.num}: back to its six`);
  if(ci < 17) assert(foot.includes(`onclick="showChapter(${ci + 1})"`), `chapter ${ch.num}: next chapter`);
  else assert(!foot.includes('stage-next-ch'), 'chapter 18: no next chapter');
}
assert.equal(themesSeen, 169, 'every theme of the book was put on the stage');
assert.equal(portraitsRead, 18, 'every chapter\'s portrait opens its first verse');
assert.equal(typeof ctx.App.views.theme, 'function', 'the stage is reachable through the frozen App.views');
assert(ctx.App.views.theme === ctx.showThemeStage && ctx.App.views.themeStep === ctx.themeStep,
  'App.views.theme / themeStep are the stage module\'s own functions');
console.log(`theme stage: ${themesSeen} themes across 18 chapters render one at a time, loop both ways, ` +
  `${portraitsRead} portraits open their first verse, stale #theme= indices recover`);
