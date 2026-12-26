// Circuit Builder: any of the site's parts and boards, wired pin to pin in 3D (or in a diagram), with the site's
// wiring rules run on every wire. State and logic live in builder-core.js, the 3D stage in builder3d.js.
import {
  emptyCircuit, partOf, labels, pinInfo, autoColor, buildNets, checkCircuit, makeChecker, bom, bomCsv, netlistText, sketchOf,
  toCompact, fromCompact, customRecord, cleanCustom, isCustomId, fromWokwi, markTies, CUSTOM_KINDS, toJSONFile, encodeShare, decodeShare, fromProject, toWokwi, SWATCHES, WIRE_GND, WIRE_POWER,
} from './builder-core.js';
import { createStage } from './builder3d.js';
import { renderSchematic } from './schematic.js';
import { kicadNetlist, wiringCsv } from './netexport.js';
import { BB_KINDS, partRecord, catalogMeta, isBreadboard } from './breadboard.js';
import { initRun } from './builder-run.js';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const base = '../';
const KIND = {
  power: 'Power', gnd: 'Ground', gpio: 'GPIO', analog: 'Analog', input: 'Input only', strap: 'Boot strapping', flash: 'Flash (do not use)',
  uart: 'USB serial', ctl: 'Reset / enable', sig_in: 'Signal in', sig_out: 'Signal out', io: 'Data (both ways)', nc: 'Not connected',
  lead: 'Lead', anode: 'Anode (+)', cathode: 'Cathode (-)', hole: 'Breadboard hole',
};
const CATS = { breadboard: 'Breadboards', board: 'Boards', sensor: 'Sensors', module: 'Modules', output: 'Outputs', display: 'Displays', power: 'Power', ic: 'Chips', basic: 'Basic', wireless: 'Wireless' };
const STORE = 'iotv-builder-v1';

// ---------- data ----------
const index = (await fetch(`${base}api/parts.json`).then(r => r.json())).parts;
const meta = new Map(index.map(p => [p.id, p]));
const P = new Map();                    // id -> full part data (pins etc.), fetched when a part is first used
for (const id of Object.keys(BB_KINDS)) { const m = catalogMeta(id); index.push(m); meta.set(id, m); P.set(id, partRecord(id)); }   // breadboards are built in, not part pages
const ensure = async ids => {
  await Promise.all([...new Set(ids)].filter(id => !P.has(id) && meta.has(id)).map(id =>
    fetch(`${base}api/parts/${id}.json`).then(r => r.json()).then(j => P.set(id, j.part))));
};
let searchIdx = null;
const UNIT = /(\d+(?:\.\d+)?)\s+(v|mv|ma|a|ua|mhz|khz|hz|ohm|kohm|mm|mw|w|bit|bits|uf|nf|pf)\b/g;
const norm = t => t.toLowerCase().replace(/[^a-z0-9.]+/g, ' ').replace(UNIT, '$1$2').replace(/\s+/g, ' ').trim();

const BB_THUMB = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="56" height="42" viewBox="0 0 56 42"><rect x="3" y="6" width="50" height="30" rx="3" fill="#e6e1d0"/><rect x="3" y="19" width="50" height="4" fill="#cfc9b6"/><g fill="#17171c">' + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap(i => [0, 1].map(j => `<rect x="${7 + i * 4.6}" y="${j ? 25 : 12}" width="2.2" height="2.2"/><rect x="${7 + i * 4.6}" y="${j ? 29 : 15.5}" width="2.2" height="2.2"/>`)).join('') + '</g><rect x="5" y="8" width="46" height="1" fill="#c8423a"/><rect x="5" y="33" width="46" height="1" fill="#3d6fb8"/></svg>');

// ---------- state ----------
let circuit = emptyCircuit();
let sel = null;                         // { kind: 'part'|'wire', id }
let pending = null;                     // [uid, pin] while a wire is being drawn
let verdicts = new Map();               // "uid:pin" -> problems if a wire from `pending` ended there
let heads = new Map();                  // "uid:pin" -> chip-level advice (strapping, flash, ADC2 + Wi-Fi...) for a wire ending there
let issues = [], nets = [];
let history = [], future = [];
let view = '3d', tool = 'move', tab = 'checks';
const expanded = new Set();             // diagram blocks showing every pin
let readyOnce = false;

// ---------- stage ----------
const stage = createStage({
  el: $('#bd-3d'), base, P,
  on: {
    select: s => select(s),
    cancel: () => setPending(null),
    pinClick: (uid, pin) => pinClick(uid, pin),
    pinHover: (k, ev) => showTip(k, ev),
    wireHover: (id, ev) => { $('#bd-tip').hidden = id === null; if (id !== null) wireTip(id, ev); },
    dragStart: () => snapshot(),
    dragMove: () => { },
    dragEnd: async uid => { future = []; await replug(uid); touch(false); },
  },
});

// ---------- undo ----------
const snap = () => JSON.stringify(circuit);
function snapshot() { history.push(snap()); if (history.length > 60) history.shift(); future = []; $('#b-undo').disabled = false; }
function restore(s) {
  const keepBlocks = circuit.blocks; circuit = JSON.parse(s); if (keepBlocks) circuit.blocks = keepBlocks; else delete circuit.blocks; pending = null; stage.setPending(null);   // undo covers the circuit, not the Blocks editor (it has its own undo)
  const keep = sel && (sel.kind === 'part' ? circuit.parts.some(p => p.uid === sel.id) : circuit.wires.some(w => w.id === sel.id));
  if (keep) select(sel); else select(null);        // the selection survives an undo when what it points at still exists
  afterChange(true);
}
function undo() { if (!history.length) return; future.push(snap()); restore(history.pop()); $('#b-undo').disabled = !history.length; }
function redo() { if (!future.length) return; history.push(snap()); restore(future.pop()); }
function mutate(fn) { snapshot(); fn(); return afterChange(); }

// ---------- circuit edits ----------
async function addPart(id, at = null) {
  if (!meta.has(id)) return null;
  if (isCustomId(id) && !(circuit.custom || []).some(d => d.id === id)) { const d = customDefs.get(id); if (d) (circuit.custom ||= []).push(d); }
  await ensure([id]);
  const uid = circuit.nextUid++;
  mutate(() => circuit.parts.push({ uid, id, x: at?.x ?? null, z: at?.z ?? null, rot: 0 }));
  select({ kind: 'part', id: uid });
  toast(`Added ${P.get(id).name}`);
  return uid;
}
function removePart(uid) {
  mutate(() => {
    circuit.parts = circuit.parts.filter(p => p.uid !== uid);
    circuit.wires = circuit.wires.filter(w => w.a[0] !== uid && w.b[0] !== uid);
    circuit.plugs = (circuit.plugs || []).filter(g => g.a !== uid && g.bb !== uid);
  });
  if (sel?.id === uid) select(null);
}
async function rotatePart(uid, by = 1) {
  const pl = partOf(circuit, uid), isBB = isBreadboard(P.get(pl.id));
  await mutate(() => {
    pl.rot = ((pl.rot || 0) + by + 4) % 4;
    if (isBB) {          // the parts standing in a breadboard turn with it, about the board's centre
      for (const a of new Set((circuit.plugs || []).filter(g => g.bb === uid).map(g => g.a))) {
        const q = partOf(circuit, a);
        for (let i = 0; i < Math.abs(by); i++) {
          const dx = q.x - pl.x, dz = q.z - pl.z;
          if (by > 0) { q.x = pl.x - dz; q.z = pl.z + dx; } else { q.x = pl.x + dz; q.z = pl.z - dx; }
        }
        q.rot = ((q.rot || 0) + by + 4) % 4;
      }
    }
  });
  if (!isBB) await replug(uid);
}
// After a part is dropped or turned: if its pins are over a breadboard's holes, snap it to the grid and plug them in
async function replug(uid) {
  const pl = partOf(circuit, uid); if (!pl) return;
  const r = stage.plugScan(uid), old = (circuit.plugs || []).filter(g => g.a === uid);
  circuit.plugs = (circuit.plugs || []).filter(g => g.a !== uid).concat(r.plugs);
  if (r.plugs.length) { pl.x += r.dx; pl.z += r.dz; }
  if (!r.plugs.length && !old.length) return;
  await touch(true);
  if (r.plugs.length) toast(r.plugs.length === r.total ? `Plugged ${r.plugs.length} pin${r.plugs.length > 1 ? 's' : ''} into the breadboard` : `${r.plugs.length} of ${r.total} pins are in breadboard holes (the rest do not line up)`);
}
async function duplicatePart(uid) {
  const p = partOf(circuit, uid); if (!p) return;
  await addPart(p.id);
}
function removeWire(id) { mutate(() => { circuit.wires = circuit.wires.filter(w => w.id !== id); }); if (sel?.id === id && sel.kind === 'wire') select(null); }
function addWire(a, b) {
  if (a[0] === b[0] && a[1] === b[1]) return null;
  const id = circuit.nextWid++;
  const color = autoColor(circuit, P, a, b);
  mutate(() => circuit.wires.push({ id, a, b, color }));
  return id;
}

