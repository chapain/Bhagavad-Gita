#!/usr/bin/env node
'use strict';
// Drive the shipped recitation schedule, navigation and backup merge with a fixed clock.
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const root = path.join(__dirname, '..'), html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const take = name => {
  const a = html.indexOf(`function ${name}(`), b = html.indexOf('\n}\n', a);
  assert(a >= 0 && b > a, name); return html.slice(a, b+2);
};
const DATA = Array.from({length:18}, (_,i) => JSON.parse(
  fs.readFileSync(path.join(root,'data',`ch${i+1}.js`),'utf8')
    .replace(/^GITA_CH\[\d+\] = /,'').replace(/;\s*$/,'')));
const store = {gitaLearn: JSON.stringify({1:{story:1,themes:{},held:{'1.01':1},
  srs:{'1.01':{box:3,due:'2027-01-01',reps:3,lapses:0}}}})};
let failWrite = false, calls = [];
const ctx = vm.createContext({DATA, GITA_CH:Object.fromEntries(DATA.map(ch=>[ch.num,ch])),
  LR_LEGACY_MAP_OPTIONS:{}, CH_LEN:DATA.map(ch=>ch.verses), state:{}, SRS_DAYS:[0,1,3,7,21,60],
  localStorage:{getItem:k=>store[k]||null, setItem:(k,v)=>{if(failWrite) throw Error('full');store[k]=v;}},
  thVerses:t=>t.parts.flatMap(p=>p.sutras),
  showLearn:ci=>calls.push(['learn',ci]), lrRecite:(...a)=>calls.push(['recite',...a]),
  lrTheme:(...a)=>calls.push(['theme',...a]), loadChapter:()=>Promise.resolve(), gitaLoadFail(){},
  document:{getElementById:()=>({textContent:''})}, L:k=>k,
  App:{learn:{},views:{},session:{}}, FAV:[], FAVNOTE:[], esc:String, numL:String
});
vm.runInContext(['lrAll','lrGet','srsToday','srsAddDays','reciteDate','reciteValid','reciteRecord',
  'reciteDue','reciteDueAll','reciteOpenDue','reciteChoose'].map(take).join('\n'),ctx);
