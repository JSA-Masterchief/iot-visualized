// Parts catalogue: filters (category, interface, logic level), search, sort, and results shown 48 at a time.
// Every card is in the HTML (so search engines and no-JS visitors see all parts); this only hides and orders them.
const PAGE = 48;
const grid = document.querySelector('.grid');
const cards = [...grid.querySelectorAll('.card')];
const q = document.querySelector('.search');
const sortSel = document.querySelector('.sort select');
const count = document.querySelector('.count');
const empty = document.querySelector('.empty');
const moreBtn = document.querySelector('.more button');
const clearBtn = document.querySelector('.facets .clear');
const facets = document.querySelector('.facets');
const total = cards.length;
const original = new Map(cards.map((c, i) => [c, i]));

// Same normalisation as tools/build_site.py: lower case, letters and digits only, numbers glued to units ("5 V" -> "5v").
const UNIT = /(\d+(?:\.\d+)?)\s+(v|mv|ma|a|ua|mhz|khz|hz|ohm|kohm|mm|mw|w|bit|bits|uf|nf|pf)\b/g;
const norm = t => t.toLowerCase().replace(/[^a-z0-9.]+/g, ' ').replace(UNIT, '$1$2').replace(/\s+/g, ' ').trim();

const gres = document.createElement('div'); gres.className = 'gres'; gres.hidden = true; grid.before(gres);
let idx = null, loading = null, shownLimit = PAGE, timer;
const load = () => (loading ||= fetch('search.json').then(r => r.json()).then(j => { idx = j; }).catch(() => { idx = {}; }));

function state() {
  const pick = n => facets.querySelector(`input[name="${n}"]:checked`)?.value || '';
  return {
    q: q.value.trim(), cat: pick('cat') || 'all', v: pick('v'),
    ifs: [...facets.querySelectorAll('input[name="if"]:checked')].map(i => i.value),
    sort: sortSel.value,
  };
}

// Every word must appear somewhere in the part's text; words in the name or id rank higher.
function score(card, toks) {
  const name = card.dataset.name, text = (idx && idx[card.dataset.id]) || name;
  let s = 0;
  for (const t of toks) {
    if (!text.includes(t)) return -1;
    s += (' ' + name + ' ').includes(' ' + t + ' ') ? 6 : name.includes(t) ? 3 : 1;
  }
  return s;
}

async function apply(push = true) {
  const st = state();
  const toks = norm(st.q).split(' ').filter(Boolean);
  if (toks.length && !idx) await load();
  const hits = [];
  for (const c of cards) {
    if (st.cat !== 'all' && c.dataset.cat !== st.cat) continue;
    if (st.v && !(c.dataset.v && Math.abs(+c.dataset.v - +st.v) < 0.35)) continue;
    if (st.ifs.length) { const have = c.dataset.if.split(' '); if (!st.ifs.every(i => have.includes(i))) continue; }
    const sc = toks.length ? score(c, toks) : 0;
    if (sc >= 0) hits.push([sc, c]);
  }
  const byName = (a, b) => a[1].querySelector('h3').textContent.localeCompare(b[1].querySelector('h3').textContent);
  if (st.sort === 'az') hits.sort(byName);
  else if (st.sort === 'pins') hits.sort((a, b) => parseInt(b[1].querySelector('.cat').textContent.split('·')[1]) - parseInt(a[1].querySelector('.cat').textContent.split('·')[1]));
  else if (toks.length) hits.sort((a, b) => b[0] - a[0] || original.get(a[1]) - original.get(b[1]));
  else hits.sort((a, b) => original.get(a[1]) - original.get(b[1]));

  const show = new Set(hits.slice(0, shownLimit).map(h => h[1]));
  const hitSet = new Set(hits.map(h => h[1]));
  const frag = document.createDocumentFragment();
  hits.forEach(([, c]) => frag.appendChild(c));
  cards.forEach(c => { if (!hitSet.has(c)) frag.appendChild(c); c.hidden = !show.has(c); });
  grid.appendChild(frag);

  const filtered = toks.length || st.cat !== 'all' || st.v || st.ifs.length;
  count.textContent = filtered ? `${hits.length.toLocaleString()} of ${total.toLocaleString()} parts` : `${total.toLocaleString()} parts`;
  // guide pages (pin guides, wiring guides, comparisons) live in search.json under "guide:<path>" keys
  gres.innerHTML = '';
  const gh = toks.length && idx ? Object.entries(idx).filter(([k, v]) => k.startsWith('guide:') && toks.every(t => v.x.includes(t))).slice(0, 8) : [];
  gres.hidden = !gh.length;
  if (gh.length) {
    const h = document.createElement('b'); h.textContent = 'Guides'; gres.appendChild(h);
    gh.forEach(([k, v]) => { const a = document.createElement('a'); a.href = '../' + k.slice(6); a.textContent = v.t; gres.appendChild(a); });
  }
  empty.hidden = hits.length > 0 || gh.length > 0;
  moreBtn.hidden = hits.length <= shownLimit;
  moreBtn.textContent = `Show more (${(hits.length - shownLimit).toLocaleString()} left)`;
  clearBtn.hidden = !(st.cat !== 'all' || st.v || st.ifs.length);

  if (push) {
    const u = new URL(location);
    const set = (k, v) => v ? u.searchParams.set(k, v) : u.searchParams.delete(k);
    set('q', st.q); set('cat', st.cat === 'all' ? '' : st.cat); set('v', st.v); set('if', st.ifs.join(',')); set('sort', st.sort === 'rel' ? '' : st.sort);
    history.replaceState(null, '', u);
  }
}

const reset = () => { shownLimit = PAGE; apply(); };
facets.addEventListener('change', reset);
sortSel.addEventListener('change', reset);
q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(reset, 90); });
q.addEventListener('focus', load, { once: true });
moreBtn.addEventListener('click', () => { shownLimit += PAGE * 2; apply(false); });
clearBtn.addEventListener('click', () => {
  facets.querySelector('input[name="cat"][value="all"]').checked = true;
  facets.querySelector('input[name="v"][value=""]').checked = true;
  facets.querySelectorAll('input[name="if"]').forEach(i => { i.checked = false; });
  reset();
});
const ft = document.querySelector('.ftoggle');
ft.addEventListener('click', () => { const open = facets.classList.toggle('open'); ft.setAttribute('aria-expanded', String(open)); });
document.addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== q && !/input|select|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  if (e.key === 'Escape' && document.activeElement === q) { q.value = ''; reset(); }
});

// restore state from the URL (the header search box on every page submits ?q= here)
const P = new URLSearchParams(location.search);
if (P.get('q')) q.value = P.get('q');
const cat = facets.querySelector(`input[name="cat"][value="${CSS.escape(P.get('cat') || 'all')}"]`); if (cat) cat.checked = true;
const v = facets.querySelector(`input[name="v"][value="${CSS.escape(P.get('v') || '')}"]`); if (v) v.checked = true;
(P.get('if') || '').split(',').filter(Boolean).forEach(i => { const el = facets.querySelector(`input[name="if"][value="${CSS.escape(i)}"]`); if (el) el.checked = true; });
if (P.get('sort')) sortSel.value = P.get('sort');
const hq = document.querySelector('.hsearch input'); if (hq && P.get('q')) hq.value = P.get('q');
apply(false);
