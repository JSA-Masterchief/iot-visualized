// Netlist exports built from the circuit's physical nets (a resistor typed on a wire splits the net, breadboards only carry nets).
import { buildNets, labels, pinInfo, flatWires, partOf, WIRE_GND, WIRE_POWER } from './builder-core.js';
import { isBreadboard } from './breadboard.js';

const q = s => `"${String(s ?? '').replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`;
const ohmValue = v => {
  const m = /^\s*(\d+(?:\.\d+)?)\s*([kKmM]?)\s*(?:ohms?|Ω)?\s*$/i.exec(String(v));
  return m ? `${m[1]}${m[2].toLowerCase() === 'm' ? 'M' : m[2].toLowerCase()}` : String(v);
};
const prefixOf = part => part.category === 'board' ? 'U' : part.category === 'display' ? 'DS' : /resistor/.test(part.id) ? 'R' : /(^|-)led/.test(part.id) ? 'D' : part.category === 'power' ? 'PS' : part.category === 'output' ? 'LS' : 'U';

// KiCad 6+ netlist (.net, s-expression) that KiCad's PCB editor reads with File > Import > Netlist.
// Footprints are NOT assigned (we do not have a footprint for every part): assign them in KiCad's footprint assignment tool.
export function kicadNetlist(circuit, P, { tool = 'IoT Visualized Circuit Builder' } = {}) {
  const lab = labels(circuit, P), nets = buildNets(circuit, P, { split: true });
  const counts = new Map(), refOf = new Map(), comps = [];
  const nextRef = pre => { const n = (counts.get(pre) || 0) + 1; counts.set(pre, n); return `${pre}${n}`; };
  for (const pl of circuit.parts) {
    const part = P.get(pl.id); if (!part || isBreadboard(part)) continue;
    const ref = nextRef(prefixOf(part)); refOf.set(pl.uid, ref);
    comps.push({ ref, value: lab.get(pl.uid), part: part.id, desc: part.name, pins: part.pins });
  }
  const resRef = new Map();
  for (const w of circuit.wires) if (w.via) { const ref = nextRef('R'); resRef.set(w.id, ref); comps.push({ ref, value: ohmValue(w.via), part: 'resistor', desc: `Resistor typed on a wire (${w.via})`, pins: [] }); }
  const taken = new Set(), names = new Map();
  for (const n of nets) {
    let nm = n.name === 'GND' ? 'GND' : n.volts != null ? `+${+n.volts}V` : n.name.replace(/[^A-Za-z0-9_+\-./]/g, '_');
    const base = nm; for (let k = 2; taken.has(nm); k++) nm = `${base}_${k}`;
    taken.add(nm); names.set(n, nm);
  }
  const date = new Date().toISOString().slice(0, 19).replace('T', ' ');
  const out = [`(export (version "E")`, `  (design (source ${q(circuit.name)}) (date ${q(date)}) (tool ${q(tool)}))`, `  (components`];
  for (const c of comps) out.push(`    (comp (ref ${q(c.ref)}) (value ${q(c.value)}) (footprint "") (libsource (lib "iot-visualized") (part ${q(c.part)}) (description ${q(c.desc)})) (sheetpath (names "/") (tstamps "/")) (tstamp ${q((Math.abs(hash(c.ref + circuit.name)) % 0xffffffff).toString(16).padStart(8, '0'))}))`);
  out.push('  )', '  (nets');
  nets.forEach((n, i) => {
    out.push(`    (net (code ${q(i + 1)}) (name ${q(names.get(n))})`);
    for (const [uid, pin] of n.pins) { const pi = pinInfo(circuit, P, uid, pin); out.push(`      (node (ref ${q(refOf.get(uid))}) (pin ${q(pin)}) (pinfunction ${q(pi?.name ?? pin)}) (pintype "passive"))`); }
    for (const r of n.res) out.push(`      (node (ref ${q(resRef.get(r.rid))}) (pin ${q(r.side)}) (pinfunction ${q(String(r.side))}) (pintype "passive"))`);
    out.push('    )');
  });
  out.push('  )', ')');
  return { text: out.join('\n') + '\n', components: comps.length, nets: nets.length };
}
function hash(s) { let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(31, h) + s.charCodeAt(i)) | 0; return h; }

// One row per connection, with breadboards taken out: what to wire in a tool that has no netlist import (Fritzing's breadboard view)
export function wiringCsv(circuit, P) {
  const lab = labels(circuit, P), qq = s => `"${String(s ?? '').replace(/"/g, '""')}"`;
  const rows = ['from part,from pin,to part,to pin,colour,resistor in wire,through breadboard'];
  for (const w of flatWires(circuit, P)) {
    const colour = w.color === WIRE_POWER ? 'red' : w.color === WIRE_GND ? 'black' : w.color || '';
    rows.push([qq(lab.get(w.a[0])), qq(pinInfo(circuit, P, ...w.a)?.name), qq(lab.get(w.b[0])), qq(pinInfo(circuit, P, ...w.b)?.name), qq(colour), qq(w.via || ''), w.linked ? 'yes' : 'no'].join(','));
  }
  return rows.join('\n') + '\n';
}