ctx.App.learn.reciteValid = ctx.reciteValid;
ctx.srsToday = () => '2026-12-02';
assert(ctx.reciteValid(1,'1.01',{box:1,due:'2026-12-03',last:'2026-12-02'}));
assert(!ctx.reciteValid(1,'2.01',{box:1,due:'2026-12-03',last:'2026-12-02'}));
assert(!ctx.reciteValid(1,'1.99',{box:1,due:'2026-12-03',last:'2026-12-02'}));
assert(!ctx.reciteValid(1,'01.01',{box:1,due:'2026-12-03',last:'2026-12-02'}));
assert(!ctx.reciteValid(1,'1.00',{box:1,due:'2026-12-03',last:'2026-12-02'}));
assert(!ctx.reciteValid(1,'1.01',{box:1,due:'2026-02-30',last:'2026-12-02'}));
let e = ctx.reciteRecord(1,'1.01',true,'2026-12-02');
assert.equal(e.box,1); assert.equal(e.due,'2026-12-03');
const original = JSON.parse(store.gitaLearn)['1'];
assert.equal(original.srs['1.01'].box,3); assert.equal(original.held['1.01'],1);
assert.equal(ctx.reciteRecord(1,'1.01',true,'2026-12-02').box,1, 'same day cannot promote');
assert.equal(ctx.reciteRecord(1,'1.01',true,'2026-12-03').due,'2026-12-06', 'due success advances');
assert.equal(ctx.reciteRecord(1,'1.01',true,'2026-12-04').due,'2026-12-06', 'early success does not advance');
assert.equal(ctx.reciteRecord(1,'1.01',false,'2026-12-04').due,'2026-12-05', 'failure comes back tomorrow');
assert.equal(ctx.reciteRecord(1,'1.01',true,'2026-12-04').box,1, 'same-day retry does not undo miss');
assert.equal(ctx.reciteRecord(1,'1.01',true,'2026-12-05').box,2);
const before = store.gitaLearn; failWrite=true;
assert.equal(ctx.reciteRecord(1,'1.01',false,'2026-12-06'),null, 'failed storage is reported');
assert.equal(store.gitaLearn,before); failWrite=false;
// Exercise chapter-specific and all-chapter due navigation with real verse ids.
const learned=JSON.parse(store.gitaLearn);
learned['1'].recite['1.01']={box:1,due:'2026-12-01',last:'2026-11-30'};
learned['2']={story:0,themes:{},held:{},recite:{'2.11':{box:1,due:'2026-11-30',last:'2026-11-29'}}};
store.gitaLearn=JSON.stringify(learned);
assert.deepEqual(Array.from(ctx.reciteDue(1,'2026-12-02')),['1.01']);
assert.equal(ctx.reciteDueAll('2026-12-02').total,2);
ctx.reciteOpenDue(0); assert.deepEqual(calls.pop(),['recite',0,0,0,false,0], 'chapter review stays in chapter');
ctx.reciteOpenDue(); const global=calls.pop();
assert.equal(global[0],'recite'); assert.equal(global[1],1); assert.equal(global[5],-1, 'global starts oldest due');
// Storage validation survives corrupted entries without dropping healthy schedules.
learned['1'].recite['1.02']={box:99,due:'2026-02-30',last:'2026-01-01'};
store.gitaLearn=JSON.stringify(learned);
assert(!ctx.lrAll()['1'].recite['1.02']); assert(ctx.lrAll()['1'].recite['1.01']);
// Exercise the real exported validator and merge with two independent schedules.
const start=html.indexOf('const DATA_SCHEMA_VERSION = 1;'), end=html.indexOf('function dataHandleImportFile(',start);
assert(start>=0 && end>start); vm.runInContext(html.slice(start,end),ctx);
let payload={version:1,data:{learn:{'1':{story:0,themes:{},held:{},
  recite:{'1.01':{box:2,due:'2026-12-09',last:'2026-12-06'}}}}}};
assert.equal(ctx.dataValidateImport(payload),null);
assert(ctx.dataMergeImport(payload).ok);
let merged=JSON.parse(store.gitaLearn);
assert.equal(merged['1'].recite['1.01'].box,2, 'newer recitation retained');
assert.equal(merged['1'].srs['1.01'].box,3, 'quiz schedule is independent');
assert.equal(merged['1'].held['1.01'],1, 'held state survives');
payload.data.learn['1'].recite['1.01']={box:1,due:'2026-12-07',last:'2026-12-06'};
ctx.dataMergeImport(payload); merged=JSON.parse(store.gitaLearn);
assert.equal(merged['1'].recite['1.01'].box,1, 'same-day conflict keeps safer schedule');
payload.data.learn['1'].recite['1.01']={box:3,due:'2026-02-30',last:'2026-12-02'};
assert(ctx.dataValidateImport(payload), 'invalid calendar date rejected');
payload.data.learn['1'].recite={'2.11':{box:1,due:'2026-12-03',last:'2026-12-02'}};
assert(ctx.dataValidateImport(payload), 'cross-chapter id rejected');
// Export/import carries the separate schedule even onto a fresh device.
const exported = JSON.parse(JSON.stringify(ctx.dataCurrentSnapshot()));
const expected = exported.learn['1'].recite['1.01'];
store.gitaLearn = '{}';
const backup = {version:1, data:exported};
assert.equal(ctx.dataValidateImport(backup), null);
assert(ctx.dataMergeImport(backup).ok);
assert.deepEqual(JSON.parse(store.gitaLearn)['1'].recite['1.01'], expected, 'export/import round trip');
console.log('recitation review: due/early/missed scheduling, separate quiz state, navigation, storage failure and backup merge passed');
