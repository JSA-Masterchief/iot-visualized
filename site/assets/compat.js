// "Will it work?": pick a board and a part, and get the same compatibility answer the part pages use,
// plus a suggested hookup and a list of other boards that work directly.
import { compat } from './rules.js';

const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const base = '../';
const cache = new Map();
const getPart = id => {
  if (!cache.has(id)) cache.set(id, fetch(`${base}api/parts/${id}.json`).then(r => r.json()).then(j => j.part));
  return cache.get(id);
};

const index = await fetch(`${base}api/parts.json`).then(r => r.json());
const allBoards = fetch(`${base}api/boards.json`).then(r => r.json()).then(j => j.boards);
const boards = index.parts.filter(p => p.category === 'board');
const parts = index.parts.filter(p => p.category !== 'board');
const byName = new Map(index.parts.map(p => [p.name.toLowerCase(), p]));
$('#boards').innerHTML = boards.map(b => `<option value="${esc(b.name)}">`).join('');
$('#parts').innerHTML = parts.map(p => `<option value="${esc(p.name)}">`).join('');

const P = new URLSearchParams(location.search);
const named = id => index.parts.find(p => p.id === id)?.name || '';
$('#board').value = named(P.get('board') || 'arduino-uno-r3');
if (P.get('part')) $('#part').value = named(P.get('part'));

function pick(input, list) {
  const v = input.value.trim().toLowerCase();
  return byName.get(v) || list.find(p => p.id === v) || list.find(p => p.name.toLowerCase().includes(v));
}

async function run() {
  const b = pick($('#board'), boards), p = pick($('#part'), parts);
  const out = $('#result');
  if (!b || !p) { out.innerHTML = '<p class="note">Choose a board and a part.</p>'; return; }
  const [board, part] = await Promise.all([getPart(b.id), getPart(p.id)]);
  const r = compat(part, board);
  const u = new URL(location); u.searchParams.set('board', b.id); u.searchParams.set('part', p.id); history.replaceState(null, '', u);

  const ok = r.probs.length === 0;
  const power = part.pins.filter(q => q.kind === 'power' && q.accepts);
  const gnd = part.pins.filter(q => q.kind === 'gnd');
  const sig = part.pins.filter(q => ['sig_in', 'sig_out', 'io'].includes(q.kind));
  const hook = [
    ...power.map(q => `<li><b>${esc(q.name)}</b> needs ${q.accepts[0]}-${q.accepts[1]} V${r.notes.find(n => n.startsWith(q.name)) ? `: use ${esc(r.notes.find(n => n.startsWith(q.name)).split(' from ')[1])}` : ''}</li>`),
    ...gnd.map(q => `<li><b>${esc(q.name)}</b> to a GND pin</li>`),
    ...sig.slice(0, 8).map(q => `<li><b>${esc(q.name)}</b>: ${esc(q.text)}</li>`),
  ].join('');

  out.innerHTML = `
    <div class="verdict ${ok ? 'ok' : 'bad'}"><span class="badge ${ok ? 'ok' : 'bad'}">${ok ? 'works directly' : 'needs care'}</span>
      <h2>${esc(part.name)} on the ${esc(board.name)}</h2></div>
    ${ok ? '<p>No voltage or logic-level problems: the power, ground and signal pins can connect directly.</p>'
         : `<ul class="probs">${r.probs.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`}
    <h3>Hookup</h3><ul class="hook">${hook}</ul>
    <p class="note">Same rules as the build's checker. Read the part page for each pin's details:
      <a href="${base}components/${p.id}/">${esc(part.name)}</a> · <a href="${base}components/${b.id}/">${esc(board.name)}</a></p>
    <h3>Boards that take it directly</h3><div class="alt" id="alt">checking…</div>`;

  const all = await allBoards;
  const good = boards.filter(bb => all[bb.id] && compat(part, all[bb.id]).probs.length === 0);
  $('#alt').innerHTML = good.length
    ? good.map(x => `<a class="tag" href="?board=${x.id}&part=${p.id}">${esc(x.name)}</a>`).join(' ')
    : '<p class="note">None of the boards on the site connects directly; use a level shifter or a different supply.</p>';
}

$('#board').addEventListener('change', run);
$('#part').addEventListener('change', run);
$('#go').addEventListener('click', run);
run();
