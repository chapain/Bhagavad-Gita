// The phone highlight follows the finger and clears on release/cancel.
const assert = require('assert');
const fs = require('fs');
const vm = require('vm');
const runtime = fs.readFileSync('source/js/60-runtime.js', 'utf8');
const start = runtime.lastIndexOf('(function(){\n  if (!window.matchMedia');
assert(start >= 0, 'touch feedback initializer exists');
const listeners = {};
let target;
const document = {
  elementFromPoint: () => target,
  addEventListener: (name, fn) => { listeners[name] = fn; }
};
function element(classes, parent = null) {
  const set = new Set(classes.split(' '));
  return { nodeType: 1, parentElement: parent,
    classList: { contains: c => set.has(c), add: c => set.add(c), remove: c => set.delete(c) },
    matches: () => ['card', 'stage-part', 'stage-summary'].some(c => set.has(c)),
    closest: selector => selector === '.stage-portrait' && parent && parent.classList.contains('stage-portrait') ? parent : null
  };
}
vm.runInNewContext(runtime.slice(start), { document, window: { matchMedia: true }, matchMedia: () => ({ matches: true }) });
const card = element('card stage-portrait');
const summary = element('stage-summary', card);
const row = element('stage-part', card);
const touch = { touches: [{ clientX: 1, clientY: 1 }] };
target = summary; listeners.touchstart(touch);
assert(summary.classList.contains('is-press') && !card.classList.contains('is-press'), 'touching the theme highlights only its summary');
target = row; listeners.touchmove(touch);
assert(!summary.classList.contains('is-press') && !card.classList.contains('is-press') && row.classList.contains('is-press'), 'verse press highlights only the verse');
listeners.touchend({});
assert(!card.classList.contains('is-press') && !row.classList.contains('is-press'), 'release clears both highlights');
target = summary; listeners.touchstart(touch); listeners.touchcancel({});
assert(!summary.classList.contains('is-press'), 'cancel clears the summary');
console.log('Touch feedback: direct, nested, release and cancel passed');
