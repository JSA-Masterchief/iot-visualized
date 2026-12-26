// Progressive enhancement for the static pin-guide filter (tools/guides.py filter_section): without this file the chips are
// radio buttons and CSS (:has) shows one filter at a time. With it, filters combine (a pin must match all), the chips can
// hide or highlight, the choice is kept in the URL (#f=pwm,touch), and the "By job" pin chips follow the same filters.
const sec = document.querySelector('.pf');
if (sec) {
  sec.classList.add('pf-js');
  const bar = sec.querySelector('.pf-bar'), rows = [...sec.querySelectorAll('tr.pr')];
  const jobChips = [...document.querySelectorAll('#jobs a.pc[data-f]')];
  const inputs = [...bar.querySelectorAll('input.pf-r')], active = new Set();
  let mode = 'hide';
  const chips = inputs.filter(i => i.value).map(i => {
    const lab = bar.querySelector(`label[for="${i.id}"]`), b = document.createElement('button');
    b.type = 'button'; b.className = 'pfc'; b.textContent = lab.textContent; b.title = lab.title; b.dataset.f = i.value; b.setAttribute('aria-pressed', 'false');
    i.remove(); lab.replaceWith(b); b.onclick = () => { active.has(b.dataset.f) ? active.delete(b.dataset.f) : active.add(b.dataset.f); apply(); };
    return b;
  });
  bar.querySelector('input#pf-all')?.remove();
  const all = bar.querySelector('label[for="pf-all"]'), clear = document.createElement('button');
  clear.type = 'button'; clear.className = 'pfc'; clear.textContent = 'Clear'; clear.onclick = () => { active.clear(); apply(); };
  all?.replaceWith(clear);
  const sel = document.createElement('select'); sel.className = 'pf-mode'; sel.setAttribute('aria-label', 'Hide or highlight');
  sel.innerHTML = '<option value="hide">Hide other pins</option><option value="dim">Highlight matches</option>'; sel.onchange = () => { mode = sel.value; apply(); };
  bar.append(sel);
  const match = el => [...active].every(f => (el.dataset.f || '').split(' ').includes(f));
  function apply() {
    chips.forEach(b => b.setAttribute('aria-pressed', String(active.has(b.dataset.f))));
    let n = 0;
    for (const r of [...rows, ...jobChips]) {
      const m = !active.size || match(r); if (r.tagName === 'TR' && m) n++;
      r.classList.toggle('pf-off', !m && mode === 'hide'); r.classList.toggle('pf-dim', !m && mode === 'dim'); r.classList.toggle('pf-pin', m && !!active.size && mode === 'dim');
    }
    sec.querySelector('.pf-count').textContent = active.size ? `${n} of ${rows.length} pins match ${[...active].map(f => chips.find(c => c.dataset.f === f).textContent).join(' + ')}` : '';
    sec.querySelector('.pf-none').hidden = !(active.size && n === 0);
    const h = active.size ? '#f=' + [...active].join(',') : ''; try { history.replaceState(null, '', location.pathname + location.search + h); } catch { /* file: or sandbox */ }
  }
  const m = /^#f=([\w,-]+)/.exec(location.hash);
  if (m) for (const f of m[1].split(',')) if (chips.some(c => c.dataset.f === f)) active.add(f);
  apply();
}
