// Plan a build: pick a board, add parts, get a pin assignment (auto or by hand), live wiring checks with the
// site's own rules, and a starter sketch. Pin capabilities come from each board's pincaps data when it exists.
import { checkWire, pinAdvice } from './rules.js';
import { arduinoPin, starterSketch } from './sketchgen.js';
import { pinFlags, boardFilters } from './pinfilters.js';

const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const base = '../';
const index = await fetch(`${base}api/parts.json`).then(r => r.json());
const allBoards = (await fetch(`${base}api/boards.json`).then(r => r.json())).boards;
const boards = index.parts.filter(p => p.category === 'board');
const parts = index.parts.filter(p => p.category !== 'board');
const byName = new Map(index.parts.map(p => [p.name.toLowerCase(), p]));
const getPart = id => fetch(`${base}api/parts/${id}.json`).then(r => r.json()).then(j => j.part);

$('#boards').innerHTML = boards.map(b => `<option value="${esc(b.name)}">`).join('');
$('#parts').innerHTML = parts.map(p => `<option value="${esc(p.name)}">`).join('');

const state = { board: null, items: [], filters: new Set(), mode: 'dim' };   // items: {uid, part, assign: {partPinId: boardPinId}}
let uid = 0;

const caps = bp => bp.caps || [];
const isSignalBoardPin = bp => ['gpio', 'analog', 'strap', 'input'].includes(bp.kind) && arduinoPin(bp) !== null;
const name = s => String(s).toUpperCase();

function roleOf(p) {
  const n = name(p.id + ' ' + p.name);
  if (/\bSDA\b|SDI\/SDA|SDA/.test(n)) return 'i2c_sda';
  if (/\bSCL\b/.test(n) && !/SCLK/.test(n)) return 'i2c_scl';
  if (/MOSI|\bSDI\b|\bDIN\b|COPI/.test(n)) return 'spi_mosi';
  if (/MISO|\bSDO\b|\bDOUT\b|CIPO/.test(n)) return 'spi_miso';
  if (/SCK|SCLK|\bCLK\b/.test(n)) return 'spi_sck';
  return null;
}

function supplyFor(item) {
  const b = state.board;
  for (const p of item.part.pins) {
    if (p.kind !== 'power' || !p.accepts) continue;
    const bp = b.pins.find(q => q.id === item.assign[p.id]);
    if (bp && bp.kind === 'power') return bp.volts ?? null;
  }
  return null;
}

// Board pins already taken by a signal (shared buses, power and ground are allowed to repeat).
function used(exceptUid) {
  const u = new Map();
  for (const it of state.items) for (const [pp, bp] of Object.entries(it.assign)) {
    const p = it.part.pins.find(q => q.id === pp);
    if (!p || ['power', 'gnd'].includes(p.kind) || roleOf(p)?.startsWith('i2c')) continue;
    if (it.uid !== exceptUid) u.set(bp, it);
  }
  return u;
}

function autoAssign(item) {
  const b = state.board, a = {}, taken = used(item.uid);
  const free = pred => b.pins.find(bp => pred(bp) && !taken.has(bp.id) && !Object.values(a).includes(bp.id));
  for (const p of item.part.pins) {
    if (p.kind === 'power' && p.accepts) {
      const ok = b.pins.filter(bp => bp.kind === 'power' && bp.id !== 'IOREF' && p.accepts[0] <= (bp.volts ?? -1) && (bp.volts ?? -1) <= p.accepts[1]);
      ok.sort((x, y) => x.volts - y.volts);
      if (ok[0]) a[p.id] = ok[0].id;
    } else if (p.kind === 'gnd') {
      const g = b.pins.find(bp => bp.kind === 'gnd'); if (g) a[p.id] = g.id;
    }
  }
  for (const p of item.part.pins) {
    if (a[p.id] || !['sig_in', 'sig_out', 'io'].includes(p.kind)) continue;
    const role = roleOf(p);
    let bp = null;
    if (role) bp = b.pins.find(q => caps(q).includes(role)) || b.pins.find(q => name(q.name).includes(role.split('_')[1].toUpperCase()) && isSignalBoardPin(q));
    if (!bp && p.kind === 'sig_out' && (item.part.interfaces || []).some(i => /analog/i.test(i)))
      bp = free(q => q.kind === 'analog' || caps(q).some(c => c.startsWith('adc')));
    if (!bp) bp = free(q => isSignalBoardPin(q) && q.kind !== 'strap' && !caps(q).includes('flash') && !caps(q).includes('strap')
      && !(p.kind !== 'sig_out' && (q.kind === 'input' || caps(q).includes('input_only'))) && !caps(q).some(c => c === 'usb_dp' || c === 'usb_dm'));
    if (bp) a[p.id] = bp.id;
  }
  item.assign = a;
}