// ---------- pin interaction ----------
function setPending(p) {
  pending = p; verdicts = new Map(); heads = new Map();
  if (p) {
    const ck = makeChecker(circuit, P, nets);
    for (const q of allPins()) {
      if (q.uid === p[0] && q.pin === p[1]) continue;
      const probs = ck.wireProblems({}, p, [q.uid, q.pin]);
      if (probs.length) verdicts.set(`${q.uid}:${q.pin}`, probs);
      else { const adv = ck.wireAdvice({}, p, [q.uid, q.pin]); if (adv.length) heads.set(`${q.uid}:${q.pin}`, adv); }
    }
  }
  stage.setPending(p);
  renderCard();
  stage.setPinColors(p ? (u, pn) => (verdicts.has(`${u}:${pn}`) ? '#ff5a4f' : heads.has(`${u}:${pn}`) ? '#f5a524' : null) : null);
  $('#bd-hint').textContent = p ? `Now ${tool === 'wire' ? 'click' : 'tap'} the other end (Esc cancels)` : (tool === 'wire' ? 'Click a pin, then another pin' : '');
  $('#bd-hint').hidden = !$('#bd-hint').textContent;
  renderDiagramIfOpen();
}
const allPins = () => circuit.parts.flatMap(pl => (P.get(pl.id)?.pins || []).map(pn => ({ uid: pl.uid, pin: pn.id })));
function pinClick(uid, pin) {
  if (!pending) { setPending([uid, pin]); const i = pinInfo(circuit, P, uid, pin); toast(`${labels(circuit, P).get(uid)} ${i?.name}: pick the other end`); return; }
  if (pending[0] === uid && pending[1] === pin) { setPending(null); return; }
  const a = pending, b = [uid, pin];
  const probs = verdicts.get(`${uid}:${pin}`) || [], adv = heads.get(`${uid}:${pin}`) || [];
  setPending(null);
  const id = addWire(a, b);
  if (id) toast(probs.length ? 'Wire added, but the checker found a problem (see Checks)' : adv.length ? 'Wire added, with a warning about that pin (see Checks)' : 'Wire added');
}
function showTip(k, ev) {
  const tip = $('#bd-tip');
  if (!k) { tip.hidden = true; return; }
  const part = P.get(partOf(circuit, k[0])?.id), pin = part?.pins.find(p => p.id === k[1]);
  if (!pin) { tip.hidden = true; return; }
  const probs = pending ? verdicts.get(`${k[0]}:${k[1]}`) : null;
  const lab = labels(circuit, P).get(k[0]);
  tip.innerHTML = `<b>${esc(lab)} · ${esc(pin.name)}</b><span class="k">${esc(KIND[pin.kind] || pin.kind)}${pin.volts != null ? ` · ${pin.volts} V` : ''}${pin.accepts ? ` · takes ${pin.accepts[0]}-${pin.accepts[1]} V` : ''}</span>`
    + `<p>${esc((pin.text || '').slice(0, 240))}${(pin.text || '').length > 240 ? '…' : ''}</p>`
    + (pin.tags?.length ? `<p class="tags">${pin.tags.map(t => `<i>${esc(t)}</i>`).join('')}</p>` : '')
    + [...(pin.traps || [])].sort((x, y) => ['danger', 'warn', 'info'].indexOf(x.sev) - ['danger', 'warn', 'info'].indexOf(y.sev)).slice(0, 2)
      .map(t => `<div class="trap ${esc(t.sev)}"><b>${esc(t.title)}</b><span>${esc(t.text.length > 120 ? t.text.slice(0, 119) + '…' : t.text)}</span><em>${esc(t.ref.length > 90 ? t.ref.slice(0, 89) + '…' : t.ref)}</em></div>`).join('')
    + ((pin.traps || []).length > 2 ? `<p class="tags"><i>+${pin.traps.length - 2} more note${pin.traps.length > 3 ? 's' : ''} on the part page</i></p>` : '')
    + (pending ? (probs ? `<p class="bad">Wiring here: ${esc(probs[0])}</p>` : heads.get(`${k[0]}:${k[1]}`) ? `<p class="warnl">Heads-up: ${esc(heads.get(`${k[0]}:${k[1]}`)[0])}</p>` : `<p class="good">No problem found wiring here</p>`) : '');
  placeTip(tip, ev?.clientX, ev?.clientY, k);
  tip.hidden = false;
}
function wireTip(id, ev) {
  const w = circuit.wires.find(x => x.id === id), tip = $('#bd-tip'); if (!w) return;
  const lab = labels(circuit, P), A = `${lab.get(w.a[0])} ${pinInfo(circuit, P, ...w.a)?.name}`, B = `${lab.get(w.b[0])} ${pinInfo(circuit, P, ...w.b)?.name}`;
  const probs = issues.filter(i => i.wires.includes(id));
  tip.innerHTML = `<b>${esc(A)} to ${esc(B)}</b>${w.via ? `<span class="k">through ${esc(w.via)}</span>` : ''}${probs.map(p => `<p class="bad">${esc(p.msg)}</p>`).join('')}`;
  placeTip(tip, ev?.clientX, ev?.clientY);
}
function placeTip(tip, x, y, k) {
  const rc = $('#bd-stage').getBoundingClientRect();
  if (x == null && k) { const s = stage.pinScreen(...k); if (s) { x = s.x; y = s.y; } }
  if (x == null) return;
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight, px = x - rc.left, py = y - rc.top, M = 8, G = 16;
  // the part card (bottom left) must never sit under the tooltip: try the four sides of the pointer, then the free corners
  const boxes = ['#bd-card', '#bd-hint'].map(s => $(s)).filter(e => e && !e.hidden).map(e => { const b = e.getBoundingClientRect(); return { l: b.left - rc.left - M, t: b.top - rc.top - M, r: b.right - rc.left + M, b: b.bottom - rc.top + M }; });
  const fits = (l, t) => l >= M && t >= M && l + w <= rc.width - M && t + h <= rc.height - M
    && !boxes.some(cr => l < cr.r && l + w > cr.l && t < cr.b && t + h > cr.t);
  const tries = [[px + G, py + G], [px - w - G, py + G], [px + G, py - h - G], [px - w - G, py - h - G],
    [rc.width - w - M, M], [M, M], [rc.width - w - M, rc.height - h - M]];
  const [l, tp] = tries.find(c => fits(...c)) || tries[0];
  tip.style.left = Math.max(M, l) + 'px'; tip.style.top = Math.max(M, tp) + 'px';
}

