// What the circuit on the stage offers the Blocks editor: the board's usable pins and one "item" per part that is wired to a
// board signal pin ("LED on D9", "Push button on D10", "Servo SG90 on D9"...). No DOM and no Blockly here.
//   const info = circuitItems(circuit, P)   circuit/P as in builder-core.js (a project page builds the circuit with fromProject())
//   info = { fqbn, boardName, pins: [{ value:'9'|'A0', name:'D9', label:'D9', pwm }], items: [...], ready }
import { buildNets } from './builder-core.js';
import { arduinoPin } from './sketchgen.js';

const PWM = { uno: [3, 5, 6, 9, 10, 11], nano: [3, 5, 6, 9, 10, 11], mega: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 44, 45, 46] };
const AVR = { 'arduino:avr:uno': 'uno', 'arduino:avr:nano': 'nano', 'arduino:avr:mega': 'mega', 'arduino:avr:megaADK': 'mega' };
const isBoard = p => p && p.category === 'board';
export const shortName = n => String(n || 'Part').replace(/\(.*?\)/g, '').split(/[,:–—]/)[0].replace(/\s+/g, ' ').trim() || 'Part';
const cname = s => s.toUpperCase().replace(/[^A-Z0-9]+/g, '_').replace(/^_+|_+$/g, '').replace(/^(\d)/, '_$1');

export function circuitItems(circuit, P) {
  const boardPl = circuit.parts.find(p => isBoard(P.get(p.id)));
  const board = boardPl && P.get(boardPl.id);
  const fam = board && AVR[String(board.code?.fqbn || '').replace(/:cpu=.*/, '')];
  const out = { fqbn: board?.code?.fqbn || null, boardName: board?.name || null, pins: [], items: [], ready: false };
  if (!board) { out.pins = defaultPins(); return out; }
  const pwmSet = new Set(PWM[fam] || []);
  for (const bp of board.pins) {
    if (!['gpio', 'analog'].includes(bp.kind)) continue;
    const v = arduinoPin(bp); if (!v) continue;
    out.pins.push({ value: v, name: String(bp.name).trim(), pwm: pwmSet.has(+v) });
  }
  if (!out.pins.length) out.pins = defaultPins();
  const pinBy = new Map(out.pins.map(p => [p.value, p]));
  // every part pin that shares a net with a board signal pin; remember which parts touch a ground or a supply
  const rows = [], grounded = new Set(), powered = new Set();
  for (const net of buildNets(circuit, P)) {
    const bpi = net.info.filter(i => i.uid === boardPl.uid && i.p);
    const hasG = bpi.some(i => i.p.kind === 'gnd'), hasV = bpi.some(i => i.p.kind === 'power');
    for (const i of net.info) {
      if (i.uid === boardPl.uid || !i.p || isBoard(i.part)) continue;
      if (hasG) grounded.add(i.uid); if (hasV) powered.add(i.uid);
    }
    for (const b of bpi) {
      if (['power', 'gnd'].includes(b.p.kind)) continue;
      const v = arduinoPin(b.p); if (!v) continue;
      for (const i of net.info) if (i.uid !== boardPl.uid && i.p && !['power', 'gnd'].includes(i.p.kind) && !isBoard(i.part)) rows.push({ uid: i.uid, part: i.part, pin: i.p, bp: b.p, value: v });
    }
  }
  const byPart = new Map();
  for (const r of rows) { if (!byPart.has(r.uid)) byPart.set(r.uid, []); byPart.get(r.uid).push(r); }
  const used = new Set();
  const add = (it) => {
    let c = it.cname; for (let k = 2; used.has(c); k++) c = it.cname + '_' + k;
    used.add(c);
    let id = `${it.kind}:${it.pin}`; for (let k = 2; out.items.some(x => x.id === id); k++) id = `${it.kind}:${it.pin}#${k}`;   // stable across edits: saved blocks refer to it
    out.items.push({ ...it, cname: c, id });
  };
  for (const [uid, list] of byPart) {
    const part = list[0].part, txt = `${part.id} ${part.name}`.toLowerCase(), sn = shortName(part.name);
    const multi = list.length > 1;
    const lab = r => `${sn}${multi ? ' ' + r.pin.name : ''} on ${r.bp.name}`;
    const base = r => ({ part: part.name, uid, pin: r.value, pinName: String(r.bp.name).trim(), partPin: r.pin.id, label: lab(r), cname: cname(`${sn}${multi ? ' ' + r.pin.name : ''} ${r.bp.name}`), pwm: pinBy.get(r.value)?.pwm || false });
    // seven-segment digit: segments a-g all on board pins
    const seg = ['A', 'B', 'C', 'D', 'E', 'F', 'G'].map(k => list.find(r => String(r.pin.id).toUpperCase() === k));
    if (/segment|7seg/.test(txt) && seg.every(Boolean)) {
      const com = part.pins.filter(p => /^COM/i.test(p.id)).map(p => p.id);
      const comG = com.length > 0 && grounded.has(uid), comV = powered.has(uid);
      if (comG || comV) {
        const dp = list.find(r => String(r.pin.id).toUpperCase() === 'DP');
        add({ kind: 'seg7', part: part.name, uid, label: `7-seg digit on ${seg[0].bp.name}..${seg[6].bp.name}`, cname: 'SEG7', pin: seg[0].value, pins: seg.map(r => r.value), dp: dp ? dp.value : null, invert: !comG });
        continue;
      }
    }
    for (const r of list) {
      const id = String(r.pin.id).toLowerCase(), k = r.pin.kind;
      if (/servo/.test(txt)) add({ ...base(r), kind: 'servo' });
      else if (/buzzer|speaker|piezo/.test(txt)) add({ ...base(r), kind: 'buzzer' });
      else if (/button|switch|tactile|push/.test(txt) && !/servo|dip/.test(txt)) add({ ...base(r), kind: 'button', pressed: grounded.has(uid) ? 'LOW' : 'HIGH', pull: grounded.has(uid) });
      else if (k === 'anode' || /\bled\b|rgb|lamp|bulb/.test(txt) && !/sensor/.test(txt)) add({ ...base(r), kind: 'led' });
      else if (/^A\d+$/i.test(r.value) && !['sig_in', 'ctl'].includes(k)) add({ ...base(r), kind: 'read', analog: true });
      else if (['sig_out', 'io', 'input', 'output'].includes(k) || /out|sig/.test(id) && k !== 'sig_in') add({ ...base(r), kind: 'read', analog: /^A\d+$/i.test(r.value) });
      else add({ ...base(r), kind: 'dout' });
    }
  }
  out.ready = true;
  return out;
}

export function defaultPins() {
  const p = [];
  for (let i = 0; i <= 13; i++) p.push({ value: String(i), name: 'D' + i, pwm: PWM.uno.includes(i) });
  for (let i = 0; i <= 5; i++) p.push({ value: 'A' + i, name: 'A' + i, pwm: false });
  return p;
}