// ---- pin filters: chips above the plan; board-pin dropdowns list matching pins first, and a pin strip shows which pins match
const pf = document.createElement('section'); pf.className = 'pf pf-js'; pf.id = 'pf-plan'; pf.setAttribute('aria-label', 'Pin filters');
document.querySelector('.plan-grid').before(pf);
const flagsOf = bp => (pinFlags(bp, state.board) || {}).flags;
const matches = bp => { const f = flagsOf(bp); return !!f && [...state.filters].every(x => f.includes(x)); };
function renderFilters() {
  const b = state.board; if (!b) { pf.innerHTML = ''; return; }
  const avail = boardFilters(b); for (const f of [...state.filters]) if (!avail.some(a => a.flag === f)) state.filters.delete(f);
  const pins = b.pins.map(bp => ({ bp, f: pinFlags(bp, b) })).filter(x => x.f), n = pins.filter(x => matches(x.bp)).length;
  pf.innerHTML = `<div class="pf-bar" role="group" aria-label="Show only pins that are">${avail.map(f => `<button type="button" class="pfc" data-pf="${f.flag}" aria-pressed="${state.filters.has(f.flag)}" title="${esc(f.tip)}">${esc(f.label)}</button>`).join('')}
    ${state.filters.size ? '<button type="button" class="pfc" data-pf="">Clear</button>' : ''}<select class="pf-mode" id="pf-mode" aria-label="Hide or highlight"><option value="dim"${state.mode === 'dim' ? ' selected' : ''}>Highlight matches</option><option value="hide"${state.mode === 'hide' ? ' selected' : ''}>Hide other pins</option></select></div>
    <p class="pf-count" aria-live="polite">${state.filters.size ? `${n} of ${pins.length} pins on ${esc(b.name)} match` : `${pins.length} usable pins on ${esc(b.name)}. Pick filters to narrow the board-pin lists below.`}</p>
    <div class="jl" id="pf-strip">${pins.filter(x => !state.filters.size || state.mode === 'dim' || matches(x.bp)).map(x => `<span class="pc t-${x.f.tier} ${state.filters.size && !matches(x.bp) ? 'pf-dim' : state.filters.size ? 'pf-pin' : ''}" title="${esc(x.f.flags.join(', ') || 'no special function')}">${esc(x.bp.name)}</span>`).join('')}</div>`;
}
pf.addEventListener('click', e => { const f = e.target.closest('[data-pf]'); if (!f) return; const v = f.dataset.pf; if (!v) state.filters.clear(); else state.filters.has(v) ? state.filters.delete(v) : state.filters.add(v); render(); });
pf.addEventListener('change', e => { if (e.target.id === 'pf-mode') { state.mode = e.target.value; render(); } });
// the options of a board-pin dropdown: with filters on, matching pins come first (or alone in hide mode); the current choice always stays
function boardOptions(b, sel) {
  const label = bp => `${esc(bp.name)}${caps(bp).length ? ' · ' + esc(caps(bp).slice(0, 3).join(', ')) : ''}`;
  const opt = bp => `<option value="${bp.id}" ${bp.id === sel ? 'selected' : ''}>${label(bp)}</option>`;
  const none = '<option value="">not connected</option>';
  if (!state.filters.size) return none + b.pins.map(opt).join('');
  const yes = b.pins.filter(bp => matches(bp) || bp.id === sel), no = b.pins.filter(bp => !yes.includes(bp));
  return none + `<optgroup label="Match the filters (${yes.length})">${yes.map(opt).join('')}</optgroup>` + (state.mode === 'hide' ? '' : `<optgroup label="Other pins">${no.map(opt).join('')}</optgroup>`);
}