// ---------- selection ----------
function select(s) {
  sel = s;
  stage.setSelected(s?.kind === 'part' ? s.id : null);
  stage.setSelectedWire(s?.kind === 'wire' ? s.id : null);
  renderCard(); renderPlaced(); renderWires(); renderDiagramIfOpen();
  $('#b-rot').disabled = !(s?.kind === 'part');
  $('#b-del').disabled = !s;
}

// ---------- change pipeline ----------
let saveTimer = 0;
async function afterChange(skipSync = false) {
  for (const w of circuit.wires) if (!w.color) w.color = autoColor(circuit, P, w.a, w.b);
  return touch(true);
}
async function touch(sync) {
  nets = buildNets(circuit, P);
  issues = checkCircuit(circuit, P, nets);
  if (sync) { await stage.sync(circuit, { orient: circuit.parts.some(p => p.x == null) && circuit.parts.length > 1 && circuit.wires.length > 0 }); stage.setSelected(sel?.kind === 'part' ? sel.id : null); }
  stage.setIssues(new Set(issues.filter(i => i.sev === 'error').flatMap(i => i.wires)));
  renderAll();
  runUi.changed();
  clearTimeout(saveTimer); saveTimer = setTimeout(autosave, 400);
}
function autosave() { try { localStorage.setItem(STORE, JSON.stringify(toCompact(circuit))); } catch { } }

// ---------- rendering ----------
function renderAll() {
  $('#bd-name').value !== circuit.name && ($('#bd-name').value = circuit.name);
  $('#bd-empty').hidden = circuit.parts.length > 0;
  renderPlaced(); renderCard(); renderChecks(); renderWires(); renderNets(); renderBom(); renderSketch(); renderDiagramIfOpen();
  $('#b-undo').disabled = !history.length;
}
const sevIcon = { error: '✕', warn: '!', info: 'i' };
function renderChecks() {
  const err = issues.filter(i => i.sev === 'error').length, warn = issues.filter(i => i.sev === 'warn').length;
  const badge = $('#tab-checks .n');
  badge.textContent = err || warn || ''; badge.className = 'n ' + (err ? 'bad' : warn ? 'warn' : '');
  const head = !circuit.parts.length ? '<p class="note">Add parts and wires, then every connection is checked here with the same rules as the part pages and projects.</p>'
    : !circuit.wires.length ? '<p class="note">No wires yet. Switch to Wire and click a pin, then another pin.</p>'
      : err ? `<p class="sum bad">${err} problem${err > 1 ? 's' : ''}${warn ? `, ${warn} warning${warn > 1 ? 's' : ''}` : ''}</p>`
        : warn ? `<p class="sum warn">No errors, ${warn} warning${warn > 1 ? 's' : ''}</p>` : '<p class="sum ok">Every wire passes the checks.</p>';
  $('#checks').innerHTML = head + `<ul class="issues">${issues.map((i, n) => `<li class="s-${i.sev}"><button type="button" data-i="${n}"><b>${sevIcon[i.sev]}</b><span>${esc(i.msg)}</span></button></li>`).join('')}</ul>`;
}
function renderPlaced() {
  const lab = labels(circuit, P);
  $('#placed-n').textContent = circuit.parts.length;
  $('#placed').innerHTML = circuit.parts.map(p => {
    const nw = circuit.wires.filter(w => w.a[0] === p.uid || w.b[0] === p.uid).length;
    const bad = issues.some(i => i.sev === 'error' && i.parts.includes(p.uid));
    return `<li class="${sel?.kind === 'part' && sel.id === p.uid ? 'on' : ''}"><button type="button" data-uid="${p.uid}" class="pli"><i class="cat c-${P.get(p.id)?.category}"></i><span>${esc(lab.get(p.uid))}</span><em>${nw ? nw + ' wire' + (nw > 1 ? 's' : '') : ''}</em>${bad ? '<b class="dot"></b>' : ''}</button></li>`;
  }).join('') || '<li class="empty">Nothing placed yet</li>';
}
function renderCard() {
  const card = $('#bd-card');
  if (!sel || pending || (tool === 'wire' && sel.kind === 'part')) { card.hidden = true; return; }
  const lab = labels(circuit, P);
  if (sel.kind === 'part') {
    const pl = partOf(circuit, sel.id); if (!pl) { card.hidden = true; return; }
    const part = P.get(pl.id), mine = issues.filter(i => i.parts.includes(pl.uid) && i.sev !== 'info');
    card.innerHTML = `<header><b>${esc(lab.get(pl.uid))}</b><button type="button" class="x" data-act="deselect" aria-label="Close">×</button></header>
      <p class="sub">${esc(CATS[part.category] || part.category)} · ${part.pins.length} pins · ${part.custom ? '<b class="warn">custom: not verified</b>' : `<a href="${base}components/${pl.id}/" target="_blank" rel="noopener">part page</a>`}</p>
      <div class="row"><button type="button" data-act="rot">Rotate 90°</button><button type="button" data-act="dup">Duplicate</button><button type="button" data-act="del" class="danger">Delete</button></div>
      ${mine.length ? `<ul class="mlist">${mine.slice(0, 3).map(i => `<li class="s-${i.sev}">${esc(i.msg)}</li>`).join('')}</ul>` : ''}`;
  } else {
    const w = circuit.wires.find(x => x.id === sel.id); if (!w) { card.hidden = true; return; }
    const mine = issues.filter(i => i.wires.includes(w.id));
    card.innerHTML = `<header><b>${esc(lab.get(w.a[0]))} ${esc(pinInfo(circuit, P, ...w.a)?.name)} → ${esc(lab.get(w.b[0]))} ${esc(pinInfo(circuit, P, ...w.b)?.name)}</b><button type="button" class="x" data-act="deselect" aria-label="Close">×</button></header>
      <div class="swatches" role="group" aria-label="Wire colour">${SWATCHES.map(c => `<button type="button" class="sw" data-color="${c}" style="--c:${c}" aria-label="Colour ${c}" aria-pressed="${w.color === c}"></button>`).join('')}<label class="sw custom" title="Custom colour"><input type="color" data-act="color" value="${w.color || '#4fb3ff'}" aria-label="Custom wire colour"></label></div>
      <label class="via">Resistor in this wire<input type="text" data-act="via" list="bd-ohms" placeholder="none (e.g. 220 Ohm)" value="${esc(w.via || '')}" autocomplete="off"></label>
      <div class="row"><button type="button" data-act="delw" class="danger">Delete wire</button></div>
      ${mine.length ? `<ul class="mlist">${mine.map(i => `<li class="s-${i.sev}">${esc(i.msg)}</li>`).join('')}</ul>` : '<p class="good">No problems on this wire</p>'}`;
  }
  card.hidden = false;
}
function renderWires() {
  const lab = labels(circuit, P);
  const opts = uidSel => circuit.parts.map(p => `<option value="${p.uid}" ${p.uid === uidSel ? 'selected' : ''}>${esc(lab.get(p.uid))}</option>`).join('');
  $('#wlist').innerHTML = circuit.wires.map(w => {
    const bad = issues.some(i => i.sev === 'error' && i.wires.includes(w.id));
    return `<li class="${sel?.kind === 'wire' && sel.id === w.id ? 'on' : ''} ${bad ? 'bad' : ''}"><button type="button" data-wid="${w.id}"><i style="background:${w.color}"></i><span>${esc(lab.get(w.a[0]))} <b>${esc(pinInfo(circuit, P, ...w.a)?.name)}</b> → ${esc(lab.get(w.b[0]))} <b>${esc(pinInfo(circuit, P, ...w.b)?.name)}</b>${w.via ? ` <em>via ${esc(w.via)}</em>` : ''}</span></button></li>`;
  }).join('') || '<li class="empty">No wires yet</li>';
  const keep = ['#wf-a', '#wf-b'].map(s => $(s)?.value);
  $('#wform-parts').innerHTML = `<label>From<select id="wf-a" aria-label="From part">${opts(+keep[0])}</select><select id="wf-ap" aria-label="From pin"></select></label>
    <label>To<select id="wf-b" aria-label="To part">${opts(+keep[1] || circuit.parts[1]?.uid)}</select><select id="wf-bp" aria-label="To pin"></select></label>
    <button type="button" id="wf-add" class="primary">Add wire</button>`;
  const fill = (ps, pp) => { const pl = partOf(circuit, +$(ps).value), pins = P.get(pl?.id)?.pins || []; $(pp).innerHTML = pins.map(p => `<option value="${esc(p.id)}">${esc(p.name)} (${esc(KIND[p.kind] || p.kind)})</option>`).join(''); };
  fill('#wf-a', '#wf-ap'); fill('#wf-b', '#wf-bp');
  $('#wf-a').onchange = () => fill('#wf-a', '#wf-ap'); $('#wf-b').onchange = () => fill('#wf-b', '#wf-bp');
  $('#wf-add').onclick = () => {
    const a = [+$('#wf-a').value, $('#wf-ap').value], b = [+$('#wf-b').value, $('#wf-bp').value];
    if (!a[0] || !b[0]) return toast('Add parts first');
    const id = addWire(a, b); if (id) select({ kind: 'wire', id }); else toast('Pick two different pins');
  };
}
function renderNets() {
  const lab = labels(circuit, P);
  $('#nets').innerHTML = nets.length ? `<table class="ntab"><thead><tr><th>Net</th><th>Pins on it</th></tr></thead><tbody>${nets.map(n =>
    `<tr><td><b>${esc(n.name)}</b></td><td>${n.pins.map(([u, p]) => `<span>${esc(lab.get(u))}.<b>${esc(pinInfo(circuit, P, u, p)?.name ?? p)}</b></span>`).join('')}</td></tr>`).join('')}</tbody></table>`
    : '<p class="note">Every group of pins joined by wires becomes a net. Nothing is wired yet.</p>';
}
function renderBom() {
  const b = bom(circuit, P);
  $('#bom').innerHTML = !b.parts.length ? '<p class="note">The bill of materials fills in as you add parts.</p>' :
    `<table class="ntab"><thead><tr><th>Qty</th><th>Part</th></tr></thead><tbody>${b.parts.map(r => `<tr><td>${r.qty}</td><td><a href="${base}${r.url}" target="_blank" rel="noopener">${esc(r.name)}</a> <em>${esc(CATS[r.category] || r.category)}</em></td></tr>`).join('')}
    ${b.inline.map(r => `<tr><td>${r.qty}</td><td>Resistor ${esc(r.value)} <em>from wires</em></td></tr>`).join('')}</tbody></table>`;
}
function renderSketch() { $('#sketch').textContent = sketchOf(circuit, P); }

