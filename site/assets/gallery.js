// Gallery filters and search. The search index (search.json) is fetched on first use, so the page itself stays light.
const chips = [...document.querySelectorAll('.chip')];
const q = document.querySelector('.search');
const grid = document.querySelector('.grid');
const cards = [...grid.querySelectorAll('.card')];
const empty = document.querySelector('.empty');
const count = document.querySelector('.count');
const total = cards.length;

// Same normalisation as tools/build_site.py: lower case, letters and digits only, numbers glued to units ("5 V" -> "5v").
const UNIT = /(\d+(?:\.\d+)?)\s+(v|mv|ma|a|ua|mhz|khz|hz|ohm|kohm|mm|mw|w|bit|bits|uf|nf|pf)\b/g;
const norm = t => t.toLowerCase().replace(/[^a-z0-9.]+/g, ' ').replace(UNIT, '$1$2').replace(/\s+/g, ' ').trim();

let cat = 'all', idx = null, loading = null, timer;

function load() {
  if (!loading) loading = fetch('search.json').then(r => r.json()).then(j => { idx = j; }).catch(() => { idx = {}; });
  return loading;
}

// Every word must appear somewhere in the part's text; words in the name or id rank higher.
function score(card, toks) {
  const name = card.dataset.name, text = (idx && idx[card.dataset.id]) || name;
  let s = 0;
  for (const t of toks) {
    if (!text.includes(t)) return -1;
    if ((' ' + name + ' ').includes(' ' + t + ' ')) s += 6;
    else if (name.includes(t)) s += 3;
    else s += 1;
  }
  return s;
}

async function apply(push) {
  const raw = q.value.trim();
  const toks = norm(raw).split(' ').filter(Boolean);
  if (toks.length && !idx) await load();
  const shown = [];
  for (const c of cards) {
    const sc = (cat === 'all' || c.dataset.cat === cat) ? (toks.length ? score(c, toks) : 0) : -1;
    c.hidden = sc < 0;
    if (sc >= 0) shown.push([sc, c]);
  }
  const frag = document.createDocumentFragment();
  if (toks.length) shown.sort((a, b) => b[0] - a[0]).forEach(([, c]) => frag.appendChild(c));
  else cards.forEach(c => frag.appendChild(c));
  grid.appendChild(frag);
  empty.hidden = shown.length > 0;
  count.textContent = (toks.length || cat !== 'all') ? `${shown.length} of ${total} parts` : `${total} parts`;
  if (push) {
    const u = new URL(location);
    raw ? u.searchParams.set('q', raw) : u.searchParams.delete('q');
    cat !== 'all' ? u.searchParams.set('cat', cat) : u.searchParams.delete('cat');
    history.replaceState(null, '', u);
  }
}

function setCat(b) {
  cat = b.dataset.cat;
  chips.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
}

chips.forEach(b => b.addEventListener('click', () => { setCat(b); apply(true); }));
q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => apply(true), 90); });
q.addEventListener('focus', load, { once: true });
document.addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
  if (e.key === 'Escape' && document.activeElement === q) { q.value = ''; apply(true); }
});

const P = new URLSearchParams(location.search);
const startCat = chips.find(x => x.dataset.cat === P.get('cat'));
if (startCat) setCat(startCat);
if (P.get('q')) q.value = P.get('q');
apply(false);
