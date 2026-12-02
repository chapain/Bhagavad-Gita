/* Recitation has its own self-assessed schedule, independent of quiz SRS. */
function reciteDate(s){
  if(typeof s !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const d = new Date(s + 'T00:00:00Z');
  return !Number.isNaN(d.getTime()) && d.toISOString().slice(0,10) === s;
}
function reciteValid(ch, vn, e){
  const parts = String(vn).split('.'), chapter = +ch, verse = +parts[1];
  return /^\d{1,2}\.\d{2}$/.test(vn) && parts[0] === String(chapter) && String(ch) === String(chapter)
    && chapter >= 1 && chapter <= CH_LEN.length && verse >= 1 && verse <= CH_LEN[chapter-1]
    && e && typeof e === 'object' && !Array.isArray(e)
    && Number.isInteger(e.box) && e.box >= 1 && e.box <= 5
    && reciteDate(e.due) && reciteDate(e.last);
}
function reciteRecord(ch, vn, remembered, today){
  const t = today || srsToday(), p = lrGet(ch);
  if(!reciteValid(ch, vn, {box:1, due:t, last:t})) return null;
  const records = {...(p.recite || {})}, old = records[vn];
  // An early or repeated success cannot promote a verse before its due date.
  if(remembered && old && (old.last === t || old.due > t)) return old;
  const box = remembered ? Math.min(5, (old ? old.box : 0) + 1) : 1;
  const entry = {box, due:srsAddDays(t, SRS_DAYS[box]), last:t};
  records[vn] = entry; p.recite = records;
  try{ const all = lrAll(); all[ch] = p; localStorage.setItem('gitaLearn', JSON.stringify(all)); }
  catch(e){ return null; }
  return entry;
}
function reciteDue(ch, today){
  const t = today || srsToday(), p = lrAll()[ch] || {}, records = p.recite || {};
  return Object.keys(records).filter(v=>records[v].due <= t)
    .sort((a,b)=>records[a].due.localeCompare(records[b].due) || a.localeCompare(b));
}
function reciteDueAll(today){
  const t = today || srsToday(), all = lrAll();
  let total = 0, first = null;
  for(let ch=1; ch<=18; ch++){
    const records = (all[ch] && all[ch].recite) || {};
    for(const v in records) if(records[v].due <= t){
      total++;
      if(!first || records[v].due < first.due) first = {ci:ch-1, verse:v, due:records[v].due};
    }
  }
  return {total, first};
}
function reciteDueLabel(n){ return fmt(L('learn_recite_due'), {n:numL(n)}); }
function reciteBarHtml(ci){
  const p = lrAll()[ci+1] || {}, tracked = Object.keys(p.recite || {}).length;
  if(!tracked) return '';
  const due = reciteDue(ci+1);
  return `<div class="lr-srs-bar" id="reciteDueBar"><span class="lr-srs-txt">${esc(due.length ? reciteDueLabel(due.length) : L('learn_recite_caught'))}</span>${due.length ? `<button class="lr-cta sm" onclick="App.learn.reciteOpenDue(${ci})">${esc(L('learn_recite_review'))}</button>` : ''}</div>`;
}
function reciteWelcomeHtml(){
  const d = reciteDueAll();
  return d.total ? `<button type="button" class="w-due" id="reciteDueBtn" onclick="App.learn.reciteOpenDue()">${esc(reciteDueLabel(d.total))} →</button>` : '';
}
function reciteOpenDue(scope, fallback){
  const scoped = Number.isInteger(scope) && scope >= 0;
  const ids = scoped ? reciteDue(scope+1) : [];
  const first = scoped ? (ids.length ? {ci:scope, verse:ids[0]} : null) : reciteDueAll().first;
  if(!first){
    if(scoped) showLearn(scope);
    else if(Number.isInteger(fallback)) showLearn(fallback);
    return;
  }
  const {ci, verse} = first;
  if(!GITA_CH[ci+1] || !GITA_CH[ci+1].themes){
    loadChapter(ci+1).then(()=>reciteOpenDue(scope, fallback)).catch(gitaLoadFail); return;
  }
  const ch = DATA[ci];
  for(let ti=0; ti<ch.themes.length; ti++){
    const k = thVerses(ch.themes[ti]).findIndex(v=>v.n === verse);
    if(k >= 0) return lrRecite(ci, ti, k, false, scoped ? scope : -1);
  }
  // A malformed or obsolete verse id must not trap the reader in a loop.
  showLearn(Number.isInteger(fallback) ? fallback : ci);
}
function reciteChoose(ci, ti, k, remembered, review){
  const at = state.lrAt, ch = DATA[ci], theme = ch && ch.themes[ti];
  const v = theme && thVerses(theme)[k];
  if(!v || !at || at.kind !== 'recite' || at.ti !== ti || at.k !== k || !at.revealed) return;
  if(!reciteRecord(ch.num, v.n, remembered)){
    const el = document.getElementById('reciteError');
    if(el) el.textContent = L('learn_recite_save_failed');
    return;
  }
  if(!remembered) return lrRecite(ci, ti, k, false, review);
  if(Number.isInteger(review)) return reciteOpenDue(review >= 0 ? review : null, ci);
  lrTheme(ci, ti, k);
}
function pReciteNext(ch, vn){
  const p = lrAll()[ch], e = p && p.recite && p.recite[vn];
  return e ? `<p class="lr-recite-note">${esc(fmt(L('learn_recite_next'), {d:numL(e.due)}))}</p>` : '';
}
