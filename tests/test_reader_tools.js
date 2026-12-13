// Verify the reader's visible controls and honest syllable-count summary.
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');
const lib = fs.readFileSync('source/js/10-library.js', 'utf8');
const reader = fs.readFileSync('source/js/50-reader.js', 'utf8');
const view = fs.readFileSync('source/js/48-reader-view.js', 'utf8');
const labels = {meter_syllables:'{n} syllables', meter_padas_of:'{n} quarters of {k}', meter_padas:'{n} quarters', meter_anustubh:'anuṣṭubh', meter_trishtubh:'triṣṭubh'};
const context = vm.createContext({L:k=>labels[k] || k, numL:String, esc:String,
  ICONS:{eye:'eye', eyeOff:'eyeOff'}});
vm.runInContext(lib.slice(lib.indexOf('function meterText(s){'), lib.indexOf('/* @build-omit What a verse answers')), context);
const verse = (counts,n)=>({n,flow:counts.map(n=>({k:'p',n}))});
assert.equal(context.meterText(verse([8,8,8,8])), '32 syllables · 4 quarters of 8');
assert.equal(context.meterText(verse([7,9,8,8])), '32 syllables · 4 quarters (7/9/8/8)');
assert.equal(context.meterText(verse([11,11])), '22 syllables · 2 quarters of 11');
for (const [ref, counts] of [['2.06',[12,12,11,11]], ['2.29',[11,12,11,11]], ['8.10',[11,11,11,12]], ['15.03',[12,11,11,11]]]) assert(context.meterText(verse(counts,ref)).startsWith('triṣṭubh · '), ref);
assert.equal(context.meterText(verse([9,8,8,8],'11.01')), 'anuṣṭubh · 33 syllables · 4 quarters (9/8/8/8)');
assert(context.meterText(verse([8,8,8,8],'1.01')).startsWith('anuṣṭubh · '));
assert(context.meterText(verse([11,11,11,11],'11.45')).startsWith('triṣṭubh · '));
assert(reader.indexOf('class=\"m-part\"') < reader.indexOf('class=\"m-verse-meta\"'));
assert(reader.indexOf('id=\"verseContainer\"') < reader.indexOf('class=\"m-verse-meta\"'));
assert(reader.indexOf('class=\"m-verse-meta\"') < reader.indexOf('id=\"shareBtn\"'));
// Both theme buttons use the same setting, icons, labels and persistence.
assert(reader.includes('id="readerThemeBtn" onclick="toggleTheme()"'));
let dark = false, saved = null;
const themed = Object.fromEntries(['#themeIcon','#readerThemeIcon'].map(id=>[id,{innerHTML:''}]));
for(const id of ['#themeBtn','#readerThemeBtn']) themed[id] = {attrs:{}, setAttribute(k,v){this.attrs[k]=v;}};
const themeCtx = vm.createContext({
  $:s=>themed[s], L:k=>({theme_light:'Switch to light mode',theme_dark:'Switch to dark mode'})[k],
  ICONS:{sun:'sun',moon:'moon'}, localStorage:{setItem:(k,v)=>{saved=[k,v];}},
  document:{documentElement:{getAttribute:()=>dark?'dark':null,setAttribute:()=>{dark=true;},removeAttribute:()=>{dark=false;}},getElementById:()=>null}
});
vm.runInContext(lib.slice(lib.indexOf('function themeIsDark(){'), lib.indexOf('// If the reader has never chosen')),themeCtx);
themeCtx.paintTheme();
assert.equal(themed['#readerThemeIcon'].innerHTML,'moon');
assert.equal(themed['#readerThemeBtn'].attrs['aria-label'],'Switch to dark mode');
themeCtx.toggleTheme();
assert.deepEqual(saved,['gitaTheme','dark']);
assert.equal(themed['#readerThemeIcon'].innerHTML,'sun');
assert.equal(themed['#themeIcon'].innerHTML,'sun');
assert.equal(themed['#readerThemeBtn'].attrs['aria-label'],'Switch to light mode');
themeCtx.toggleTheme(); assert.equal(saved[1],'light');
const panel = {style:{display:'none'}};
const btn = {attributes:{}, setAttribute(k,v){this.attributes[k]=v;}};
const link = {};
context.$ = s => ({'#sharePanel':panel, '#shareBtn':btn, '#spLink':link})[s];
context.shareUrl = ()=> 'https://example.test/chapter/2/#v2.47';
vm.runInContext(reader.slice(reader.indexOf('function openSharePanel(){'), reader.indexOf('function copiedFeedback(')), context);
context.openSharePanel();
assert.equal(panel.style.display,'flex'); assert.equal(btn.attributes['aria-expanded'],'true');
context.openSharePanel();
assert.equal(panel.style.display,'none'); assert.equal(btn.attributes['aria-expanded'],'false');
const word = {classList:{remove(){}}};
const master = {dataset:{},setAttribute(k,v){this[k]=v;}};
let opened = false;
context.document = {querySelector:s=>s === '#modal .wb-btn' ? master : opened ? word : null,
  querySelectorAll:()=>[word]};
vm.runInContext(view.slice(view.indexOf('function refreshWordsBtn(){'), view.indexOf('// toggle meaning visibility')), context);
context.refreshWordsBtn(); assert(master.hidden && master.disabled);
opened = true; context.refreshWordsBtn(); assert(!master.hidden && !master.disabled);
console.log('Reader tools: counts, share state and contextual meanings passed');
