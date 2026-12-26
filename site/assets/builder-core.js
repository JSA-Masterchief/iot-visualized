// Circuit Builder logic with no DOM and no 3D: the circuit model, nets, wire checks, BOM, share codec, Wokwi export.
// The checks reuse rules.js (the same wiring rules the part pages and projects pass).
import { checkWire, checkLink, pinAdvice, netRules } from './rules.js';
import { isBreadboard, stripOf } from './breadboard.js';
import { arduinoPin, starterSketch } from './sketchgen.js';

export const WIRE_POWER = '#e5484d', WIRE_GND = '#8a8f98';
export const WIRE_SIG = ['#4fb3ff', '#f5a524', '#3ccf91', '#c47bff', '#ff7ab6', '#2dd4bf', '#facc15', '#fb923c', '#a3e635', '#60a5fa'];
export const SWATCHES = ['#e5484d', '#8a8f98', '#ece7dd', '#4fb3ff', '#3ccf91', '#f5a524', '#facc15', '#c47bff', '#ff7ab6', '#2dd4bf'];

// plugs: parts standing in a breadboard, [{ a: partUid, pin, bb: breadboardUid, hole }] (found when a part is dropped on a board)
export const emptyCircuit = () => ({ name: 'Untitled circuit', parts: [], wires: [], plugs: [], nextUid: 1, nextWid: 1, custom: [] });

