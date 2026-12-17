const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

const runtime = fs.readFileSync('source/js/60-runtime.js', 'utf8');
const start = runtime.indexOf('/* The install action lives in the app chrome.');
const end = runtime.indexOf('\n(function(){\n  if (!window.matchMedia', start);
assert(start >= 0 && end > start, 'install controller is isolated before touch feedback');
const source = runtime.slice(start, end);

function setup({standalone = false, ios = false} = {}) {
  const listeners = {};
  const button = {hidden: true};
  const alerts = [];
  const context = {
    App: {},
    L: key => key === 'install_help' ? 'platform guidance' : key,
    document: {getElementById: id => id === 'installBtn' ? button : null},
    navigator: {standalone: ios},
    window: {
      matchMedia: query => ({matches: query === '(display-mode: standalone)' && standalone}),
      addEventListener: (name, fn) => { listeners[name] = fn; },
      alert: message => alerts.push(message)
    }
  };
  vm.runInNewContext(source, context);
  return {button, listeners, alerts, App: context.App};
}

(async () => {
  const normal = setup();
  assert.strictEqual(normal.button.hidden, false, 'control is visible in a browser tab');
  let prevented = false, prompted = 0;
  normal.listeners.beforeinstallprompt({
    preventDefault: () => { prevented = true; },
    prompt: async () => { prompted++; },
    userChoice: Promise.resolve({outcome: 'accepted'})
  });
  assert(prevented, 'native prompt is deferred rather than auto-opening');
  await normal.App.install.start();
  assert.strictEqual(prompted, 1, 'click invokes the captured native prompt');
  assert.strictEqual(normal.alerts.length, 0, 'native prompt path does not show fallback guidance');
  normal.listeners.appinstalled();
  assert.strictEqual(normal.button.hidden, true, 'installed event hides the control');

  const fallback = setup();
  await fallback.App.install.start();
  assert.deepStrictEqual(fallback.alerts, ['platform guidance'], 'unsupported browsers receive guidance, not a fake prompt');
  const standalone = setup({standalone: true});
  assert.strictEqual(standalone.button.hidden, true, 'standalone display mode hides the control');
  await standalone.App.install.start();
  assert.strictEqual(standalone.alerts.length, 0, 'standalone mode does not show installation advice');
  const iosStandalone = setup({ios: true});
  assert.strictEqual(iosStandalone.button.hidden, true, 'iOS standalone mode hides the control');
  console.log('PWA install control: native prompt, fallback guidance, installed and standalone states passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