// ---------- diagram view ----------
function renderDiagramIfOpen() { if (view === '2d') renderDiagram(); else if (view === 'sch') renderSchem(); }
function renderSchem() {
  const host = $('#bd-sch'), r = renderSchematic(circuit, P, { theme: 'dark', title: false });
  host.innerHTML = r.svg || '<p class="note" style="padding:18px">Wire some parts and the schematic is drawn here from the nets.</p>';
}
const short = (t, n) => (t.length > n ? t.slice(0, n - 1) + '…' : t);
function renderDiagram() {
  const host = $('#bd-2d'), lab = labels(circuit, P);
  if (!circuit.parts.length) { host.innerHTML = ''; return; }
  const hostW = host.clientWidth || 900, narrow = hostW < 700;        // on a phone the blocks shrink so the whole diagram fits the width
  const W = narrow ? Math.max(132, Math.floor((hostW - 28 - 64) / 2)) : 230, CH = narrow ? 64 : 170, ROW = 22, HEAD = 38, GAP = 20;
  const boards = circuit.parts.filter(p => P.get(p.id)?.category === 'board'), others = circuit.parts.filter(p => P.get(p.id)?.category !== 'board');
  const col = new Map(), height = { l: 0, r: 0 };
  const wired = uid => new Set(circuit.wires.flatMap(w => [w.a, w.b]).filter(e => e[0] === uid).map(e => e[1]));
  const shown = p => { const wd = wired(p.uid), pins = P.get(p.id).pins; return expanded.has(p.uid) ? pins : pins.filter(x => wd.has(x.id)); };
  const hOf = p => HEAD + Math.max(1, shown(p).length) * ROW + 10;
  const hasBoard = boards.length > 0;
  // boards on the right, everything else on the left (wires between the two columns stay short and uncrossed)
  boards.forEach(p => { col.set(p.uid, 'r'); height.r += hOf(p) + GAP; });
  others.forEach(p => {
    let side = 'l';
    if (!hasBoard) {                // no board: keep wired parts together, otherwise balance the columns
      const mate = circuit.wires.map(w => w.a[0] === p.uid ? w.b[0] : w.b[0] === p.uid ? w.a[0] : null).find(u => u && col.has(u));
      side = mate ? col.get(mate) : height.l <= height.r ? 'l' : 'r';
    }
    col.set(p.uid, side); height[side] += hOf(p) + GAP;
  });
  const xs = { l: 14, r: 14 + W + CH };
  const pos = new Map(), blocks = [], y0 = { l: 14, r: 14 };
  for (const p of circuit.parts) {
    const c = col.get(p.uid), x = xs[c], y = y0[c], pins = shown(p);
    pins.forEach((pn, i) => pos.set(`${p.uid}:${pn.id}`, { x, y: y + HEAD + i * ROW + ROW / 2, c, pn }));
    blocks.push({ p, x, y, h: hOf(p), pins }); y0[c] += hOf(p) + GAP;
  }
  const side = uid => (col.get(uid) === 'l' ? 'r' : 'l');      // which edge a pin's dot sits on: the one facing the other column
  const dot = (uid, pin) => { const q = pos.get(`${uid}:${pin}`); if (!q) return null; const s = side(uid); return { x: q.x + (s === 'r' ? W : 0), y: q.y, s }; };
  const H = Math.max(y0.l, y0.r) + 6, Wd = xs.r + W + 14;
  const bad = new Set(issues.filter(i => i.sev === 'error').flatMap(i => i.wires));
  const out = [`<svg class="wdiag bd-svg" viewBox="0 0 ${Wd} ${H}" width="100%" style="max-width:${Wd}px" role="group" aria-label="Wiring diagram">`];
  for (const b of blocks) {
    out.push(`<g class="blk-g ${sel?.kind === 'part' && sel.id === b.p.uid ? 'sel' : ''}"><rect class="blk" x="${b.x}" y="${b.y}" width="${W}" height="${b.h - 4}" rx="10"/>
      <g class="hd" data-toggle="${b.p.uid}" tabindex="0" role="button" aria-label="${esc(lab.get(b.p.uid))}: show ${expanded.has(b.p.uid) ? 'wired pins only' : 'all pins'}"><rect x="${b.x}" y="${b.y}" width="${W}" height="${HEAD - 6}" rx="10" fill="transparent"/><text class="bt" x="${b.x + 12}" y="${b.y + 22}">${esc(short(lab.get(b.p.uid), narrow ? 13 : 21))}</text><text class="tg" x="${b.x + W - 12}" y="${b.y + 22}" text-anchor="end">${expanded.has(b.p.uid) ? '−' : '+'}${narrow ? '' : ' pins'}</text></g>`);
    if (!b.pins.length) out.push(`<text class="pn mute" x="${b.x + 12}" y="${b.y + HEAD + 14}">no wires yet</text>`);
    for (const pn of b.pins) {
      const d = dot(b.p.uid, pn.id), left = d.s === 'l', v = verdicts.get(`${b.p.uid}:${pn.id}`);
      const isP = pending && pending[0] === b.p.uid && pending[1] === pn.id;
      out.push(`<g class="pin ${isP ? 'pend' : ''} ${v ? 'badpin' : ''}" data-uid="${b.p.uid}" data-pin="${esc(pn.id)}" tabindex="0" role="button" aria-label="${esc(pn.name)}, ${esc(KIND[pn.kind] || pn.kind)}"><title>${esc(pn.name)}: ${esc((pn.text || '').slice(0, 160))}</title>
        <rect x="${b.x + 2}" y="${d.y - ROW / 2}" width="${W - 4}" height="${ROW}" fill="transparent"/>
        <text class="pn" x="${left ? b.x + 16 : b.x + W - 16}" y="${d.y + 4}" text-anchor="${left ? 'start' : 'end'}">${esc(pn.name)}</text><circle class="pd k-${pn.kind}" cx="${d.x}" cy="${d.y}" r="5"/></g>`);
    }
    out.push('</g>');
  }
  circuit.wires.forEach((w, i) => {
    const a = dot(...w.a), b = dot(...w.b); if (!a || !b) return;
    const dx = Math.max(narrow ? 24 : 60, Math.min(160, Math.abs(b.x - a.x) / 2));
    const ca = a.x + (a.s === 'r' ? dx : -dx), cb = b.x + (b.s === 'r' ? dx : -dx);
    const d = `M${a.x},${a.y} C${ca},${a.y} ${cb},${b.y} ${b.x},${b.y}`;
    const mx = (a.x + b.x) / 2 + (a.s === b.s ? (a.s === 'r' ? dx * 0.75 : -dx * 0.75) : 0), my = (a.y + b.y) / 2;
    out.push(`<g class="wr ${bad.has(w.id) ? 'bad' : ''} ${sel?.kind === 'wire' && sel.id === w.id ? 'hot' : ''}" data-wid="${w.id}"><path class="hit" d="${d}"/><path d="${d}" stroke="${w.color}"/>`
      + (w.via ? `<g transform="translate(${mx},${my})"><rect class="res" x="-17" y="-7" width="34" height="14" rx="4"/><text class="rv" y="4" text-anchor="middle">${esc(w.via.replace(/\s*ohms?/i, 'Ω'))}</text></g>` : '') + '</g>');
  });
  out.push('</svg>');
  host.innerHTML = out.join('');
}

