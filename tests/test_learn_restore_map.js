#!/usr/bin/env node
'use strict';
/* A learn-by-heart tab remembers the theme and verse it was on. Those numbers
   are positions in a map, so a reload after a revised map must not resume a
   different verse — and must never reach lrTheme() with k >= the new verse
   count, which would mark the theme finished. Exercise the emitted
   learnSessionSnapshot()/restoreLearnSession(), not a reimplementation. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const ROOT = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const start = html.indexOf('function learnSessionSnapshot(');
const endMark = 'if(snap.learn.quiz) App.drills.restore(snap.learn.quiz);\n}\n';
const end = html.indexOf(endMark, start);
assert(start >= 0 && end > start, 'emitted learn-session snapshot/restore must be present');
const code = html.slice(start, end + endMark.length);

const DATA = [];
DATA[13] = JSON.parse(
  fs.readFileSync(path.join(ROOT, 'data', 'ch14.js'), 'utf8')
    .replace(/^GITA_CH\[14\] = /, '').replace(/;\s*$/, ''));
const current = DATA[13].themes.map(t => t.range);
const old = ['14.01–14.04','14.05–14.09','14.10–14.13','14.14–14.18',
  '14.19–14.21','14.22–14.25','14.26–14.27'];

let shown = [], themed = [], storyed = [], recited = [];
const ctx = vm.createContext({
  DATA,
  state: {chapter: 13, lrAt: {kind: 'theme', ti: 4, k: 2}},
  lrTest: 1, lrOpen: {}, LV: {level: 'full', shown: {}}, FP: {},
  showLearn: ci => shown.push(ci),
  lrTheme: (ci, ti, k) => themed.push([ci, ti, k]),
  lrStory: (ci, step) => storyed.push([ci, step]),
  lrStoryDone() {}, lrReview() {}, lrDrill() {}, lrFreePaint() {},
  lrRecite: (ci, ti, k, revealed, review) => recited.push([ci, ti, k, revealed, review]),
  thVerses: () => [],
  App: {
    library: {location: () => null, verse: () => null},
    session: {update() {}},
    drills: {capture: () => null, restore() {}}
  }
});
vm.runInContext(code, ctx);

const fresh = () => { shown = []; themed = []; storyed = []; recited = []; };
const snap = (at, map) => {
  const learn = {at};
  if(map !== undefined) learn.map = map;
  return {view: 'learn', chapter: 13, learn};
};

/* The snapshot carries the map it was taken under. */
const s = ctx.learnSessionSnapshot();
assert.deepEqual(Array.from(s.map), current, 'snapshot stamps the current ch14 map');

/* Same map: resume exactly, including the verse index. */
ctx.restoreLearnSession(snap({kind: 'theme', ti: 4, k: 1}, current));
assert.deepEqual(themed, [[13, 4, 1]], 'same map resumes the saved theme/verse');
assert.deepEqual(shown, [], 'same map does not bounce back to the chapter');

/* Re-cut map: do not resume index 4 with k=2 — under the new 14.19–14.20 that
   is "land", which marks the theme complete. Restart the path instead. */
fresh();
ctx.restoreLearnSession(snap({kind: 'theme', ti: 4, k: 2}, old));
assert.deepEqual(themed, [], 'stale theme position is never replayed');
assert.deepEqual(shown, [13], 'stale map returns to the chapter learning path');

/* A pre-update snapshot has no map at all: also untrusted. */
fresh();
ctx.restoreLearnSession(snap({kind: 'theme', ti: 4, k: 2}));
assert.deepEqual(themed, [], 'unstamped position is not replayed');
assert.deepEqual(shown, [13], 'unstamped snapshot returns to the path');

/* Recitation resumes its own verse and reveal state only under the same map. */
fresh();
ctx.restoreLearnSession(snap({kind: 'recite', ti: 4, k: 1, revealed: true, review: 0}, current));
assert.deepEqual(recited, [[13, 4, 1, true, 0]], 'same map restores revealed recitation');
fresh();
ctx.restoreLearnSession(snap({kind: 'recite', ti: 4, k: 1, revealed: true}, old));
assert.deepEqual(recited, [], 'stale recitation position is not replayed');
assert.deepEqual(shown, [13], 'stale recitation map returns to the path');

/* Story position is protected by the same stamp (storyDone writes mastery). */
fresh();
ctx.restoreLearnSession(snap({kind: 'story', step: 1}, current));
assert.deepEqual(storyed, [[13, 1]], 'same map resumes the story step');
fresh();
ctx.restoreLearnSession(snap({kind: 'storyDone'}, old));
assert.deepEqual(shown, [13], 'stale story completion does not write mastery');

console.log('learn restore map: 4 checks passed — positions are only replayed under their own map');
