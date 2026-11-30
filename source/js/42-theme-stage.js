/* The theme stage — the chapter view since 2026-11-30 (owner: "man doesn't
   like to see a lot of things at once"). The chapter used to print every theme
   as a collapsed outline and, opened, every verse card. Now it shows ONE theme
   as a portrait — label, range, title, description and its verses as a quiet
   contents list — and the reader moves with the arrows, a swipe, the rail or Previous / Next. The
   themes move forward from first to last, then back to first; Previous stops
   at the beginning. A verse row opens the sheet at that verse, with the same
   forward-only wrap inside its theme. "All themes" stays as a collapsed
   list — the escape hatch. The colophon closes the chapter: printed under the
   last theme only, where the chapter ends. Views owns the route; this file
   owns the stage. */
const STAGE_MEMORY = 'gita.theme.v1';
/* Where the reader left each chapter, so returning lands on that theme rather
   than always on the first. Per chapter, in localStorage, tiny. */
function stageRecall(ci){
  try{
    const m = JSON.parse(localStorage.getItem(STAGE_MEMORY) || '{}');
    return m && Number.isInteger(m[ci]) ? m[ci] : null;
  }catch(e){ return null; }
}
function stageRemember(ci, ti){
  try{
    const m = JSON.parse(localStorage.getItem(STAGE_MEMORY) || '{}') || {};
    m[ci] = ti; localStorage.setItem(STAGE_MEMORY, JSON.stringify(m));
  }catch(e){}
}
function stageAnnounce(msg){
  const el = document.getElementById('srStatus');
  if(el) el.textContent = msg;
}
/* "Theme 3 of 19" — the same ne/hi word order Lof() uses (१९ मध्ये ३). */
function themeCountText(cur, total){
  const c = numL(cur + 1), t = numL(total);
  return ['ne','hi'].includes(state.lang)
    ? `${L('theme_sg')} ${t} ${L('of')} ${c}` : `${L('theme_sg')} ${c} ${L('of')} ${t}`;
}
/* The portrait's folio label: the theme's number in the reader's script —
   Latin in English, Devanagari in ne/hi — spelled with its name so it is not
   a bare digit: "Theme 1", "विषय १". Screen readers already have the title
   and the counter, so it is decorative here (aria-hidden). */
function themeLabel(ti){ return `${L('theme_sg')} ${numL(ti + 1)}`; }
/* The rail is the chapter's map and its scrubber: one tick per theme, as wide
   as the theme is long, the current one raised in saffron. ONE control — a
   slider, not nineteen buttons: a single focus stop that ←/→ already move,
   one touch target the full width of the row ( nineteen 6px buttons would be
   a wall in the tab order and under the 24px minimum), and a tap on any tick
   jumps there. The "All themes" list remains the by-name route. */
function stageRailHtml(ch, ti){
  const t = ch.themes[ti];
  return `<div class="stage-rail" id="stageRail" role="slider" tabindex="0" aria-orientation="horizontal"` +
    ` aria-label="${esc(L('stage_theme_jump'))}" aria-valuemin="1" aria-valuemax="${ch.themes.length}"` +
    ` aria-valuenow="${ti + 1}" aria-valuetext="${esc(themeCountText(ti, ch.themes.length) + ' · ' + T(t.titles))}"` +
    ` onclick="stageRailJump(event)">` +
    ch.themes.map((th, i) => `<span class="stage-tick${i === ti ? ' on' : ''}" style="--w:${vCount(th)}" data-i="${i}"></span>`).join('') +
    '</div>';
}
function stageRailJump(ev){
  const tick = ev && ev.target && ev.target.closest ? ev.target.closest('.stage-tick') : null;
  if(tick && state.chapter != null) App.views.theme(state.chapter, Number(tick.getAttribute('data-i')));
}
/* "Verses in this theme": the theme's parts as a quiet table of contents — number and
   title only (the paraphrase is what made the old verse cards heavy), one
   line each, and a tap opens the sheet AT that verse, so the list is also a
   jump. Open from 768px (there is room, and the list is content there),
   closed under it, like "All themes". The open flag is decided here, not in CSS: a closed
   <details> hides its content natively and no stylesheet can undo that. */