// ---------- parts picker ----------
let cat = 'all', shownN = 40, qText = '';
async function renderResults() {
  const toks = norm(qText).split(' ').filter(Boolean);
  if (toks.length && !searchIdx) searchIdx = await fetch(`${base}search.json`).then(r => r.json()).catch(() => ({}));
  const hits = [];
  for (const p of index) {
    if (cat !== 'all' && p.category !== cat) continue;
    let s = 0;
    if (toks.length) {
      const nm = norm(p.name), text = searchIdx?.[p.id] || nm + ' ' + norm(p.summary);
      for (const t of toks) { if (!text.includes(t) && !p.id.includes(t)) { s = -1; break; } s += (' ' + nm + ' ').includes(' ' + t + ' ') ? 6 : nm.includes(t) ? 3 : 1; }
    }
    if (s >= 0) hits.push([s, p]);
  }
  if (toks.length) hits.sort((a, b) => b[0] - a[0]); else hits.sort((a, b) => (a[1].category === 'board' ? 0 : 1) - (b[1].category === 'board' ? 0 : 1) || a[1].name.localeCompare(b[1].name));
  $('#res-n').textContent = `${hits.length} of ${index.length} parts`;
  $('#results').innerHTML = hits.slice(0, shownN).map(([, p]) =>
    `<li><button type="button" data-add="${p.id}" aria-label="Add ${esc(p.name)}"><img src="${p.thumb ? p.thumb : p.virtual ? BB_THUMB : `${base}components/${p.id}/thumb.webp`}" alt="" width="56" height="42" loading="lazy"><span class="nm">${esc(p.name)}</span><span class="mt">${esc(CATS[p.category] || p.category)} · ${p.pins} pins</span><b>+</b></button></li>`).join('')
    || '<li class="empty">No part matches. Try fewer words.</li>';
  $('#more').hidden = hits.length <= shownN;
}

// ---------- toast ----------
let toastT = 0;
function toast(msg) { const t = $('#bd-toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 2600); }

// ---------- files ----------
const download = (name, text, type = 'application/json') => {
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], { type })); a.download = name;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
};
const slug = () => (circuit.name || 'circuit').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'circuit';
// ---------- custom parts (defined in the circuit; see custom-part.js) ----------
const CUSTOM_THUMB = color => 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="56" height="42" viewBox="0 0 56 42"><rect x="6" y="10" width="44" height="24" rx="3" fill="${color}"/><g fill="#d9b25f">${[0, 1, 2, 3, 4].map(i => `<rect x="${12 + i * 8}" y="4" width="2" height="8"/>`).join('')}</g><text x="28" y="27" font-size="9" text-anchor="middle" fill="#fff" font-family="monospace">custom</text></svg>`);
function registerCustom(def) {
  const rec = customRecord(def); P.set(def.id, rec); customDefs.set(def.id, def);
  const m = { id: def.id, name: rec.name, category: 'basic', summary: rec.summary, pins: rec.pins.length, virtual: true, thumb: CUSTOM_THUMB(def.color) };
  const at = index.findIndex(p => p.id === def.id); if (at >= 0) index[at] = m; else index.push(m);
  meta.set(def.id, m);
}
function forgetCustom() { for (const id of [...meta.keys()].filter(isCustomId)) { meta.delete(id); P.delete(id); const i = index.findIndex(p => p.id === id); if (i >= 0) index.splice(i, 1); } }
async function loadCircuit(c, { orient = false } = {}) {
  forgetCustom(); for (const d of c.custom || []) registerCustom(d);
  const ok = c.parts.filter(p => meta.has(p.id)), dropped = c.parts.length - ok.length;
  if (dropped) { const keep = new Set(ok.map(p => p.uid)); c.parts = ok; c.wires = c.wires.filter(w => keep.has(w.a[0]) && keep.has(w.b[0])); toast(`${dropped} part(s) in that file are not on this site and were skipped`); }
  await ensure(c.parts.map(p => p.id));
  c.wires = c.wires.filter(w => pinInfo(c, P, ...w.a) && pinInfo(c, P, ...w.b));
  c.plugs = (c.plugs || []).filter(g => c.parts.some(p => p.uid === g.a) && c.parts.some(p => p.uid === g.bb) && pinInfo(c, P, g.a, g.pin) && pinInfo(c, P, g.bb, g.hole));
  circuit = c; history = []; future = []; sel = null; pending = null; stage.setPending(null);
  for (const w of circuit.wires) if (!w.color) w.color = autoColor(circuit, P, w.a, w.b);
  nets = buildNets(circuit, P); issues = checkCircuit(circuit, P, nets);
  const moved = await stage.sync(circuit, { orient });
  stage.setSelected(null); stage.setSelectedWire(null);
  stage.fit();
  await touch(false);
  select(null);
  return moved;
}
async function openProject(id) {
  const all = await fetch(`${base}api/projects.json`).then(r => r.json());
  const pj = all[id]; if (!pj) return toast('Unknown project');
  await loadCircuit(fromProject(pj), { orient: true });
  toast(`Loaded "${pj.title}"`);
}
async function shareLink() {
  const enc = await encodeShare(circuit);
  const url = `${location.origin}${location.pathname}#${enc}`;
  history_replace(url);
  const box = $('#share-url'); box.value = url; $('#share-row').hidden = false;
  let copied = false;
  try { await Promise.race([navigator.clipboard.writeText(url).then(() => { copied = true; }), new Promise(r => setTimeout(r, 1200))]); } catch { }
  if (copied) toast(`Share link copied (${url.length} characters)`);
  else { setTab('export'); box.focus(); box.select(); toast('Copy the link from the Export tab'); }
  return url;
}
const history_replace = url => { try { window.history.replaceState(null, '', url); } catch { } };
let wokwiData = null;
const customDefs = new Map();           // custom parts defined this session (so one can be added again after New circuit)
async function exportWokwi() {
  wokwiData ||= await fetch(`${base}api/wokwi.json`).then(r => r.json());
  const res = toWokwi(circuit, P, wokwiData);
  const box = $('#wokwi-out');
  if (!res.diagram) { box.innerHTML = `<p class="bad">None of these parts has a Wokwi equivalent.</p>`; return; }
  const json = JSON.stringify(res.diagram, null, 1);
  box.innerHTML = `<p class="good">${res.diagram.parts.length} parts and ${res.diagram.connections.length} connections exported.</p>`
    + (res.skipped.length ? `<p class="note">Left out:</p><ul class="mlist">${res.skipped.map(s => `<li class="warn">${esc(s)}</li>`).join('')}</ul>` : '')
    + `<div class="row">${res.newUrl ? `<a class="btn primary" href="${res.newUrl}" target="_blank" rel="noopener">Open a new Wokwi project</a>` : ''}<button type="button" id="wk-dl" class="btn">Download diagram.json</button></div>`
    + `<p class="note">In Wokwi, replace the project's <code>diagram.json</code> with this file, then paste the starter sketch from the Sketch tab.</p>`;
  $('#wk-dl').onclick = () => download('diagram.json', json);
}

