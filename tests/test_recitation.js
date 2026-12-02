#!/usr/bin/env node
'use strict';
// Exercise the built recitation screen against every canonical verse and language.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const take = name => {
  const start = html.indexOf(`function ${name}(`);
  const end = html.indexOf('\n}\n', start);
  assert(start >= 0 && end > start, `${name} in built shell`);
  return html.slice(start, end + 2);
};
const ui = JSON.parse(html.match(/^const UI = (.*);$/m)[1]);
const DATA = Array.from({length:18}, (_,i) => JSON.parse(
  fs.readFileSync(path.join(root, 'data', `ch${i+1}.js`), 'utf8')
    .replace(/^GITA_CH\[\d+\] = /, '').replace(/;\s*$/, '')));
let focus = 0, persisted = 0, themeCalls = [], fallback = 0;
const ctx = vm.createContext({
  DATA, UI: ui, view: {innerHTML: ''}, state: {lang:'en'}, LV:{level:'full', shown:{}},
  L: k => ui[ctx.state.lang][k], T: v => v[ctx.state.lang],
  esc: v => String(v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),
  numL: String, fmtNL: String, fmtRangeL: String,
  thVerses: t => t.parts.flatMap(p=>p.sutras), lrIast: () => ctx.state.lang === 'en',
  lrHeldOn: () => false, lrGloss: w => w[2], pReciteNext: () => "", scrollViewTop() {},
  document: {getElementById: () => ({focus: () => focus++})},
  showLearn: () => fallback++, lrTheme: (...args) => themeCalls.push(args),
  backFoot: () => '',
  App: {session: {update: p => Object.assign(ctx.state,p)}, views: {
    persist: () => persisted++, breadcrumbs: () => ''}}
});
vm.runInContext(['hemiSplit','slokaDeva','slokaIast','lrRecite','lrHideAt','lrMeet'].map(take).join('\n'),ctx);
for (const lang of ['en','ne','hi']) {
  ctx.state.lang = lang;
  let count = 0;
  DATA.forEach((ch,ci) => ch.themes.forEach((theme,ti) => {
    const vs = ctx.thVerses(theme);
    vs.forEach((v,k) => {
      ctx.lrRecite(ci,ti,k,false);
      const answer = ctx.esc(ctx.slokaDeva(v));
      assert(!ctx.view.innerHTML.includes(answer), `${lang} ${v.n}: answer hidden before reveal`);
      assert(ctx.view.innerHTML.includes(ctx.esc(v.paras[lang])), `${lang} ${v.n}: meaning cue`);
      assert(!ctx.view.innerHTML.includes('learn_recite_remembered'), 'no unresolved i18n key');
      assert(ctx.view.innerHTML.includes(`lrRecite(${ci},${ti},${k},true,null)`), 'reveal action');
      assert(!ctx.state.lrAt.revealed, 'session records hidden state');
      ctx.lrRecite(ci,ti,k,true);
      assert(ctx.view.innerHTML.includes(answer), `${lang} ${v.n}: canonical joined verse after reveal`);
      assert.equal(ctx.view.innerHTML.includes('lang="sa-Latn"'), lang === 'en', 'IAST only in English');
      assert(ctx.view.innerHTML.includes(`reciteChoose(${ci},${ti},${k},false,null)`), 'retry schedules practice');
      assert(ctx.view.innerHTML.includes(`reciteChoose(${ci},${ti},${k},true,null)`), 'remembered schedules review');
      assert(ctx.state.lrAt.revealed, 'session records revealed state');
      ctx.lrMeet(ci,ti,k,vs);
      const original = ctx.view.innerHTML.match(/<details class="lr-original" id="learnOriginal"[^>]*>[\s\S]*?<\/details>/);
      assert(original && original[0].startsWith('<details class="lr-original" id="learnOriginal">'),
        `${lang} ${v.n}: original is collapsed by default`);
      assert(original[0].includes(answer), `${lang} ${v.n}: ladder offers the joined canonical text`);
      assert.equal(original[0].includes('lang="sa-Latn"'), lang === 'en', 'ladder IAST only in English');
      count++;
    });
  }));
  assert.equal(count,700);
}
ctx.state.lang='en';
const vs = ctx.thVerses(DATA[0].themes[0]);
ctx.lrMeet(0,0,0,vs);
const controls = [...ctx.view.innerHTML.matchAll(/onclick="lrSetLevel\('(\w+)'\)"/g)].map(m=>m[1]);
assert.deepEqual(controls, ['full','half','first','blind'], 'ladder progressively hides more');
assert(ctx.view.innerHTML.includes('lrRecite(0,0,0,false)'), 'verse screen offers recitation');
ctx.lrRecite(0,0,0,false); ctx.lrRecite(0,0,0,true); ctx.lrRecite(0,0,0,false);
assert(!ctx.view.innerHTML.includes(ctx.esc(ctx.slokaDeva(vs[0]))), 'retry conceals answer again');
ctx.lrRecite(0,999,0,false); assert.equal(fallback,1, 'invalid saved theme returns to path');
assert(focus > 0 && persisted > 0, 'screen focuses heading and saves session');
console.log('recitation: all 700 verses in three languages reveal the canonical verse; ladder order, joined original and retry verified');