function stagePartsHtml(ch, ti){
  const t = ch.themes[ti], ci = DATA.indexOf(ch);
  let si = 0;
  const rows = t.parts.map(p => {
    const s = p.sutras[0], at = si; si += p.sutras.length;
    return `<li><button type="button" class="stage-part" onclick="App.reader.open(${ci},${ti},${at},'theme',null,this)">` +
      `<span class="part-n">${esc(numL(fmtNL(s.n)))}</span><span class="part-t">${esc(T(p.titles))}</span><span class="part-arrow" aria-hidden="true">→</span></button></li>`;
  }).join('');
  const wide = typeof window !== 'undefined' && window.innerWidth >= 768;
  return `<details class="stage-parts" id="stageParts"${wide ? ' open' : ''}>` +
    `<summary><span>${esc(L('stage_in_theme'))}</span><span class="stage-chev" aria-hidden="true">▾</span></summary>` +
    `<h4 class="stage-parts-heading">${esc(L('stage_in_theme'))}</h4>` +
    `<ol class="part-list">${rows}</ol><p class="stage-parts-hint">${esc(L('stage_verse_hint'))}</p></details>`;
}
function stagePortraitHtml(ch, ti, dir){
  const t = ch.themes[ti], n = vCount(t);
  return `<article class="card stage-portrait${dir ? ' stage-' + dir : ''}" aria-labelledby="stageTitle">
      <div class="stage-top">
        <span class="stage-num" aria-hidden="true">${esc(themeLabel(ti))}</span>
        <span class="stage-range">${esc(fmtRangeL(t.range))} · ${numL(n)} ${esc(L('verses'))}</span>
      </div>
      <h3 class="stage-title" id="stageTitle">${esc(T(t.titles))}</h3>
      <p class="stage-desc">${esc(T(t.descs))}</p>
      ${stagePartsHtml(ch, ti)}
    </article>`;
}
function stageContentsHtml(ch, ti){
  const ci = DATA.indexOf(ch);
  return `<details class="stage-contents" id="stageToc">
      <summary><span>${esc(L('stage_all_themes').replace('{n}', numL(ch.themes.length)))}</span><span class="stage-chev" aria-hidden="true">▾</span></summary>
      <ol class="stage-toc">${ch.themes.map((t, i) =>
        `<li><button type="button" class="stage-toc-btn${i === ti ? ' on' : ''}"${i === ti ? ' aria-current="true"' : ''} onclick="App.views.theme(${ci},${i},true)">` +
        `<span class="toc-rng">${esc(fmtRangeL(t.range))}</span><span class="toc-name">${esc(T(t.titles))}</span></button></li>`).join('')}</ol>
    </details>`;
}
/* The chapter's exits: back to its six, and on to the next chapter for a
   sequential reader — the loop never says "done", so this does. */
function stageFoot(ci){
  const ch = DATA[ci], next = DATA[ci + 1];
  return `<div class="back-foot stage-foot"><button class="back-top" onclick="showChapters(${Math.ceil(ch.num / 6)})">${esc(L('back_chapters'))}</button>` +
    (next ? `<button class="back-top stage-next-ch" onclick="showChapter(${ci + 1})">${esc(L('next_chapter'))}</button>` : '') +
    `</div>`;
}
/* Move the open chapter to a theme. The route and the rail/count/portrait
   regions update in place — the page is not re-rendered — so the button that
   was pressed keeps focus and the tabs above do not flash. */
function showThemeStage(ci, ti, fromToc){
  const ch = DATA[ci];
  if(!ch || !ch.themes || !ch.themes.length) return;
  const n = ch.themes.length, at = Math.max(0, Math.min(n - 1, Math.trunc(Number(ti)) || 0));
  const dir = (Math.trunc(Number(ti)) || 0) > (state.theme == null ? at : state.theme) ? 'next' : 'prev';
  App.session.update({theme:at});
  stageRemember(ci, at);
  const rail = document.getElementById('stageRail');
  if(rail) rail.outerHTML = stageRailHtml(ch, at);
  const count = document.getElementById('stageCount');
  if(count) count.textContent = themeCountText(at, n);
  const prev = document.getElementById('stagePrev'), next = document.getElementById('stageNext');
  if(prev) prev.disabled = at === 0;
  if(next) next.textContent = L(at === n - 1 ? 'first_theme' : 'next_theme');
  const slot = document.getElementById('stageSlot');
  if(slot) slot.innerHTML = stagePortraitHtml(ch, at, dir);
  const toc = document.getElementById('stageToc');
  if(toc){
    toc.querySelectorAll('.stage-toc-btn').forEach((b, i) => {
      const on = i === at; b.classList.toggle('on', on);
      if(on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });
    if(fromToc) toc.open = false;
  }
  const flow = document.getElementById('themeStage');
  if(flow){
    const col = Array.from(flow.children).find(el => el.classList.contains('colophon'));
    if(at === n - 1){ if(!col) flow.insertAdjacentHTML('beforeend', colophonHtml(ch)); }
    else if(col) col.remove();
  }
  App.views.persist();
  stageAnnounce(themeCountText(at, n) + ' · ' + T(ch.themes[at].titles));
  if(!GITA_RESTORING && flow && flow.getBoundingClientRect().top < 0)
    flow.scrollIntoView({behavior:'smooth', block:'start'});
}
function themeStep(d){
  if(state.view !== 'chapter' || state.chapter == null || !DATA[state.chapter]) return;
  const at = state.theme || 0, n = DATA[state.chapter].themes.length;
  if(d < 0 && at === 0) return;
  showThemeStage(state.chapter, d > 0 && at === n - 1 ? 0 : at + d);
}
/* Keep the native disclosure in step when the viewport crosses the breakpoint. */
if(typeof window !== 'undefined' && window.matchMedia){
  window.matchMedia('(min-width:768px)').addEventListener('change', ev => {
    const parts = document.getElementById('stageParts');
    if(parts) parts.open = ev.matches;
  });
}