// ---------- Wokwi import ----------
async function importWokwi(file) {
  wokwiData ||= await fetch(`${base}api/wokwi.json`).then(r => r.json());
  let json, res;
  try { json = JSON.parse(await file.text()); } catch { toast('That file is not JSON'); return; }
  try { res = fromWokwi(json, wokwiData); } catch { toast('That does not look like a Wokwi diagram.json'); return; }
  const box = $('#wokwi-out');
  const list = (cls, arr) => arr.length ? `<ul class="mlist">${arr.map(x => `<li class="${cls}">${esc(x)}</li>`).join('')}</ul>` : '';
  if (!res.circuit.parts.length) { setTab('export'); box.innerHTML = `<p class="bad">Nothing in ${esc(file.name)} has an equivalent part here.</p>${list('warn', res.skipped)}`; toast('No parts could be imported'); return; }
  if (circuit.parts.length && !confirm('Replace the circuit on the stage with the imported Wokwi diagram?')) return;
  res.circuit.name = 'Wokwi: ' + file.name.replace(/\.json$/i, '').slice(0, 60);
  await loadCircuit(res.circuit, { orient: true });
  const ties = markTies(circuit, P); if (ties) await touch(false);
  setTab('export');
  box.innerHTML = `<p class="good">Imported ${res.counts.parts} parts and ${res.counts.wires} wires${res.counts.resistors ? ` (${res.counts.resistors} resistor${res.counts.resistors > 1 ? 's' : ''} became series resistors on wires)` : ''} from ${esc(file.name)}.</p>`
    + (res.skipped.length ? `<p class="note">Not imported (listed, not guessed):</p>${list('warn', res.skipped)}` : '<p class="note">Every part and wire in the file was imported.</p>')
    + (res.notes.length ? `<p class="note">Choices made:</p>${list('', res.notes)}` : '')
    + (ties ? `<p class="note">${ties} input pin(s) wired straight to ground or a supply were marked as deliberate ties (Wokwi has no such flag).</p>` : '')
    + `<p class="note">Positions are laid out automatically. Part colours, labels and Wokwi attributes other than resistor values are not carried over.</p>`;
  toast(`Imported ${res.counts.parts} parts, ${res.counts.wires} wires${res.skipped.length ? `; ${res.skipped.length} item(s) left out` : ''}`);
}

// ---------- custom part creator ----------
function customDialog() {
  let dlg = $('#cp-dlg'); if (dlg) { dlg.querySelector('form').reset(); fillRows(dlg); return dlg; }
  if (!$('#cp-css')) document.head.insertAdjacentHTML('beforeend', `<style id="cp-css">#cp-dlg{border:1px solid var(--line2);border-radius:14px;background:var(--panel);color:var(--ink);padding:18px;max-width:min(560px,94vw);width:100%}#cp-dlg::backdrop{background:rgba(0,0,0,.6)}
#cp-dlg h2{margin:0 0 4px;font-size:20px}#cp-dlg .fld{display:grid;gap:4px;margin:10px 0;font:12px var(--mono);color:var(--ink2)}#cp-dlg input,#cp-dlg select{font:13px var(--mono);background:var(--panel2);color:var(--ink);border:1px solid var(--line2);border-radius:10px;padding:8px 10px;min-width:0}
#cp-dlg .dims{display:grid;grid-template-columns:repeat(3,1fr) 70px;gap:8px}#cp-dlg .prow{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1.2fr) 80px 36px;gap:6px;margin:4px 0}#cp-dlg .prow button{padding:0}
#cp-dlg .warnbox{border-left:3px solid var(--warn,#f5a524);padding:6px 10px;font:12px/1.4 var(--mono);color:var(--ink2);margin:10px 0}#cp-dlg .acts{display:flex;gap:8px;justify-content:flex-end;margin-top:14px;flex-wrap:wrap}#cp-dlg .err{color:var(--bad,#ff6b6b);font:12px var(--mono);min-height:16px}</style>`);
  dlg = document.createElement('dialog'); dlg.id = 'cp-dlg';
  dlg.innerHTML = `<form method="dialog" id="cp-form"><h2>Custom part</h2><p class="note">Define a part this site does not have. It is placed and wired like any other part and saved inside the circuit (file and share link).</p>
<div class="warnbox">Custom part: <b>not verified</b>. The wire checks use the pin kinds and voltages you type here, not a datasheet, and the part is labelled "(custom)" everywhere.</div>
<label class="fld">Name<input name="name" maxlength="40" required placeholder="e.g. My level shifter" autocomplete="off"></label>
<div class="fld">Box size in mm (width, depth, height) and colour<div class="dims"><input name="w" type="number" min="4" max="120" value="24" aria-label="Width mm"><input name="d" type="number" min="4" max="120" value="14" aria-label="Depth mm"><input name="h" type="number" min="1" max="60" value="6" aria-label="Height mm"><input name="color" type="color" value="#3a6ea5" aria-label="Colour"></div></div>
<label class="fld">Picture on top (optional, shrunk to fit)<input name="img" type="file" accept="image/*"></label>
<div class="fld">Pins: name, kind, volts (for a supply pin)<div id="cp-rows"></div><button type="button" id="cp-add" class="btn">+ Add pin</button></div>
<p class="err" id="cp-err" role="alert"></p>
<div class="acts"><button type="button" class="btn" id="cp-cancel">Cancel</button><button type="submit" class="btn primary" id="cp-ok">Create and place</button></div></form>`;
  document.body.append(dlg);
  dlg.querySelector('#cp-add').onclick = () => addRow(dlg);
  dlg.querySelector('#cp-cancel').onclick = () => dlg.close();
  dlg.querySelector('#cp-form').onsubmit = async e => { e.preventDefault(); await submitCustom(dlg); };
  fillRows(dlg); return dlg;
}
function addRow(dlg, name = '', kind = 'io', volts = '') {
  const r = document.createElement('div'); r.className = 'prow';
  r.innerHTML = `<input class="pn" value="${esc(name)}" placeholder="pin name" maxlength="20" aria-label="Pin name"><select class="pk" aria-label="Pin kind">${CUSTOM_KINDS.map(k => `<option${k === kind ? ' selected' : ''}>${k}</option>`).join('')}</select><input class="pv" type="number" step="0.1" value="${volts}" placeholder="V" aria-label="Volts"><button type="button" class="btn" aria-label="Remove pin">x</button>`;
  r.querySelector('button').onclick = () => r.remove(); dlg.querySelector('#cp-rows').append(r);
}
function fillRows(dlg) { dlg.querySelector('#cp-rows').replaceChildren(); [['VCC', 'power', 3.3], ['GND', 'gnd', ''], ['SIG', 'io', '']].forEach(a => addRow(dlg, ...a)); dlg.querySelector('#cp-err').textContent = ''; }
async function shrinkImage(file) {
  const url = URL.createObjectURL(file);
  try {
    const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = url; });
    const k = Math.min(1, 192 / Math.max(img.width, img.height)), cv = document.createElement('canvas'); cv.width = Math.max(1, Math.round(img.width * k)); cv.height = Math.max(1, Math.round(img.height * k));
    cv.getContext('2d').drawImage(img, 0, 0, cv.width, cv.height); return cv.toDataURL('image/jpeg', 0.8);
  } finally { URL.revokeObjectURL(url); }
}
async function submitCustom(dlg) {
  const f = dlg.querySelector('form'), err = dlg.querySelector('#cp-err'), v = n => f.elements[n].value;
  const pins = [...dlg.querySelectorAll('.prow')].map(r => ({ name: r.querySelector('.pn').value, kind: r.querySelector('.pk').value, volts: r.querySelector('.pv').value })).filter(p => p.name.trim());
  if (!pins.length) { err.textContent = 'Add at least one pin with a name.'; return; }
  const names = pins.map(p => p.name.trim().toLowerCase()); if (new Set(names).size !== names.length) { err.textContent = 'Two pins have the same name.'; return; }
  const bad = pins.find(p => p.kind === 'power' && p.volts === ''); if (bad) { err.textContent = `Pin ${bad.name}: a power pin needs its voltage (use "accepts" style checks only on real parts).`; return; }
  let image; const file = f.elements.img.files[0]; if (file) { try { image = await shrinkImage(file); } catch { err.textContent = 'That image could not be read.'; return; } }
  const slugN = v('name').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'part';
  let id = 'custom-' + slugN; for (let k = 2; (circuit.custom || []).some(d => d.id === id) || (customDefs.has(id) && customDefs.get(id).name !== v('name').trim()); k++) id = `custom-${slugN}-${k}`;
  const def = cleanCustom({ id, name: v('name'), size: [v('w'), v('d'), v('h')], color: v('color'), image, pins });
  if (!def.pins.length) { err.textContent = 'Add at least one pin with a name.'; return; }
  registerCustom(def); if (!(circuit.custom ||= []).some(d => d.id === id)) circuit.custom.push(def);
  dlg.close(); renderResults(); await addPart(id); toast(`${def.name} added: custom part, not verified`);
}

