#!/usr/bin/env node
'use strict';
/* The theme stage (42-theme-stage.js): the chapter view shows one theme at a
   time. Exercise the BUILT showChapter()/stage helpers against all 190 themes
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
  'the slice must carry 42-theme-stage.js (between 40-views.js and 48-reader-view.js)');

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
/* The stage reads its caption from L(); use the BUILT dictionary here rather
   than the English stub, so the trilingual assertions below test the shipped
   strings — and a language switch is visible to the stage, as it is in the app
   (setLang re-renders the chapter through App.views.chapter). */
const stageUi = html.match(/^const UI = (.*);$/m);
assert(stageUi, 'built UI strings exist');
ctx.UI = JSON.parse(stageUi[1]);
ctx.T = text => text[ctx.state.lang] || text.en;
ctx.numL = n => ['ne','hi'].includes(ctx.state.lang) ? deva(n) : String(n);
ctx.L = key => {
  const dict = ctx.UI[ctx.state.lang] || ctx.UI.en;
  return dict[key] !== undefined ? dict[key] : key;
};

// Run the built reader's real navigation with the DOM side-effects stubbed.
const navStart = html.indexOf('function navSutra(d){');
const navEnd = html.indexOf('let PEEK_ROW = null,', navStart);
assert(navStart >= 0 && navEnd > navStart, 'built reader navigation exists');
let fills = 0;
const rc = vm.createContext({
  state: {},
  App: {library: {indexOf: () => 0}, session: {update: patch => Object.assign(rc.state, patch)}},
  fillModal: () => { fills++; }, updateModalAddress() {}, saveSessionSnapshot() {}, $: () => null,
});
vm.runInContext(html.slice(navStart, navEnd), rc);
// Test the shipped label helper with the shipped strings and numeral formatters.
const uiMatch = html.match(/^const UI = (.*);$/m);
assert(uiMatch, 'built UI strings exist');
rc.UI = JSON.parse(uiMatch[1]);
rc.L = key => rc.UI[rc.state.lang][key];
rc.App.library.entryAt = ctx.sutraAt;
for (const name of ['fmtN', 'devaDigits', 'numL', 'fmtNL', 'fmt', 'themeNextLabel']) {
  const begin = html.indexOf(`function ${name}(`);
  const finish = html.indexOf('\n', begin);
  // themeNextLabel spans multiple lines; its next function marks the end.
  const end = name === 'themeNextLabel' ? html.indexOf('function fillModal(){', begin) : finish;
  assert(begin >= 0 && end > begin, `${name} is in the built document`);
  vm.runInContext(html.slice(begin, end), rc);
}

