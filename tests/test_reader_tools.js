// Verify the reader's visible controls and honest syllable-count summary.
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');
const lib = fs.readFileSync('source/js/10-library.js', 'utf8');
const reader = fs.readFileSync('source/js/50-reader.js', 'utf8');
const view = fs.readFileSync('source/js/48-reader-view.js', 'utf8');
const labels = {meter_syllables:'{n} syllables', meter_padas_of:'{n} quarters of {k}', meter_padas:'{n} quarters'};
const context = vm.createContext({L:k=>labels[k] || k, numL:String, esc:String,
  ICONS:{eye:'eye', eyeOff:'eyeOff'}});
vm.runInContext(lib.slice(lib.indexOf('function meterText(s){'), lib.indexOf('/* @build-omit What a verse answers')), context);
const verse = counts=>({flow:counts.map(n=>({k:'p',n}))});
assert.equal(context.meterText(verse([8,8,8,8])), '32 syllables · 4 quarters of 8');
assert.equal(context.meterText(verse([7,9,8,8])), '32 syllables · 4 quarters');
assert.equal(context.meterText(verse([11,11])), '22 syllables · 2 quarters of 11');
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