// ---------- custom parts ----------
// A part the visitor defines: { id: 'custom-<slug>', name, size: [w, d, h] mm, color, image?: dataURL, pins: [{ id, name, kind, volts?, accepts?: [lo, hi] }] }.
// It is saved inside the circuit (JSON and share link). Its pin kinds are what the visitor typed, never a datasheet: marked `custom` + `verified: false` everywhere.
export const CUSTOM_KINDS = ['power', 'gnd', 'gpio', 'input', 'analog', 'sig_in', 'sig_out', 'io', 'uart', 'ctl', 'anode', 'cathode', 'lead', 'nc'];
export const isCustomId = id => /^custom-/.test(id || '');
export function customRecord(d) {
  return {
    id: d.id, name: d.name + ' (custom)', category: 'basic', custom: true, verified: false, size: d.size, color: d.color, image: d.image || null,
    summary: 'A custom part you defined. Its pin kinds and voltages are what you typed, not from a datasheet: not verified.',
    interfaces: [], specs: [], gotchas: ['Custom part: not verified. The wire checks only know what you entered for each pin.'],
    pins: d.pins.map(p => ({ id: p.id, name: p.name, kind: p.kind, text: 'Custom pin (' + p.kind + '): not verified.', tags: [],
      ...(p.volts != null ? { volts: p.volts } : {}), ...(p.accepts ? { accepts: p.accepts } : {}) })),
  };
}
export function cleanCustom(d) {
  const pins = []; const seen = new Set();
  for (const p of d.pins || []) {
    let id = String(p.name || p.id || '').trim().replace(/[^A-Za-z0-9_+\-]/g, '_').slice(0, 20); if (!id) continue;
    for (let k = 2; seen.has(id); k++) id = id.replace(/_\d+$/, '') + '_' + k;
    seen.add(id);
    const kind = CUSTOM_KINDS.includes(p.kind) ? p.kind : 'io';
    const o = { id, name: String(p.name || id).slice(0, 24), kind };
    const v = Number(p.volts); if (p.volts !== '' && p.volts != null && isFinite(v) && (kind === 'power')) o.volts = v;
    if (Array.isArray(p.accepts) && p.accepts.length === 2 && p.accepts.every(isFinite)) o.accepts = p.accepts.map(Number);
    pins.push(o);
  }
  const sz = (d.size || [20, 12, 6]).map((n, i) => Math.max(4, Math.min(120, +n || [20, 12, 6][i])));
  const name = String(d.name || 'Custom part').trim().slice(0, 40) || 'Custom part';
  return { id: d.id, name, size: sz, color: /^#[0-9a-f]{6}$/i.test(d.color) ? d.color : '#3a6ea5', ...(d.image && String(d.image).length < 90000 && /^data:image\//.test(d.image) ? { image: d.image } : {}), pins: pins.slice(0, 40) };
}

const isBoard = p => p && p.category === 'board';
const isBB = p => !!p && isBreadboard(p);
const isHolePin = pi => pi?.kind === 'hole';
const key = (uid, pin) => `${uid}:${pin}`;

// ---------- lookups ----------
export function partOf(circuit, uid) { return circuit.parts.find(p => p.uid === uid); }

// label for each placed part: its name, with " #n" when the same part is used more than once
export function labels(circuit, P) {
  const total = new Map(), seen = new Map(), out = new Map();
  for (const p of circuit.parts) total.set(p.id, (total.get(p.id) || 0) + 1);
  for (const p of circuit.parts) {
    const n = (seen.get(p.id) || 0) + 1; seen.set(p.id, n);
    const nm = P.get(p.id)?.name || p.id;
    out.set(p.uid, p.label || (total.get(p.id) > 1 ? `${nm} #${n}` : nm));
  }
  return out;
}

const pinMaps = new WeakMap();      // a breadboard has 830 pins: look pins up by id, not by scanning
export function pinInfo(circuit, P, uid, pin) {
  const pl = partOf(circuit, uid), part = pl && P.get(pl.id);
  if (!part) return null;
  let m = pinMaps.get(part.pins);
  if (!m) { m = new Map(part.pins.map(q => [q.id, q])); pinMaps.set(part.pins, m); }
  return m.get(pin) || null;
}

// Default wire colour from what it joins.
export function autoColor(circuit, P, a, b) {
  const kinds = [a, b].map(e => pinInfo(circuit, P, e[0], e[1])?.kind);
  if (kinds.includes('gnd') || kinds.includes('cathode') && kinds.some(k => k === 'gnd')) return WIRE_GND;
  if (kinds.includes('power')) return WIRE_POWER;
  const used = circuit.wires.filter(w => ![WIRE_GND, WIRE_POWER].includes(w.color)).length;
  return WIRE_SIG[used % WIRE_SIG.length];
}

// ---------- nets ----------
// A resistor typed on a wire ("via") is a real part in the middle of it: with { split: true } it cuts the net in two
// (the schematic, KiCad and the net rules want that); without it the wire joins both ends (what the wire checks want).
// Breadboard holes join their strip, a plugged part's pin joins the hole it stands in, and pins of one part that
// share a name and are ground (or the same supply), like the Uno's three GND pins, are one net.
// Returns [{ id, name, volts, pins: [[uid, pin]], holes, wires, plugs, info, res }]; a net with no part pin on it is left out.
const isVirtual = k => /^r\d+:/.test(k) || k.includes(':#');
export function buildNets(circuit, P, { split = false } = {}) {
  const parent = new Map();
  const find = k => { while (parent.get(k) !== k) { parent.set(k, parent.get(parent.get(k))); k = parent.get(k); } return k; };
  const add = k => { if (!parent.has(k)) parent.set(k, k); };
  const join = (a, b) => { add(a); add(b); parent.set(find(a), find(b)); };
  for (const w of circuit.wires) {
    const ka = key(...w.a), kb = key(...w.b);
    if (split && w.via && ka !== kb) { join(ka, `r${w.id}:1`); join(kb, `r${w.id}:2`); } else join(ka, kb);
  }
  for (const pl of circuit.plugs || []) join(key(pl.a, pl.pin), key(pl.bb, pl.hole));
  const sameName = new Map();
  for (const k of [...parent.keys()]) {
    if (isVirtual(k)) continue;
    const [uid, ...rest] = k.split(':'), pin = rest.join(':'), part = P.get(partOf(circuit, +uid)?.id);
    if (!part) continue;
    if (isBB(part)) { const s = stripOf(part.id, pin); if (s) join(k, `${uid}:#${s}`); continue; }
    const pi = pinInfo(circuit, P, +uid, pin);
    if (pi && (pi.kind === 'gnd' || (pi.kind === 'power' && !pi.accepts))) {
      const g = `${uid}|${pi.kind}|${pi.name}|${pi.volts ?? ''}`;
      if (sameName.has(g)) join(k, sameName.get(g)); else sameName.set(g, k);
    }
  }
  const groups = new Map();
  for (const k of parent.keys()) {
    const r = find(k);
    if (!groups.has(r)) groups.set(r, { pins: [], holes: [], res: [], wires: [], plugs: [] });
    if (k.includes(':#')) continue;
    const g = groups.get(r);
    if (/^r\d+:/.test(k)) { const [rid, side] = k.split(':'); g.res.push({ rid: +rid.slice(1), side: +side }); continue; }
    const [uid, ...rest] = k.split(':'), pin = rest.join(':');
    (isBB(P.get(partOf(circuit, +uid)?.id)) ? g.holes : g.pins).push([+uid, pin]);
  }
  circuit.wires.forEach(w => { const g = groups.get(find(split && w.via ? key(...w.a) : key(...w.a))); g?.wires.push(w.id); });
  if (split) for (const w of circuit.wires) if (w.via) { const g = groups.get(find(key(...w.b))); if (g && !g.wires.includes(w.id)) g.wires.push(w.id); }
  (circuit.plugs || []).forEach((pl, i) => groups.get(find(key(pl.a, pl.pin)))?.plugs.push(i));
  const nets = [...groups.values()].filter(g => g.pins.length).map(g => {
    const info = g.pins.map(([uid, pin]) => ({ uid, pin, p: pinInfo(circuit, P, uid, pin), part: P.get(partOf(circuit, uid)?.id) }));
    const gnd = info.find(i => i.p?.kind === 'gnd');
    const sup = info.filter(i => i.p?.kind === 'power' && !i.p.accepts && i.p.volts != null);
    const boardPin = info.find(i => isBoard(i.part) && ['gpio', 'analog', 'input', 'strap', 'ctl', 'uart', 'flash'].includes(i.p?.kind));
    let name = null;
    if (gnd && !sup.length) name = 'GND';
    else if (sup.length) name = `${sup[0].p.name}${sup[0].p.volts != null ? ` (${+sup[0].p.volts} V)` : ''}`;
    else if (boardPin) name = boardPin.p.name;
    return { name, pins: g.pins, holes: g.holes, all: [...g.pins, ...g.holes], res: g.res, wires: g.wires, plugs: g.plugs, info };
  });
  nets.sort((a, b) => (a.name === 'GND' ? -1 : b.name === 'GND' ? 1 : 0) || a.pins[0][0] - b.pins[0][0]);
  let n = 0;
  nets.forEach((net, i) => { net.id = i + 1; if (!net.name) net.name = `N${++n}`; });
  // the voltage a net sits at: the supply on it, if any
  nets.forEach(net => { net.volts = net.info.find(i => i.p?.kind === 'power' && !i.p.accepts && i.p.volts != null)?.p.volts ?? null; });
  return nets;
}

// A part's pins to a flat list of direct links, with breadboards taken out: every pair of part pins that share a net
// through a breadboard (or a plug) and are not wired to each other directly. [{ a, b, via, wires, net }]
export function bbLinks(circuit, P, nets) {
  const direct = new Set(circuit.wires.map(w => [key(...w.a), key(...w.b)].sort().join('|')));
  const out = [];
  for (const net of nets) {
    if (!net.holes.length) continue;
    const viaWires = circuit.wires.filter(w => w.via && net.wires.includes(w.id) && (isHolePin(pinInfo(circuit, P, ...w.a)) || isHolePin(pinInfo(circuit, P, ...w.b))));
    for (let i = 0; i < net.info.length; i++) for (let j = i + 1; j < net.info.length; j++) {
      const x = net.info[i], y = net.info[j];
      if (x.uid === y.uid || !x.p || !y.p || direct.has([key(x.uid, x.pin), key(y.uid, y.pin)].sort().join('|'))) continue;
      const vw = viaWires.find(w => [w.a, w.b].some(e => (e[0] === x.uid && e[1] === x.pin) || (e[0] === y.uid && e[1] === y.pin)) || viaWires.length === 1 && false);
      out.push({ a: [x.uid, x.pin], b: [y.uid, y.pin], via: vw?.via, wires: net.wires, net });
    }
  }
  return out;
}

// ---------- checks ----------

// The per-wire checker: wireProblems(w, a, b) -> [message]. Shared by checkCircuit and the "would this wire be OK?" hints.
export function makeChecker(circuit, P, nets = buildNets(circuit, P)) {
  const lab = labels(circuit, P);
  const netOf = new Map();
  nets.forEach(n => n.all.forEach(([u, p]) => netOf.set(key(u, p), n)));
  // A part's supply, as tools/check.py works it out: the rail its power pin is on, else the highest rail one of its
  // plain leads is on (a potentiometer's end on 5V).
  const supplyOf = uid => {
    const part = P.get(partOf(circuit, uid)?.id);
    let lead = null;
    for (const p of part?.pins || []) {
      const n = netOf.get(key(uid, p.id));
      if (!n || n.volts == null) continue;
      if (p.kind === 'power') return n.volts;
      if (p.kind === 'lead') lead = Math.max(lead ?? 0, n.volts);
    }
    return lead;
  };
  const ctxFor = (uid, pin) => {       // what checkWire needs to know about "the other side"
    const part = P.get(partOf(circuit, uid)?.id), name = lab.get(uid);
    if (isBoard(part)) return { ...part, name };
    let level = Infinity;
    if (pin && (pin.kind === 'sig_out' || pin.kind === 'io')) {
      const d = pin.drives_v === 'vcc' ? supplyOf(uid) : pin.drives_v;
      if (typeof d === 'number') level = d;
    }
    return { name, max_input_v: part?.max_input_v ?? Infinity, logic_v: level };
  };
  // a breadboard hole stands for every part pin on its strip's net: check the wire against those pins
  const realEnds = e => {
    if (!isHolePin(pinInfo(circuit, P, ...e))) return [e];
    return (netOf.get(key(...e))?.pins || []).filter(q => q[0] !== e[0]);
  };
  const viaHoles = (fn, w, a, b) => {
    const ha = isHolePin(pinInfo(circuit, P, ...a)), hb = isHolePin(pinInfo(circuit, P, ...b));
    if (ha && hb) return [];
    const seen = new Set(), out = [];
    for (const x of realEnds(a)) for (const y of realEnds(b)) {
      if (x[0] === y[0]) continue;
      for (const m of fn(w, x, y)) if (!seen.has(m)) { seen.add(m); out.push(m); }
    }
    return out;
  };
  const wireProblems = (w, a, b) => {
    const pa = pinInfo(circuit, P, ...a), pb = pinInfo(circuit, P, ...b);
    if (!pa || !pb) return [`this wire joins a pin that no longer exists`];
    if (isHolePin(pa) || isHolePin(pb)) return viaHoles(wireProblems, w, a, b);
    const partA = P.get(partOf(circuit, a[0]).id), partB = P.get(partOf(circuit, b[0]).id);
    const named = (uid, p) => ({ ...p, name: `${lab.get(uid)} ${p.name}` });
    let msgs;
    if (isBoard(partA) || isBoard(partB)) {
      // a part on a board: the same check the project pages use (a board pin is the destination)
      const [s, sp, d, dp] = isBoard(partB) ? [a, pa, b, pb] : [b, pb, a, pa];
      msgs = checkWire(P.get(partOf(circuit, s[0]).id).id, named(s[0], sp), ctxFor(d[0], dp), { ...dp }, { via: w.via, tie: w.tie, supply_v: supplyOf(s[0]) });
    } else {
      // part to part: tools/check.py check_link. An LED cathode or a plain lead on a module's ground pin is fine.
      const g = (x, y) => (x.kind === 'gnd' && ['cathode', 'lead'].includes(y.kind) ? { ...y, kind: 'gnd' } : y);
      msgs = checkLink(named(a[0], g(pb, pa)), named(b[0], g(pa, pb)), { via: w.via }, supplyOf(a[0]), supplyOf(b[0]));
    }
    return msgs;
  };
  // Chip-level advice (strapping, flash, USB, input-only pins, ADC2 + Wi-Fi) for a part pin wired to a board pin: never errors
  const wireAdvice = (w, a, b) => {
    const pa = pinInfo(circuit, P, ...a), pb = pinInfo(circuit, P, ...b);
    if (!pa || !pb) return [];
    if (isHolePin(pa) || isHolePin(pb)) return viaHoles(wireAdvice, w, a, b);
    const partA = P.get(partOf(circuit, a[0]).id), partB = P.get(partOf(circuit, b[0]).id);
    if (isBoard(partA) === isBoard(partB)) return [];
    const [s, sp, d, dp, db] = isBoard(partB) ? [a, pa, b, pb, partB] : [b, pb, a, pa, partA];
    return pinAdvice({ ...sp, name: `${lab.get(s[0])} ${sp.name}` }, { name: lab.get(d[0]), interfaces: db.interfaces }, dp, { tie: w.tie });
  };
  return { lab, supplyOf, ctxFor, wireProblems, wireAdvice, netOf };
}

// Would a wire from pin a to pin b be a problem? (for the live hint while wiring)
export function pairCheck(circuit, P, a, b, w = {}) { return makeChecker(circuit, P).wireProblems(w, a, b); }

// The net-level rules of rules.js (netRules) run on this circuit's physical nets. [{ sev, msg, net }]
export function netRuleHits(circuit, P) {
  const nets = buildNets(circuit, P, { split: true }), lab = labels(circuit, P), out = [];
  const netOfPin = new Map(); nets.forEach(n => n.pins.forEach(([u, p]) => netOfPin.set(key(u, p), n)));
  const pullups = new Map(nets.map(n => [n, []]));
  const through = (n1, n2) => { if (n1 && n2 && n1 !== n2) { if (n2.volts != null) pullups.get(n1).push(n2.volts); if (n1.volts != null) pullups.get(n2).push(n1.volts); } };
  for (const w of circuit.wires) if (w.via) {                       // a resistor on a wire: the net on each side of it
    const side = s => nets.find(n => n.res.some(r => r.rid === w.id && r.side === s));
    through(side(1), side(2));
  }
  for (const pl of circuit.parts) {                                  // a resistor part: one net on each lead
    const part = P.get(pl.id);
    if (part?.category === 'basic' && /resistor/.test(part.id) && part.pins.length === 2) through(netOfPin.get(key(pl.uid, part.pins[0].id)), netOfPin.get(key(pl.uid, part.pins[1].id)));
  }
  const slim = part => ({ id: part.id, name: part.name, category: part.category, interfaces: part.interfaces, logic_v: part.logic_v, max_input_v: part.max_input_v, specs: part.specs });
  for (const net of nets) {
    const members = net.info.filter(i => i.p && i.part && !isBB(i.part)).map(i => ({ label: lab.get(i.uid), part: slim(i.part), pin: i.p }));
    for (const r of netRules({ name: net.name, volts: net.volts, members, pullupV: pullups.get(net) })) out.push({ ...r, net });
  }
  return out;
}

// Problems for the whole circuit: [{ sev: 'error'|'warn'|'info', msg, wires: [wid], parts: [uid] }].
export function checkCircuit(circuit, P, nets = buildNets(circuit, P)) {
  const out = [], { lab, ctxFor, wireProblems, wireAdvice } = makeChecker(circuit, P, nets);
  const holeWire = w => isHolePin(pinInfo(circuit, P, ...w.a)) || isHolePin(pinInfo(circuit, P, ...w.b));
  const wireErr = new Set();
  const seenPair = new Map();
  for (const w of circuit.wires) {
    const ka = key(...w.a), kb = key(...w.b);
    if (ka === kb) { out.push({ sev: 'error', msg: 'a wire cannot start and end on the same pin', wires: [w.id], parts: [w.a[0]] }); wireErr.add(w.id); continue; }
    const pair = [ka, kb].sort().join('|');
    if (seenPair.has(pair)) { out.push({ sev: 'warn', msg: `${lab.get(w.a[0])} ${pinInfo(circuit, P, ...w.a)?.name} and ${lab.get(w.b[0])} ${pinInfo(circuit, P, ...w.b)?.name} are wired twice`, wires: [w.id, seenPair.get(pair)], parts: [w.a[0], w.b[0]] }); continue; }
    seenPair.set(pair, w.id);
    if (holeWire(w)) continue;          // a wire into a breadboard is checked against the pins on its strip, below
    for (const msg of wireProblems(w, w.a, w.b)) {
      out.push({ sev: 'error', msg, wires: [w.id], parts: [w.a[0], w.b[0]] });
      wireErr.add(w.id);
    }
    for (const msg of wireAdvice(w, w.a, w.b)) out.push({ sev: 'warn', msg, wires: [w.id], parts: [w.a[0], w.b[0]], advice: true });
  }
  // pins that are only joined through other wires (a short, or two different supplies on one net, with no direct wire between them)
  const direct = new Set(circuit.wires.map(w => [key(...w.a), key(...w.b)].sort().join('|')));
  const isSup = p => p.kind === 'power' && !p.accepts && p.volts != null;
  for (const net of nets) {
    if (net.pins.length < 3 && !net.holes.length) continue;
    const seen = new Set();
    const hit = net.wires.filter(id => wireErr.has(id)).length ? [] : net.wires;
    for (const x of net.info) for (const y of net.info) {
      if (x === y || !x.p || !y.p || x.uid === y.uid) continue;
      const pair = [key(x.uid, x.pin), key(y.uid, y.pin)].sort().join('|');
      if (direct.has(pair) || seen.has(pair)) continue;
      seen.add(pair);
      const rail = p => p.kind === 'power' || p.kind === 'gnd';
      if (!rail(x.p) || !rail(y.p)) continue;
      const nm = i => `${lab.get(i.uid)} ${i.p.name}`;
      let msgs = [];
      if (isSup(x.p) && isSup(y.p)) { if (x.p.volts !== y.p.volts) msgs = [`${nm(x)} (${x.p.volts} V) and ${nm(y)} (${y.p.volts} V) are two different supplies on one net`]; }
      else if (x.p.kind === 'gnd' && y.p.kind === 'gnd') msgs = [];
      else if (x.p.kind === 'power' && y.p.kind === 'power' && !(isSup(x.p) || isSup(y.p))) msgs = [];
      else if (x.p.kind === 'power' && y.p.kind === 'power') msgs = checkLink({ ...x.p, name: nm(x) }, { ...y.p, name: nm(y) });
      else msgs = [`${nm(x)} and ${nm(y)}: a ${x.p.kind === 'gnd' ? 'ground' : 'supply'} is joined to a ${x.p.kind === 'gnd' ? 'supply' : 'ground'} (short circuit)`];
      for (const msg of msgs) out.push({ sev: 'error', msg: `${msg} (via other wires on net ${net.name})`, wires: hit, parts: [x.uid, y.uid] });
    }
  }
  // pins joined through a breadboard: the same per-wire checks, between the real pins on a strip's net
  const rail = p => p.kind === 'power' || p.kind === 'gnd';
  const tieLike = (x, y) => (x.kind === 'sig_in' && (y.kind === 'gnd' || (y.kind === 'power' && y.volts != null))) || (y.kind === 'sig_in' && (x.kind === 'gnd' || (x.kind === 'power' && x.volts != null)));
  for (const l of bbLinks(circuit, P, nets)) {
    const pa = pinInfo(circuit, P, ...l.a), pb = pinInfo(circuit, P, ...l.b);
    if (rail(pa) && rail(pb) || tieLike(pa, pb)) continue;
    const w = { via: l.via, id: 0 };
    for (const msg of wireProblems(w, l.a, l.b)) out.push({ sev: 'error', msg: `${msg} (through the breadboard)`, wires: l.wires, parts: [l.a[0], l.b[0]] });
    for (const msg of wireAdvice(w, l.a, l.b)) out.push({ sev: 'warn', msg, wires: l.wires, parts: [l.a[0], l.b[0]], advice: true });
  }
  // net-level rules (output contention, I2C, current budget) on the physical nets: resistors split a net
  for (const r of netRuleHits(circuit, P)) {
    if (/^output contention/.test(r.msg) && r.net.wires.some(id => wireErr.has(id))) continue;     // a direct wire between the outputs already said so
    out.push({ sev: r.sev, msg: r.msg, wires: r.net.wires, parts: r.net.pins.map(q => q[0]) });
  }
  // parts that are placed but not powered / grounded
  for (const pl of circuit.parts) {
    const part = P.get(pl.id); if (!part || isBoard(part) || isBB(part)) continue;
    const wired = new Set([...circuit.wires.flatMap(w => [w.a, w.b]), ...(circuit.plugs || []).map(p => [p.a, p.pin])].filter(e => e[0] === pl.uid).map(e => e[1]));
    if (!wired.size) { out.push({ sev: 'info', msg: `${lab.get(pl.uid)} has no wires yet`, wires: [], parts: [pl.uid] }); continue; }
    const pw = part.pins.filter(p => p.kind === 'power' && p.accepts), gn = part.pins.filter(p => p.kind === 'gnd');
    if (pw.length && !pw.some(p => wired.has(p.id))) out.push({ sev: 'warn', msg: `${lab.get(pl.uid)} has wires but no power pin (${pw.map(p => p.name).join(' / ')}) is connected`, wires: [], parts: [pl.uid] });
    if (gn.length && !gn.some(p => wired.has(p.id))) out.push({ sev: 'warn', msg: `${lab.get(pl.uid)} has wires but no ground (${gn.map(p => p.name).join(' / ')}) is connected`, wires: [], parts: [pl.uid] });
  }
  for (const pl of circuit.parts) if (P.get(pl.id)?.custom) out.push({ sev: 'info', msg: `${lab.get(pl.uid)} is a custom part: its pin kinds and voltages are what you entered, not from a datasheet, so the checks on its wires are not verified`, wires: [], parts: [pl.uid] });
  const rank = { error: 0, warn: 1, info: 2 };
  out.sort((a, b) => rank[a.sev] - rank[b.sev]);
  return out;
}

// ---------- BOM / netlist text ----------
export function bom(circuit, P) {
  const rows = new Map();
  for (const pl of circuit.parts) {
    const part = P.get(pl.id);
    const r = rows.get(pl.id) || { id: pl.id, name: part?.name || pl.id, category: part?.category || '', qty: 0, url: `components/${pl.id}/` };
    r.qty++; rows.set(pl.id, r);
  }
  const list = [...rows.values()].sort((a, b) => (a.category === 'board' ? -1 : 0) - (b.category === 'board' ? -1 : 0) || a.name.localeCompare(b.name));
  const inline = new Map();      // resistor values typed on wires ("220 Ohm") are real parts to buy, too
  for (const w of circuit.wires) if (w.via) inline.set(w.via, (inline.get(w.via) || 0) + 1);
  return { parts: list, inline: [...inline].map(([value, qty]) => ({ value, qty })) };
}

export function netlistText(circuit, P, nets = buildNets(circuit, P)) {
  const lab = labels(circuit, P);
  return nets.map(n => `${n.name}: ` + n.pins.map(([u, p]) => `${lab.get(u)}.${pinInfo(circuit, P, u, p)?.name ?? p}`).join(', ')).join('\n');
}

export function bomCsv(circuit, P) {
  const b = bom(circuit, P), q = s => `"${String(s).replace(/"/g, '""')}"`;
  return ['quantity,part,part id,category', ...b.parts.map(r => [r.qty, q(r.name), r.id, r.category].join(',')),
    ...b.inline.map(r => [r.qty, q(`Resistor ${r.value}`), 'resistor', 'basic'].join(','))].join('\n');
}

// ---------- starter sketch ----------
export function sketchOf(circuit, P) {
  const boardPl = circuit.parts.find(p => isBoard(P.get(p.id)));
  if (!boardPl) return '// Add a board to get a starter sketch.';
  const board = P.get(boardPl.id), rows = [], libs = new Set();
  for (const pl of circuit.parts) for (const l of P.get(pl.id)?.code?.libraries || []) libs.add(l);
  // every part pin that shares a net with a board signal pin (directly wired or through a breadboard)
  for (const net of buildNets(circuit, P)) {
    for (const bi of net.info) {
      if (bi.uid !== boardPl.uid || !bi.p || ['power', 'gnd'].includes(bi.p.kind)) continue;
      for (const pi of net.info) {
        if (pi.uid === boardPl.uid || !pi.p || ['power', 'gnd'].includes(pi.p.kind)) continue;
        rows.push({ partId: pi.part.id, partName: pi.part.name, pin: pi.p, bp: bi.p });
      }
    }
  }
  return starterSketch(board, rows, { link: 'https://jsa-masterchief.github.io/iot-visualized/build/', libraries: [...libs] });
}

// ---------- save / load / share ----------
// Compact form: parts get their index as uid, so wires are [partIndex, pin, partIndex, pin, colour, via].
export function toCompact(c) {
  const idx = new Map(c.parts.map((p, i) => [p.uid, i]));
  return {
    v: 1, n: c.name,
    ...(c.custom?.length ? { u: c.custom.map(d => [d.id, d.name, d.size, d.color, d.image || '', d.pins.map(p => [p.id, p.name, p.kind, p.volts ?? null, p.accepts ?? null])]) } : {}),
    p: c.parts.map(p => [p.id, +p.x.toFixed(1), +p.z.toFixed(1), p.rot || 0, ...(p.label ? [p.label] : [])]),
    ...(c.plugs?.length ? { g: c.plugs.filter(g => idx.has(g.a) && idx.has(g.bb)).map(g => [idx.get(g.a), g.pin, idx.get(g.bb), g.hole]) } : {}),
    ...(c.blocks ? { k: c.blocks } : {}),
    w: c.wires.filter(w => idx.has(w.a[0]) && idx.has(w.b[0])).map(w => [idx.get(w.a[0]), w.a[1], idx.get(w.b[0]), w.b[1], w.color, ...(w.via || w.tie ? [w.via || ''] : []), ...(w.tie ? [1] : [])]),
  };
}
export function fromCompact(j) {
  if (!j || j.v !== 1 || !Array.isArray(j.p) || !Array.isArray(j.w)) throw new Error('not a circuit file');
  const c = emptyCircuit();
  c.name = String(j.n || 'Untitled circuit').slice(0, 80);
  for (const u of j.u || []) { if (!isCustomId(u[0])) continue; c.custom.push(cleanCustom({ id: String(u[0]), name: u[1], size: u[2], color: u[3], image: u[4], pins: (u[5] || []).map(q => ({ id: q[0], name: q[1], kind: q[2], volts: q[3] ?? '', accepts: q[4] || undefined })) })); }
  j.p.forEach((p, i) => c.parts.push({ uid: i + 1, id: String(p[0]), x: +p[1] || 0, z: +p[2] || 0, rot: ((+p[3] || 0) % 4 + 4) % 4, ...(p[4] ? { label: String(p[4]) } : {}) }));
  j.w.forEach((w, i) => {
    if (!c.parts[w[0]] || !c.parts[w[2]]) return;
    c.wires.push({ id: i + 1, a: [w[0] + 1, String(w[1])], b: [w[2] + 1, String(w[3])], color: /^#[0-9a-f]{6}$/i.test(w[4]) ? w[4] : WIRE_SIG[0], ...(w[5] ? { via: String(w[5]) } : {}), ...(w[6] ? { tie: true } : {}) });
  });
  for (const g of j.g || []) if (c.parts[g[0]] && c.parts[g[2]]) c.plugs.push({ a: g[0] + 1, pin: String(g[1]), bb: g[2] + 1, hole: String(g[3]) });
  if (j.k && typeof j.k === 'object' && j.k.blocks) c.blocks = j.k;   // the Blocks editor's workspace (Blockly JSON)
  c.nextUid = c.parts.length + 1; c.nextWid = c.wires.length + 1;
  return c;
}
export const toJSONFile = c => JSON.stringify({ app: 'iot-visualized-builder', ...toCompact(c) }, null, 1);

const b64u = bytes => btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64u = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), ch => ch.charCodeAt(0));
async function pipe(bytes, stream) {
  const out = new Response(new Blob([bytes]).stream().pipeThrough(stream));
  return new Uint8Array(await out.arrayBuffer());
}
// URL-hash form: "#b=<deflate-raw, base64url>" (or "#j=" plain JSON when the browser has no CompressionStream)
export async function encodeShare(c) {
  const bytes = new TextEncoder().encode(JSON.stringify(toCompact(c)));
  if (typeof CompressionStream === 'undefined') return 'j=' + b64u(bytes);
  const z = await pipe(bytes, new CompressionStream('deflate-raw'));
  let s = ''; for (let i = 0; i < z.length; i += 8192) s += String.fromCharCode(...z.subarray(i, i + 8192));
  return 'b=' + btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
export async function decodeShare(hash) {
  const m = hash.replace(/^#/, '').match(/^([bj])=(.+)$/); if (!m) return null;
  let bytes = unb64u(m[2]);
  if (m[1] === 'b') bytes = await pipe(bytes, new DecompressionStream('deflate-raw'));
  return fromCompact(JSON.parse(new TextDecoder().decode(bytes)));
}

// A project from api/projects.json as a circuit (positions are filled in by the 3D layout).
export function fromProject(pj) {
  const c = emptyCircuit();
  c.name = pj.title;
  const add = id => { const uid = c.nextUid++; c.parts.push({ uid, id, x: null, z: null, rot: 0 }); return uid; };
  const boardUid = add(pj.board);
  const ref = Object.fromEntries(pj.parts.map(p => [p.ref, add(p.id)]));
  for (const w of pj.wiring) {
    const [r, pin] = [w.from.split(':')[0], w.from.slice(w.from.indexOf(':') + 1)];
    const a = [ref[r], pin];
    const b = w.to.includes(':') ? [ref[w.to.split(':')[0]], w.to.slice(w.to.indexOf(':') + 1)] : [boardUid, w.to];
    c.wires.push({ id: c.nextWid++, a, b, color: null, ...(w.via ? { via: w.via } : {}), ...(w.tie ? { tie: true } : {}) });
  }
  return c;
}

// ---------- Wokwi diagram.json ----------
function ohms(via) {
  const m = /^\s*(\d+(?:\.\d+)?)\s*([kKmM]?)\s*(?:ohms?|Ω)?\s*$/i.exec(String(via));
  if (!m) return null;
  const v = parseFloat(m[1]) * { '': 1, k: 1e3, m: 1e6 }[m[2].toLowerCase()];
  return String(v);
}
const WOKWI_COLORS = ['green', 'blue', 'orange', 'purple', 'gold', 'cyan', 'magenta', 'limegreen', 'violet', 'brown'];
// wk = api/wokwi.json: { parts: {id: {type, pins, attrs?}}, new: {wokwiType: slug} }.
// Returns { diagram, skipped: [text], newUrl } where diagram only holds what maps to Wokwi (null when nothing does).
// Wires between part pins with the breadboards taken out: the direct wires, plus one link from the first pin of each
// breadboard net to every other pin on it (for exports that know nothing about breadboards). Linked wires have id < 0.
export function flatWires(circuit, P) {
  const hole = e => isHolePin(pinInfo(circuit, P, ...e));
  const out = circuit.wires.filter(w => !hole(w.a) && !hole(w.b));
  const direct = new Set(out.map(w => [key(...w.a), key(...w.b)].sort().join('|')));
  let n = 0;
  for (const net of buildNets(circuit, P)) {
    if (!net.holes.length) continue;
    for (const q of net.pins.slice(1)) {
      if (direct.has([key(...net.pins[0]), key(...q)].sort().join('|'))) continue;
      out.push({ id: -(++n), a: net.pins[0], b: q, color: autoColor(circuit, P, net.pins[0], q), linked: true });
    }
  }
  return out;
}

export function toWokwi(circuit, P, wk) {
  const skipped = [], lab = labels(circuit, P);
  const mapped = circuit.parts.filter(p => wk.parts[p.id]);
  for (const p of circuit.parts) if (!wk.parts[p.id] && !isBB(P.get(p.id))) skipped.push(`${lab.get(p.uid)}: no Wokwi equivalent`);
  if (!mapped.length) return { diagram: null, skipped, newUrl: null };
  const wid = new Map(), used = new Set();
  for (const p of mapped) {
    let id = p.id.replace(/[^a-z0-9]/gi, '').toLowerCase() || 'p';
    if (isBoard(P.get(p.id)) && !used.has('board')) id = 'board';
    for (let k = 2; used.has(id); k++) id = id.replace(/\d+$/, '') + k;
    used.add(id); wid.set(p.uid, id);
  }
  const S = 3.8;      // Wokwi units per mm
  const parts = mapped.map(p => ({
    type: wk.parts[p.id].type, id: wid.get(p.uid), top: Math.round((p.z ?? 0) * S), left: Math.round((p.x ?? 0) * S),
    ...(p.rot ? { rotate: p.rot * 90 } : {}), attrs: { ...(wk.parts[p.id].attrs || {}) },
  }));
  const conns = [];
  let sig = 0, nres = 0;
  for (const w of flatWires(circuit, P)) {
    const ma = wk.parts[partOf(circuit, w.a[0]).id], mb = wk.parts[partOf(circuit, w.b[0]).id];
    const desc = `${lab.get(w.a[0])} ${pinInfo(circuit, P, ...w.a)?.name} to ${lab.get(w.b[0])} ${pinInfo(circuit, P, ...w.b)?.name}`;
    if (!ma || !mb) { skipped.push(`wire ${desc}: one end has no Wokwi part`); continue; }
    const pa = ma.pins[w.a[1]], pb = mb.pins[w.b[1]];
    if (!pa || !pb) { skipped.push(`wire ${desc}: the pin is not in the Wokwi mapping`); continue; }
    const col = w.color === WIRE_POWER ? 'red' : w.color === WIRE_GND ? 'black' : WOKWI_COLORS[sig++ % WOKWI_COLORS.length];
    const A = `${wid.get(w.a[0])}:${pa}`, B = `${wid.get(w.b[0])}:${pb}`;
    if (w.via) {
      const val = ohms(w.via);
      if (!val) { skipped.push(`wire ${desc}: "${w.via}" is not a single resistor value`); continue; }
      nres++;
      parts.push({ type: 'wokwi-resistor', id: `rv${nres}`, top: -60, left: 40 + nres * 60, rotate: 90, attrs: { value: val } });
      conns.push([A, `rv${nres}:1`, col, []], [`rv${nres}:2`, B, col, []]);
    } else conns.push([A, B, col, []]);
  }
  const board = mapped.find(p => isBoard(P.get(p.id)));
  const t = board && wk.parts[board.id].type;
  return { diagram: { version: 1, author: 'IoT Visualized (CC BY-SA 4.0)', editor: 'wokwi', parts, connections: conns }, skipped,
    newUrl: t && wk.new[t] ? `https://wokwi.com/projects/new/${wk.new[t]}` : null };
}
export { arduinoPin };

// ---------- Wokwi diagram.json import (the inverse of toWokwi) ----------
// wk = api/wokwi.json. Parts whose Wokwi type is in the mapping become our parts (when several of ours share one Wokwi type the first listed wins,
// and the choice is reported); wokwi-resistor parts sitting between two wires become the resistor on that wire; everything else is listed, not guessed.
// Returns { circuit, skipped: [text], notes: [text], counts: { parts, wires, resistors } }. Positions are left for the builder's auto layout.
export function fromWokwi(diagram, wk, P = null) {
  const skipped = [], notes = [];
  if (!diagram || !Array.isArray(diagram.parts) || !Array.isArray(diagram.connections)) throw new Error('not a Wokwi diagram.json');
  const byType = new Map(), pinBack = new Map();
  for (const [id, e] of Object.entries(wk.parts)) {
    if (!byType.has(e.type)) byType.set(e.type, []);
    byType.get(e.type).push(id);
    const back = new Map(); for (const [ours, theirs] of Object.entries(e.pins)) if (!back.has(theirs)) back.set(theirs, ours);
    pinBack.set(id, back);
  }
  const c = emptyCircuit(); c.name = 'Imported from Wokwi';
  const uidOf = new Map(), idOf = new Map(), typeOf = new Map(), attrs = new Map();
  for (const p of diagram.parts) {
    typeOf.set(p.id, p.type); attrs.set(p.id, p.attrs || {});
    if (p.type === 'wokwi-resistor') continue;
    const cand = byType.get(p.type);
    if (!cand) { skipped.push(`${p.id} (${p.type}): no equivalent part on this site`); continue; }
    // several of our parts share a Wokwi type (two OLEDs, two photoresistors): prefer the first whose pin names cover every pin the diagram wires
    const used = new Set(diagram.connections.flatMap(cn => (Array.isArray(cn) ? cn.slice(0, 2) : [])).filter(e => typeof e === 'string' && e.startsWith(p.id + ':')).map(e => e.slice(p.id.length + 1)));
    const pick = cand.find(id => [...used].every(u => pinBack.get(id).has(u))) || cand[0];
    if (cand.length > 1 && !notes.some(n => n.startsWith(p.type))) notes.push(`${p.type} could be ${cand.join(', ')}: used ${pick}`);
    const uid = c.nextUid++; c.parts.push({ uid, id: pick, x: null, z: null, rot: 0 }); uidOf.set(p.id, uid); idOf.set(p.id, pick);
  }
  const split = s => { const i = s.indexOf(':'); return [s.slice(0, i), s.slice(i + 1)]; };
  // resistors: remember what each of its two pins connects to
  const resEnds = new Map();            // resistor id -> { '1': [endpoint...], '2': [...] }
  const conns = [];
  for (const cn of diagram.connections) {
    if (!Array.isArray(cn) || typeof cn[0] !== 'string' || typeof cn[1] !== 'string') continue;
    const [pa, pina] = split(cn[0]), [pb, pinb] = split(cn[1]);
    let isRes = false;
    for (const [me, other] of [[[pa, pina], cn[1]], [[pb, pinb], cn[0]]]) if (typeOf.get(me[0]) === 'wokwi-resistor') {
      isRes = true; const m = resEnds.get(me[0]) || { 1: [], 2: [] }; (m[me[1]] ||= []).push(other); resEnds.set(me[0], m);
    }
    if (!isRes) conns.push([cn[0], cn[1]]);
  }
  const fmtOhm = v => { const n = parseFloat(v); if (!isFinite(n)) return null; return n >= 1e6 ? +(n / 1e6).toFixed(3) + ' MOhm' : n >= 1e3 ? +(n / 1e3).toFixed(3) + ' kOhm' : n + ' Ohm'; };
  const via = [];
  let nres = 0;
  for (const [rid, e] of resEnds) {
    const a = e[1] || [], b = e[2] || [], val = fmtOhm(attrs.get(rid).value ?? '1000');
    if (a.length === 1 && b.length === 1 && !(typeOf.get(split(a[0])[0]) === 'wokwi-resistor') && !(typeOf.get(split(b[0])[0]) === 'wokwi-resistor')) { via.push([a[0], b[0], val]); nres++; }
    else skipped.push(`resistor ${rid}: not a plain series resistor between two pins (${a.length} wire(s) on pin 1, ${b.length} on pin 2)`);
  }
  for (const [a, b, v] of via) conns.push([a, b, v]);
  let nw = 0;
  for (const [ea, eb, v] of conns) {
    const [ia, pa] = split(ea), [ib, pb] = split(eb);
    const desc = `${ea} to ${eb}`;
    if (!uidOf.has(ia) || !uidOf.has(ib)) { skipped.push(`wire ${desc}: one end is a part that was not imported`); continue; }
    const oa = pinBack.get(idOf.get(ia))?.get(pa), ob = pinBack.get(idOf.get(ib))?.get(pb);
    if (!oa || !ob) { skipped.push(`wire ${desc}: pin ${!oa ? ea : eb} is not in the Wokwi mapping`); continue; }
    c.wires.push({ id: c.nextWid++, a: [uidOf.get(ia), oa], b: [uidOf.get(ib), ob], color: null, ...(v ? { via: v } : {}) }); nw++;
  }
  return { circuit: c, skipped, notes, counts: { parts: c.parts.length, wires: nw, resistors: nres } };
}

// Wokwi has no "tied on purpose" flag: a signal-input pin wired straight to ground or a fixed supply (OE to GND, SRCLR to 5V) is marked as a deliberate tie.
export function markTies(circuit, P) {
  let n = 0;
  for (const w of circuit.wires) {
    const x = pinInfo(circuit, P, ...w.a), y = pinInfo(circuit, P, ...w.b); if (!x || !y || w.tie || w.via) continue;
    const fixed = q => q.kind === 'gnd' || (q.kind === 'power' && q.volts != null && !q.accepts);
    if ((x.kind === 'sig_in' && fixed(y)) || (y.kind === 'sig_in' && fixed(x))) { w.tie = true; n++; }
  }
  return n;
}