function render() {
  const b = state.board, out = $('#plan');
  renderFilters();
  if (!b) { out.innerHTML = '<p class="note">Choose a board to start.</p>'; return; }
  const taken = new Map();
  let problems = 0;
  const blocks = state.items.map(it => {
    const sv = supplyFor(it);
    const rows = it.part.pins.map(p => {
      const sel = it.assign[p.id] || '';
      const opts = boardOptions(b, sel);
      let msgs = [], advice = [];
      if (sel) {
        const bp = b.pins.find(q => q.id === sel);
        msgs = checkWire(it.part.id, p, b, bp, { supply_v: sv });
        advice = pinAdvice(p, b, bp);
        const shared = ['power', 'gnd'].includes(p.kind) || roleOf(p)?.startsWith('i2c');
        if (!shared) { if (taken.has(sel)) msgs.push(`${bp.name} is already used by ${taken.get(sel)}`); else taken.set(sel, `${it.part.name} ${p.name}`); }
      }
      problems += msgs.length;
      return `<tr><td>${esc(p.name)}</td><td><select data-uid="${it.uid}" data-pin="${p.id}">${opts}</select></td>
        <td>${msgs.length ? msgs.map(m => `<span class="bad">${esc(m)}</span>`).join('<br>') : (sel ? '<span class="ok">ok</span>' : '')}${advice.map(m => `<br><span class="warn">${esc(m)}</span>`).join('')}</td></tr>`;
    }).join('');
    return `<section class="pblock"><header><h3><a href="${base}components/${it.part.id}/">${esc(it.part.name)}</a></h3>
      <span><button type="button" data-auto="${it.uid}">auto-assign</button> <button type="button" data-del="${it.uid}">remove</button></span></header>
      <table class="ptab"><thead><tr><th>Part pin</th><th>Board pin</th><th>Check</th></tr></thead><tbody>${rows}</tbody></table></section>`;
  }).join('');
  out.innerHTML = (state.items.length
    ? `<p class="summary ${problems ? 'bad' : 'ok'}">${problems ? `${problems} problem(s) to fix` : 'Every connection passes the checks.'}</p>${blocks}`
    : '<p class="note">Add a part to plan its wiring.</p>');
  $('#sketch').textContent = sketch();
  const u = new URL(location); u.searchParams.set('board', b.id);
  state.items.length ? u.searchParams.set('parts', state.items.map(i => i.part.id).join(',')) : u.searchParams.delete('parts');
  history.replaceState(null, '', u);
}

function sketch() {
  const b = state.board; if (!b) return '';
  const rows = [];
  for (const it of state.items) for (const p of it.part.pins) {
    const bp = b.pins.find(q => q.id === it.assign[p.id]);
    if (bp && !['power', 'gnd'].includes(p.kind)) rows.push({ partId: it.part.id, partName: it.part.name, pin: p, bp });
  }
  return starterSketch(b, rows);
}

async function setBoard(id) {
  const meta = boards.find(b => b.id === id); if (!meta) return;
  const full = await getPart(id);
  const capsData = allBoards[id] || {};
  state.board = { ...full, pins: full.pins.map(p => ({ ...p, caps: (capsData.pins || []).find(q => q.id === p.id)?.caps || p.caps })) };
  $('#board').value = meta.name;
  state.items.forEach(autoAssign);
  render();
}

async function addPart(id) {
  const meta = parts.find(p => p.id === id); if (!meta || !state.board) return;
  const item = { uid: ++uid, part: await getPart(id), assign: {} };
  state.items.push(item);
  autoAssign(item);
  render();
}

function pick(v, list) {
  v = v.trim().toLowerCase();
  return byName.get(v) || list.find(p => p.id === v) || list.find(p => p.name.toLowerCase().includes(v));
}

$('#board').addEventListener('change', e => { const b = pick(e.target.value, boards); if (b) setBoard(b.id); });
$('#add').addEventListener('click', () => { const p = pick($('#part').value, parts); if (p) { addPart(p.id); $('#part').value = ''; } });
$('#part').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('#add').click(); } });
$('#plan').addEventListener('change', e => {
  const s = e.target.closest('select'); if (!s) return;
  const it = state.items.find(i => i.uid === +s.dataset.uid);
  if (s.value) it.assign[s.dataset.pin] = s.value; else delete it.assign[s.dataset.pin];
  render();
});
$('#plan').addEventListener('click', e => {
  const a = e.target.dataset.auto, d = e.target.dataset.del;
  if (a) { autoAssign(state.items.find(i => i.uid === +a)); render(); }
  if (d) { state.items = state.items.filter(i => i.uid !== +d); render(); }
});
$('#copy').addEventListener('click', e => { navigator.clipboard.writeText($('#sketch').textContent); e.target.textContent = 'copied'; setTimeout(() => e.target.textContent = 'copy sketch', 1400); });

const P = new URLSearchParams(location.search);
await setBoard(P.get('board') || 'esp32-devkitc');
for (const id of (P.get('parts') || '').split(',').filter(Boolean)) await addPart(id);
render();