// ---------- events ----------
function setTool(t) {
  tool = t; stage.setMode(t);
  $('#t-move').setAttribute('aria-pressed', String(t === 'move')); $('#t-wire').setAttribute('aria-pressed', String(t === 'wire'));
  if (t === 'move') setPending(null);
  renderCard();
  $('#bd-hint').textContent = t === 'wire' ? (pending ? 'Now click the other end (Esc cancels)' : 'Click a pin, then another pin') : '';
  $('#bd-hint').hidden = !$('#bd-hint').textContent;
  $('#bd-stage').dataset.tool = t;
}
function setView(v) {
  view = v;
  $('#v-3d').setAttribute('aria-pressed', String(v === '3d')); $('#v-2d').setAttribute('aria-pressed', String(v === '2d')); $('#v-sch').setAttribute('aria-pressed', String(v === 'sch'));
  $('#bd-3d').hidden = v !== '3d'; $('#bd-2d').hidden = v !== '2d'; $('#bd-sch').hidden = v !== 'sch';
  $('#b-fit').hidden = $('#b-top').hidden = v !== '3d';
  if (v === '2d') renderDiagram(); else if (v === 'sch') renderSchem();
  if (v !== '3d') { $('#bd-hint').hidden = true; $('#bd-tip').hidden = true; }
}
function setTab(t) {
  tab = t;
  $$('.bd-tabs [role=tab]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === t)));
  $$(".bd-panel .bd-pane").forEach(p => { p.hidden = p.dataset.pane !== t; });
  $('#bd-grid').dataset.tab = t;
}
const runUi = initRun({ stage, getCircuit: () => circuit, P, blocks: { set(st) { if (st) circuit.blocks = st; else delete circuit.blocks; clearTimeout(saveTimer); saveTimer = setTimeout(autosave, 400); } } });   // adds the Run tab (edit + compile + simulate your own sketch)
$$('.bd-tabs [role=tab]').forEach(b => b.addEventListener('click', () => setTab(b.dataset.tab)));
$('#t-move').onclick = () => setTool('move'); $('#t-wire').onclick = () => setTool('wire');
$('#v-3d').onclick = () => setView('3d'); $('#v-2d').onclick = () => setView('2d'); $('#v-sch').onclick = () => setView('sch');
$('#b-rot').onclick = () => sel?.kind === 'part' && rotatePart(sel.id);
$('#b-del').onclick = () => sel && (sel.kind === 'part' ? removePart(sel.id) : removeWire(sel.id));
$('#b-undo').onclick = undo;
$('#b-fit').onclick = () => stage.fit(); $('#b-top').onclick = () => stage.fit('top');
$('#bd-name').addEventListener('input', e => { circuit.name = e.target.value.slice(0, 80); clearTimeout(saveTimer); saveTimer = setTimeout(autosave, 400); });
$('#q').addEventListener('input', e => { qText = e.target.value; shownN = 40; renderResults(); });
$('#more button').onclick = () => { shownN += 60; renderResults(); };
$('#cats').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cat = b.dataset.cat; shownN = 40; $$('#cats button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); renderResults(); });
$('#results').addEventListener('click', e => { const b = e.target.closest('[data-add]'); if (b) { addPart(b.dataset.add); if (matchMedia('(max-width: 960px)').matches) toast(`Added ${meta.get(b.dataset.add).name}: see the Scene`); } });
$('#placed').addEventListener('click', e => { const b = e.target.closest('[data-uid]'); if (b) select({ kind: 'part', id: +b.dataset.uid }); });
$('#wlist').addEventListener('click', e => { const b = e.target.closest('[data-wid]'); if (b) select({ kind: 'wire', id: +b.dataset.wid }); });
$('#checks').addEventListener('click', e => {
  const b = e.target.closest('[data-i]'); if (!b) return;
  const it = issues[+b.dataset.i];
  if (it.wires.length) select({ kind: 'wire', id: it.wires[0] }); else if (it.parts.length) select({ kind: 'part', id: it.parts[0] });
});
$('#checks').addEventListener('mouseover', e => { const b = e.target.closest('[data-i]'); stage.setHotWire(b ? issues[+b.dataset.i].wires[0] ?? null : null); });
$('#checks').addEventListener('mouseleave', () => stage.setHotWire(null));
$('#bd-card').addEventListener('click', e => {
  const t = e.target.closest('[data-act],[data-color]'); if (!t) return;
  if (t.dataset.color) return sel?.kind === 'wire' && mutate(() => { circuit.wires.find(w => w.id === sel.id).color = t.dataset.color; });
  const a = t.dataset.act;
  if (a === 'deselect') select(null);
  if (a === 'rot') rotatePart(sel.id);
  if (a === 'dup') duplicatePart(sel.id);
  if (a === 'del') removePart(sel.id);
  if (a === 'delw') removeWire(sel.id);
});
$('#bd-card').addEventListener('change', e => {
  const a = e.target.dataset.act; if (sel?.kind !== 'wire') return;
  if (a === 'color') mutate(() => { circuit.wires.find(w => w.id === sel.id).color = e.target.value; });
  if (a === 'via') mutate(() => { const w = circuit.wires.find(x => x.id === sel.id); const v = e.target.value.trim(); if (v) w.via = v; else delete w.via; });
});
$('#bd-2d').addEventListener('click', e => {
  const pin = e.target.closest('.pin'), wire = e.target.closest('.wr'), tog = e.target.closest('[data-toggle]');
  if (tog) { const u = +tog.dataset.toggle; expanded.has(u) ? expanded.delete(u) : expanded.add(u); select({ kind: 'part', id: u }); return; }
  if (pin) { pinClick(+pin.dataset.uid, pin.dataset.pin); return; }
  if (wire) { select({ kind: 'wire', id: +wire.dataset.wid }); return; }
  if (pending) setPending(null); else select(null);
});
$('#bd-2d').addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('.pin,[data-toggle]')) { e.preventDefault(); e.target.dispatchEvent(new MouseEvent('click', { bubbles: true })); } });
$('#bd-2d').addEventListener('mouseover', e => { const w = e.target.closest('.wr'); stage.setHotWire(w ? +w.dataset.wid : null); });
let diagW = 0;
new ResizeObserver(() => { const w = $('#bd-2d').clientWidth; if (w && Math.abs(w - diagW) > 8) { diagW = w; renderDiagramIfOpen(); } }).observe($('#bd-2d'));
$('#bd-empty').addEventListener('click', e => { const b = e.target.closest('[data-ex]'); if (b) openProject(b.dataset.ex); });
$('#b-proj').onchange = e => { if (e.target.value) openProject(e.target.value); e.target.value = ''; };
$('#copy-sketch').onclick = e => { navigator.clipboard.writeText($('#sketch').textContent).then(() => { e.target.textContent = 'copied'; setTimeout(() => e.target.textContent = 'copy sketch', 1400); }); };
// File menu + parts panel entries for the two features (added here so they exist only where the script runs)
document.body.insertAdjacentHTML('beforeend', '<input type="file" id="wfile" accept=".json,application/json" hidden>');
$('.bd-file .menu-pop').insertAdjacentHTML('beforeend', '<button type="button" data-do="wokwi-import"><b>Import Wokwi diagram.json…</b><span>Parts and wires that map; the rest is listed</span></button><button type="button" data-do="custom"><b>New custom part…</b><span>Your own pins and box, saved in the circuit</span></button>');
$('#cats').insertAdjacentHTML('afterend', '<div class="row" style="margin:6px 0"><button type="button" class="btn" data-do="custom">+ Custom part</button></div>');
$('#wfile').addEventListener('change', async e => { const f = e.target.files[0]; e.target.value = ''; if (f) await importWokwi(f); });
$$('[data-do]').forEach(b => b.addEventListener('click', async () => {
  $$('details.bd-file').forEach(d => d.open = false);
  const a = b.dataset.do;
  if (a === 'new') { if (circuit.parts.length && !confirm('Clear this circuit and start a new one?')) return; await loadCircuit(emptyCircuit()); history_replace(location.pathname); $('#share-row').hidden = true; }
  if (a === 'save') download(`${slug()}.circuit.json`, toJSONFile(circuit));
  if (a === 'open') $('#file').click();
  if (a === 'share') shareLink();
  if (a === 'wokwi') exportWokwi();
  if (a === 'wokwi-import') $('#wfile').click();
  if (a === 'custom') customDialog().showModal();
  if (a === 'netlist') download(`${slug()}.netlist.txt`, netlistText(circuit, P, nets), 'text/plain');
  if (a === 'kicad') { const k = kicadNetlist(circuit, P); download(`${slug()}.net`, k.text, 'text/plain'); toast(`KiCad netlist: ${k.components} parts, ${k.nets} nets (no footprints assigned)`); }
  if (a === 'wiringcsv') download(`${slug()}.wiring.csv`, wiringCsv(circuit, P), 'text/csv');
  if (a === 'svg') { const r = renderSchematic(circuit, P, { theme: 'light', title: true }); if (!r.svg) toast('Nothing to export: wire some parts first'); else download(`${slug()}.schematic.svg`, r.svg, 'image/svg+xml'); }
  if (a === 'bom') download(`${slug()}.bom.csv`, bomCsv(circuit, P), 'text/csv');
  if (a === 'png') { const blob = await stage.snapshot(); const u = URL.createObjectURL(blob); const l = document.createElement('a'); l.href = u; l.download = `${slug()}.png`; l.click(); setTimeout(() => URL.revokeObjectURL(u), 4000); }
}));
$('#file').addEventListener('change', async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  try { await loadCircuit(fromCompact(JSON.parse(await f.text()))); toast(`Opened ${f.name}`); } catch { toast('That file is not a circuit saved from this builder'); }
});
document.addEventListener('keydown', e => {
  if (e.target.matches?.('input, textarea, select') || e.target.isContentEditable || e.target.closest?.('.blkwrap')) return;
  const k = e.key.toLowerCase();
  if ((e.ctrlKey || e.metaKey) && k === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); return; }
  if ((e.ctrlKey || e.metaKey) && k === 'y') { e.preventDefault(); redo(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (k === 'escape') { pending ? setPending(null) : select(null); }
  else if (k === 'w') setTool('wire'); else if (k === 'v') setTool('move');
  else if (k === 'r' && sel?.kind === 'part') rotatePart(sel.id);
  else if ((k === 'delete' || k === 'backspace') && sel && !e.target.matches?.('button, a')) { e.preventDefault(); sel.kind === 'part' ? removePart(sel.id) : removeWire(sel.id); }
  else if (k === 'f') stage.fit();
});
matchMedia('(max-width: 960px)').addEventListener('change', e => { if (!e.matches && tab === 'parts') setTab('checks'); });
window.addEventListener('hashchange', async () => { if (/^#[bj]=/.test(location.hash)) { try { const c = await decodeShare(location.hash); if (c) await loadCircuit(c); } catch { toast('That share link is damaged'); } } });

// ---------- start ----------
$('#cats').innerHTML = ['all', 'board', 'breadboard', 'sensor', 'module', 'output', 'display', 'power', 'ic', 'basic'].map(c =>
  `<button type="button" class="chip" data-cat="${c}" aria-pressed="${c === 'all'}">${c === 'all' ? 'All' : CATS[c]}</button>`).join('');
renderResults();
fetch(`${base}api/projects.json`).then(r => r.json()).then(all => {
  const groups = {};
  for (const [id, pj] of Object.entries(all)) (groups[pj.board] ||= []).push([id, pj.title]);
  $('#b-proj').insertAdjacentHTML('beforeend', Object.entries(groups).map(([b, list]) =>
    `<optgroup label="${esc(meta.get(b)?.name || b)}">${list.sort((x, y) => x[1].localeCompare(y[1])).map(([id, t]) => `<option value="${id}">${esc(t)}</option>`).join('')}</optgroup>`).join(''));
}).catch(() => { });
setTool('move'); setView('3d'); setTab(matchMedia('(max-width: 960px)').matches ? 'parts' : 'checks');

const Q = new URLSearchParams(location.search);
let loaded = false;
try {
  if (/^#[bj]=/.test(location.hash)) { await loadCircuit(await decodeShare(location.hash)); loaded = true; }
} catch { toast('That share link is damaged'); }
if (!loaded && Q.get('project')) { await openProject(Q.get('project')); loaded = true; }
if (!loaded) {
  try { const raw = localStorage.getItem(STORE); if (raw) { await loadCircuit(fromCompact(JSON.parse(raw))); loaded = true; } } catch { }
}
if (!loaded) { await loadCircuit(emptyCircuit()); }
const adds = (Q.get('add') || '').split(',').filter(id => meta.has(id));
if (adds.length) {
  for (const id of adds) await addPart(id);
  stage.fit(); setTab('checks');
  Q.delete('add'); history_replace(location.pathname + (Q.toString() ? '?' + Q : '') + location.hash);
}
renderAll();
document.body.dataset.ready = '1';
readyOnce = true;
$('#share-url').addEventListener('focus', e => e.target.select());
window.__builder = { runUi, renderSchematic, kicadNetlist, wiringCsv, replug, rotatePart, get circuit() { return circuit; }, get sel() { return sel; }, get issues() { return issues; }, get nets() { return nets; }, addPart, loadCircuit, openProject, stage, pinClick, P, select, setTool, setView, setTab, shareLink };