const strip = s => String(s).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const rowOf = h => /class="stage-part" onclick="App.reader.open\((\d+),(\d+),(\d+),'theme',null,this\)"/.exec(h);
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
  assert(h.includes(`<span class="stage-count" id="stageCount">${ctx.UI.en.theme_sg}: 1/${n}</span>`),
    `chapter ${ch.num}: the counter uses the compact Theme: current/total form`);
  let row = rowOf(h);
  assert(row && Number(row[1]) === ci && Number(row[2]) === 0,
    `chapter ${ch.num}: a fresh chapter opens on its first theme`);
  assert(!h.includes('class="colophon'), `chapter ${ch.num}: the colophon waits for the last theme`);
  const detailsStart = h.indexOf('<details class="stage-contents" id="stageToc">');
  const threadStart = h.indexOf('<section class="stage-thread" aria-labelledby="stageThreadHeading">');
  const themesStart = h.indexOf('<ol class="stage-toc">');
  assert(detailsStart >= 0 && threadStart > detailsStart && themesStart > threadStart,
    `chapter ${ch.num}: the thread sits above the full theme list inside its disclosure`);
  assert(!h.slice(detailsStart, h.indexOf('>', detailsStart)).includes(' open'),
    `chapter ${ch.num}: the chapter thread remains in the collapsed outline`);
  for (const lang of ['en','ne','hi']) {
    ctx.state.lang = lang;
    ctx.showChapter(ci, 0);
    const localized = view.innerHTML;
    assert(localized.includes(`<h4 class="stage-thread-heading" id="stageThreadHeading">${ctx.UI[lang].stage_chapter_thread}</h4>`),
      `chapter ${ch.num}: the thread label is localized in ${lang}`);
    assert(localized.includes(`<p class="stage-thread-copy">${ctx.esc(ch.threads[lang])}</p>`),
      `chapter ${ch.num}: the full thread is present in ${lang}`);
    assert(localized.includes(`<span class="stage-count" id="stageCount">${ctx.UI[lang].theme_sg}: ${ctx.numL(1)}/${ctx.numL(n)}</span>`),
      `chapter ${ch.num}: theme progress uses localized label and digits in ${lang}`);
  }
  ctx.state.lang = 'en';
  ctx.showChapter(ci, 0);
  h = view.innerHTML;

  for (let ti = 0; ti < n; ti++) {
    ctx.showChapter(ci, ti);
    h = view.innerHTML;
    const t = ch.themes[ti];
    row = rowOf(h);
    assert(row && Number(row[2]) === ti, `chapter ${ch.num} theme ${ti + 1}: the portrait is this theme`);
    assert(h.includes(`<h3 class="stage-title" id="stageTitle">${ctx.esc(t.titles.en)}</h3>`),
      `chapter ${ch.num} theme ${ti + 1}: the portrait carries the theme's title`);
    assert(h.includes(`>${ctx.fmtRangeL(t.range)} · ${t.parts.reduce((a, p) => a + p.sutras.length, 0)} verses</span>`),
      `chapter ${ch.num} theme ${ti + 1}: range and verse count sit on the folio line`);
    assert(h.includes(`<span class="stage-num" aria-hidden="true">${ctx.UI.en.theme_sg} ${ti + 1}</span>`),
      `chapter ${ch.num} theme ${ti + 1}: the folio reads "Theme N" in the reader's script (Latin in English)`);
    assert(h.includes(`aria-valuenow="${ti + 1}" aria-valuetext="${ctx.UI.en.theme_sg} ${ti + 1} ${ctx.UI.en.of} ${n} · ${ctx.esc(t.titles.en)}"`),
      `chapter ${ch.num} theme ${ti + 1}: the rail keeps a fully spoken accessible count`);
    const hasColophon = (h.match(/class="colophon/g) || []).length;
    assert.equal(hasColophon, ti === n - 1 ? 1 : 0,
      `chapter ${ch.num} theme ${ti + 1}: the colophon closes the chapter — last theme only`);
    if(ti === n - 1) assert(h.indexOf('class="colophon') > h.indexOf('</details>'),
      `chapter ${ch.num}: the colophon is the last block of the stage, after the contents list`);
    assert(h.includes(`onclick="App.views.themeStep(-1)"${ti === 0 ? ' disabled' : ''}>${ctx.UI.en.prev_theme}</button>`)
      && h.includes(`onclick="App.views.themeStep(1)">${ctx.UI.en[ti === n - 1 ? 'first_theme' : 'next_theme']}</button>`),
      `chapter ${ch.num} theme ${ti + 1}: Previous stops at first, Next names the forward wrap`);
    const calls = [...h.matchAll(/class="stage-part" onclick="(App.reader.open\((\d+),(\d+),(\d+),'theme',null,this\))"/g)];
    assert.equal(calls.length, t.parts.length, `chapter ${ch.num} theme ${ti + 1}: one row per part`);
    let offset = 0;
    for (const [i, part] of t.parts.entries()) {
      opened = [];
      const invoker = {row: i}; ctx.invoker = invoker;
      vm.runInContext(`(function(){${calls[i][1]}}).call(invoker)`, ctx);
      assert.equal(opened.length, 1);
      assert.equal(opened[0].ci, ci); assert.equal(opened[0].ti, ti);
      assert.equal(opened[0].si, offset); assert.equal(opened[0].mode, 'theme');
      assert.equal(opened[0].invoker, invoker);
      assert.equal(opened[0].verse, part.sutras[0].n);
      offset += part.sutras.length;
    }
    assert(!h.includes('stage-cta') && !h.includes('<details class="stage-parts"')
      && h.includes('<section class="stage-parts" id="stageParts"')
      && h.includes('stage-parts-heading') && h.includes('stage-parts-hint'));
    const count = t.parts.reduce((sum, part) => sum + part.sutras.length, 0);
    Object.assign(rc.state, {chapter:ci, theme:ti, mode:'theme', idx:0, pStart:0, pEnd:count - 1});
    fills = 0; rc.navSutra(-1);
    assert.equal(rc.state.idx, 0, 'Previous stops at the first verse');
    assert.equal(fills, 0, 'blocked Previous does not rerender the sheet');
    if(count > 1){
      rc.navSutra(1); assert.equal(rc.state.idx, 1, 'Next advances inside the theme');
      rc.navSutra(-1); assert.equal(rc.state.idx, 0, 'Previous returns within the theme');
    }
    rc.state.idx = count - 1;
    for(const lang of ['en','ne','hi']){
      rc.state.lang = lang;
      const raw = t.parts[0].sutras[0].n.split('.').map(x => Number(x)).join('.');
      const number = lang === 'en' ? raw : deva(raw);
      const prefix = {en:'Next: Verse ', ne:'अर्को: श्लोक ', hi:'अगला: श्लोक '}[lang];
      assert.equal(rc.themeNextLabel(t), `${prefix}${number} →`, `chapter ${ch.num} theme ${ti+1} ${lang}: label names its own first verse`);
    }
    rc.navSutra(1);
    assert.equal(rc.state.idx, 0, 'Next at the end wraps forward to the first verse');
    assert.equal(rc.state.theme, ti, 'verse navigation remains inside its theme');
    themesSeen++;
  }

  /* The first row opens the sheet at the theme's first verse. */
  ctx.showChapter(ci, 0);
  const first = rowOf(view.innerHTML);
  opened = [];
  vm.runInContext(`(function(){App.reader.open(${first[1]},${first[2]},${first[3]},'theme',null,this)})()`, ctx);
  assert.equal(opened.length, 1, `chapter ${ch.num}: one sheet per row click`);
  assert.equal(opened[0].mode, 'theme', `chapter ${ch.num}: opened from a theme`);
  assert.equal(opened[0].ti, 0);
  assert.equal(opened[0].si, 0, `chapter ${ch.num}: the theme's first verse`);
  assert.equal(opened[0].verse, ch.themes[0].parts[0].sutras[0].n);
  portraitsRead++;

  /* The loop sentence: said once, under the arrows, in the reader's language —
     and still said once after a step moves the stage in place. */
  ctx.showChapter(ci, 0);
  const loopsAt = h => (h.match(/class="stage-loop"/g) || []).length;
  assert.equal(loopsAt(view.innerHTML), 1, `chapter ${ch.num}: the loop is said once, not once per theme`);
  assert(view.innerHTML.includes('In Thematic study, hit Next and go through the themes to understand what the chapter is about'),
    `chapter ${ch.num}: the loop caption is under the controls it describes`);
  ctx.showThemeStage(ci, Math.min(1, n - 1));
  const at = Math.min(1, n - 1);
  view.innerHTML = view.innerHTML.replace(/<div class="stage-slot"[\s\S]*?<\/div><div class="stage-nav">/,
    `<div class="stage-slot">${ctx.stagePortraitHtml(ch, at, 'next')}</div><div class="stage-nav">`);
  assert.equal(loopsAt(view.innerHTML), 1, `chapter ${ch.num}: a step does not duplicate the loop sentence`);
  ctx.state.lang = 'ne';
  ctx.showChapter(ci, at);
  assert(view.innerHTML.includes('विषयगत अध्ययनमा, अर्को थिच्दै विषय-विषय गरी अध्याय के हो बुझ्नुहोस्'),
    `chapter ${ch.num}: the loop speaks Nepali in नेपाली, in the house idiom (विषय-विषय गरी)`);
  ctx.state.lang = 'hi';
  ctx.showChapter(ci, at);
  assert(view.innerHTML.includes('विषयगत अध्ययन में, अगला दबाते हुए विषय दर विषय अध्याय किस बारे में है समझें'),
    `chapter ${ch.num}: the loop speaks Hindi in हिन्दी`);
  ctx.state.lang = 'en';
  ctx.showChapter(ci, 0);

  /* Next on the last theme wraps forward; Previous at the first stops. */
  ctx.showChapter(ci, n - 1);
  ctx.themeStep(1);
  assert.equal(ctx.state.theme, 0, `chapter ${ch.num}: Next wraps to the first theme`);
  ctx.themeStep(-1);
  assert.equal(ctx.state.theme, 0, `chapter ${ch.num}: Previous stays on the first theme`);

  /* Where the reader left a chapter is where they find it again; a stale
     #theme= index never wins over a theme that exists. */
  ctx.showChapter(ci, Math.min(2, n - 1));
  assert.equal(ctx.stageRecall(ci), Math.min(2, n - 1), `chapter ${ch.num}: the last theme is remembered`);
  ctx.state.theme = null;
  ctx.showChapter(ci, 99);
  assert(Number(rowOf(view.innerHTML)[2]) === Math.min(2, n - 1),
    `chapter ${ch.num}: a stale #theme= index lands on the remembered theme, not nowhere`);
  ctx.showChapter(ci);
  assert(Number(rowOf(view.innerHTML)[2]) === Math.min(2, n - 1),
    `chapter ${ch.num}: returning to a chapter resumes where it was left`);

  /* The exit: back to the six (no next-chapter button). */
  const foot = view.innerHTML.slice(view.innerHTML.indexOf('class="back-foot stage-foot"'));
  assert(foot.includes(`onclick="showChapters(${Math.ceil(ch.num / 6)})"`), `chapter ${ch.num}: back to its six`);
  assert(!foot.includes('stage-next-ch') && !foot.includes(`showChapter(${ci + 1})`), `chapter ${ch.num}: no next chapter button`);
  /* Owner 2026-12-31: the chapter pages are for search engines and old links,
     never for the reader — nothing in the app may link to /chapter/N/. */
  assert(!foot.includes('chapter/') && !view.innerHTML.includes('href="chapter/'),
    `chapter ${ch.num}: the chapter view must not link to the static chapter page`);
}
assert.equal(themesSeen, 190, 'every theme of the book was put on the stage');
assert.equal(portraitsRead, 18, 'every chapter\'s first row opens its first verse');
assert.equal(typeof ctx.App.views.theme, 'function', 'the stage is reachable through the frozen App.views');
assert(ctx.App.views.theme === ctx.showThemeStage && ctx.App.views.themeStep === ctx.themeStep,
  'App.views.theme / themeStep are the stage module\'s own functions');
console.log(`theme stage: ${themesSeen} themes across 18 chapters render one at a time, wrap forward only, ` +
  `${portraitsRead} first rows open their first verse, stale #theme= indices recover`);
