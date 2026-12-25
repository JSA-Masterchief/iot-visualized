// Schematic view of a circuit, drawn from its netlist (no layout data is stored): parts are labelled boxes with the pin names
// of the pins that are used, boards on the right and everything else on the left. Every signal net is one vertical track in
// the channel between them, with a stub from each pin; ground and supply nets are drawn as symbols with a label on each pin
// instead of a track (so a 20-wire circuit stays readable). A resistor typed on a wire is drawn as a resistor symbol on the
// pin's stub when one side of it is a single pin, and as a small box otherwise. Breadboards are not drawn: they only carry nets.
import { buildNets, labels, pinInfo, partOf } from './builder-core.js';

export const THEMES = {
  dark: { bg: 'none', box: '#17171b', stroke: '#4a4a54', title: '#ece7dd', dim: '#9a958a', pin: '#cfc9bc', gnd: '#8a8f98', pwr: '#e5484d', dot: '#ece7dd',
    sig: ['#4fb3ff', '#f5a524', '#3ccf91', '#c47bff', '#ff7ab6', '#2dd4bf', '#facc15', '#fb923c', '#a3e635', '#60a5fa'] },
  light: { bg: '#ffffff', box: '#ffffff', stroke: '#222222', title: '#111111', dim: '#555555', pin: '#222222', gnd: '#444444', pwr: '#b3261e', dot: '#111111',
    sig: ['#1b6fc2', '#b86e00', '#13803f', '#7b3fb2', '#c2306f', '#0f8a7e', '#8a7300', '#c25a10', '#4d7a10', '#2a5db0'] },
};
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const CW = 6.7;                       // mono glyph width at 11 px
const ROW = 18, HEAD = 34, GAP = 22, MX = 24, MY = 20;
const shortName = n => n.name.replace(/\s*\(.*$/, '');
const fitText = (s, n) => (s.length > n ? s.slice(0, Math.max(1, Math.floor(n) - 1)) + '…' : s);
const ohm = v => String(v).replace(/\s*ohms?/i, 'Ω').replace(/\s+/g, '');

// The drawing as data: { boxes, stubs, tracks, width, height } (also what tests look at)
export function schematicModel(circuit, P) {
  const lab = labels(circuit, P), nets = buildNets(circuit, P, { split: true });
  const netOfPin = new Map(); nets.forEach(n => n.pins.forEach(([u, p]) => netOfPin.set(`${u}:${p}`, n)));
  const isRail = n => n.name === 'GND' || n.volts != null;
  // resistors: net on each side of every via wire
  const sideNet = (wid, s) => nets.find(n => n.res.some(r => r.rid === wid && r.side === s));
  const absorbed = new Map();          // net -> { into: net, value }
  const boxed = [];                    // resistors with several pins on both sides
  for (const w of circuit.wires) if (w.via) {
    const n1 = sideNet(w.id, 1), n2 = sideNet(w.id, 2);
    if (!n1 || !n2) continue;
    if (n1.pins.length === 1 && !absorbed.has(n1) && n1 !== n2) absorbed.set(n1, { into: n2, value: w.via });
    else if (n2.pins.length === 1 && !absorbed.has(n2) && n1 !== n2) absorbed.set(n2, { into: n1, value: w.via });
    else boxed.push({ wid: w.id, value: w.via, n1, n2 });
  }
  // parts that appear: those with a pin on a net (breadboards never)
  const used = new Map();              // uid -> Set(pin ids)
  for (const n of nets) for (const [u, p] of n.pins) (used.get(u) || used.set(u, new Set()).get(u)).add(p);
  const partsList = circuit.parts.filter(p => used.has(p.uid));
  const boxes = new Map();
  const mkBox = (id, title, sub, pinList, col) => {
    const w = Math.max(132, Math.min(250, Math.max(title.length * 7.4 + 24, ...pinList.map(p => p.name.length * CW + 40))));
    boxes.set(id, { id, title, sub, pins: pinList, col, w, h: HEAD + Math.max(1, pinList.length) * ROW + 8, x: 0, y: 0 });
  };
  for (const pl of partsList) {
    const part = P.get(pl.id), pins = part.pins.filter(q => used.get(pl.uid).has(q.id));
    mkBox(pl.uid, lab.get(pl.uid), part.name === lab.get(pl.uid).replace(/ #\d+$/, '') ? '' : part.name, pins.map(q => ({ id: q.id, name: q.name, kind: q.kind })), part.category === 'board' ? 'r' : 'l');
  }
  boxed.forEach((b, i) => mkBox(`R${b.wid}`, `R${i + 1}`, ohm(b.value), [{ id: '1', name: '1', kind: 'lead' }, { id: '2', name: '2', kind: 'lead' }], 'l'));
  const hasBoard = [...boxes.values()].some(b => b.col === 'r');
  if (!hasBoard) { let h = [0, 0]; for (const b of boxes.values()) { const c = h[0] <= h[1] ? 0 : 1; b.col = c ? 'r' : 'l'; h[c] += b.h; } }
  // stubs: one per pin on a drawn net, to the net it ends in
  const stubs = [];
  for (const b of boxes.values()) for (const pin of b.pins) {
    const key = `${b.id}:${pin.id}`;
    let net = netOfPin.get(key), res = null;
    if (typeof b.id === 'string') net = b.id.startsWith('R') ? (pin.id === '1' ? boxed.find(x => `R${x.wid}` === b.id).n1 : boxed.find(x => `R${x.wid}` === b.id).n2) : net;
    const ab = net && absorbed.get(net);
    if (ab) { res = ab.value; net = ab.into; }
    stubs.push({ box: b, pin, net, res });
  }
  // net -> stubs; rails get symbols, everything else a track
  const byNet = new Map();
  for (const s of stubs) if (s.net) (byNet.get(s.net) || byNet.set(s.net, []).get(s.net)).push(s);
  // vertical order: right column first (board pins keep their order), then left boxes sorted by where their wires go
  const colBoxes = c => [...boxes.values()].filter(b => b.col === c);
  const place = (list, col) => { let y = MY; for (const b of list) { b.y = y; y += b.h + GAP; } return y; };
  const R = colBoxes('r'); const hR = place(R, 'r');
  const rowY = (b, i) => b.y + HEAD + i * ROW + ROW / 2;
  // left column order: the parts wired to the board first (by where their wires land on it), then the parts wired to those, and so on,
  // so a chain board -> 74HC595 -> LEDs reads top to bottom. Parts that only touch ground and supplies go last.
  const placed = new Set(R);
  const meanTarget = b => {
    const ys = [];
    for (const s of stubs) {
      if (s.box !== b || !s.net || isRail(s.net)) continue;
      for (const o of byNet.get(s.net)) if (o.box !== b && placed.has(o.box)) ys.push(rowY(o.box, o.box.pins.indexOf(o.pin)));
    }
    return ys.length ? ys.reduce((a, c) => a + c, 0) / ys.length : null;
  };
  let todo = colBoxes('l'), L = [], yNext = MY;
  while (todo.length) {
    const ranked = todo.map(b => [b, meanTarget(b)]).filter(([, m]) => m != null).sort((x, y) => x[1] - y[1]).map(([b]) => b);
    const layer = ranked.length ? ranked : todo.slice();
    for (const b of layer) { b.y = yNext; yNext += b.h + GAP; placed.add(b); L.push(b); }
    todo = todo.filter(b => !layer.includes(b));
  }
  const hL = yNext;
  const tracked = [...byNet.keys()].filter(n => !isRail(n) && byNet.get(n).length >= 1);
  const yOf = s => rowY(s.box, s.box.pins.indexOf(s.pin));
  tracked.sort((a, b) => { const m = n => byNet.get(n).reduce((t, s) => t + yOf(s), 0) / byNet.get(n).length; return m(a) - m(b); });
  const needsTrack = n => byNet.get(n).length >= 2;
  const tr = tracked.filter(needsTrack);
  const maxLw = Math.max(0, ...L.map(b => b.w)), maxRw = Math.max(0, ...R.map(b => b.w));
  const chan = 70 + tr.length * 13;
  const xL = MX, xChanL = MX + maxLw, xRbox = xChanL + chan;
  for (const b of L) b.x = xL + (maxLw - b.w);
  for (const b of R) b.x = xRbox;
  const tracks = tr.map((n, i) => {
    const ys = byNet.get(n).map(yOf);
    return { net: n, x: xChanL + 34 + i * 13, y0: Math.min(...ys), y1: Math.max(...ys), color: i };
  });
  const width = xRbox + maxRw + MX, height = Math.max(hL, hR, 120) + MY - GAP;
  return { boxes: [...boxes.values()], stubs, tracks, byNet, absorbed, boxed, rails: [...byNet.keys()].filter(isRail), width, height, xChanL, xRbox, yOf };
}

export function renderSchematic(circuit, P, { theme = 'dark', title = true } = {}) {
  const th = THEMES[theme] || THEMES.dark, m = schematicModel(circuit, P);
  if (!m.boxes.length) return { svg: '', width: 0, height: 0, model: m };
  const T = title ? 30 : 0, W = m.width, H = m.height + T;
  const out = [`<svg xmlns="http://www.w3.org/2000/svg" class="sch-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="max-width:${W}px" role="img" aria-label="Schematic of ${esc(circuit.name)}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">`];
  if (th.bg !== 'none') out.push(`<rect width="${W}" height="${H}" fill="${th.bg}"/>`);
  if (title) out.push(`<text x="${MX}" y="22" font-size="14" font-family="Georgia,serif" font-style="italic" fill="${th.title}">${esc(circuit.name)}</text>`);
  out.push(`<g transform="translate(0,${T})" stroke-linecap="round" stroke-linejoin="round">`);
  const trackOf = new Map(m.tracks.map(t => [t.net, t]));
  const pinX = s => (s.box.col === 'l' ? s.box.x + s.box.w : s.box.x), dirOf = s => (s.box.col === 'l' ? 1 : -1);
  // boxes
  for (const b of m.boxes) {
    out.push(`<g><rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h - 4}" rx="6" fill="${th.box}" stroke="${th.stroke}" stroke-width="1.2"/>`
      + `<text x="${b.x + 10}" y="${b.y + 17}" font-size="12" font-weight="600" fill="${th.title}" font-family="system-ui,Segoe UI,Arial,sans-serif">${esc(fitText(b.title, (b.w - 20) / 7.2))}</text>`
      + (b.sub ? `<text x="${b.x + 10}" y="${b.y + 29}" font-size="9.5" fill="${th.dim}">${esc(fitText(b.sub, (b.w - 20) / 5.8))}</text>` : ''));
    b.pins.forEach((pn, i) => {
      const y = b.y + HEAD + i * ROW + ROW / 2, left = b.col === 'r';          // pin names sit inside, next to the edge the stubs leave from
      out.push(`<text x="${left ? b.x + 10 : b.x + b.w - 10}" y="${y + 4}" font-size="11" text-anchor="${left ? 'start' : 'end'}" fill="${th.pin}">${esc(pn.name.length > 26 ? pn.name.slice(0, 25) + '…' : pn.name)}</text>`);
    });
    out.push('</g>');
  }
  // tracks
  m.tracks.forEach(t => {
    const col = th.sig[t.color % th.sig.length];
    out.push(`<line x1="${t.x}" y1="${t.y0}" x2="${t.x}" y2="${t.y1}" stroke="${col}" stroke-width="2"/>`
      + `<text x="${t.x + 3}" y="${t.y0 - 6}" font-size="9" fill="${col}" stroke="${th.bg === 'none' ? '#0c0c0f' : th.bg}" stroke-width="3" paint-order="stroke" transform="rotate(-60 ${t.x + 3} ${t.y0 - 6})">${esc(shortName(t.net))}</text>`);
  });
  // stubs
  for (const s of m.stubs) {
    if (!s.net) continue;
    const y = s.box.y + HEAD + s.box.pins.indexOf(s.pin) * ROW + ROW / 2, x0 = pinX(s), d = dirOf(s), t = trackOf.get(s.net), rail = !t && (s.net.name === 'GND' || s.net.volts != null);
    const col = t ? th.sig[t.color % th.sig.length] : s.net.name === 'GND' ? th.gnd : s.net.volts != null ? th.pwr : th.sig[0];
    const x1 = t ? t.x : x0 + d * (s.res ? 62 : 30);
    // resistor symbol on the stub
    const sym = s.res ? (() => { const a = x0 + d * 12, b = x0 + d * 40, zig = []; for (let i = 0; i <= 6; i++) zig.push(`${a + (b - a) * i / 6},${y + (i === 0 || i === 6 ? 0 : i % 2 ? -4 : 4)}`);
      return { line: `M${x0},${y} L${a},${y} L${zig.join(' L')} L${b},${y} L${t ? t.x : x1},${y}`, txt: `<text x="${(a + b) / 2}" y="${y - 8}" font-size="9" text-anchor="middle" fill="${th.dim}">${esc(ohm(s.res))}</text>` }; })() : null;
    out.push(`<path d="${sym ? sym.line : `M${x0},${y} L${x1},${y}`}" fill="none" stroke="${col}" stroke-width="1.6"/>${sym ? sym.txt : ''}`);
    if (t) out.push(`<circle cx="${t.x}" cy="${y}" r="2.6" fill="${col}"/>`);
    else if (rail && s.net.name === 'GND') out.push(`<g stroke="${col}" stroke-width="1.6"><line x1="${x1}" y1="${y - 6}" x2="${x1}" y2="${y + 6}"/><line x1="${x1 + d * 4}" y1="${y - 4}" x2="${x1 + d * 4}" y2="${y + 4}"/><line x1="${x1 + d * 8}" y1="${y - 2}" x2="${x1 + d * 8}" y2="${y + 2}"/></g>`);
    else if (rail) out.push(`<line x1="${x1}" y1="${y - 6}" x2="${x1}" y2="${y + 6}" stroke="${col}" stroke-width="2.2"/><text x="${x1 + d * 5}" y="${y + 4}" font-size="10" fill="${col}" text-anchor="${d > 0 ? 'start' : 'end'}">${esc(shortName(s.net))}</text>`);
    else out.push(`<text x="${x1 + d * 4}" y="${y + 4}" font-size="10" fill="${th.dim}" text-anchor="${d > 0 ? 'start' : 'end'}">${esc(shortName(s.net))}</text>`);
  }
  out.push('</g></svg>');
  return { svg: out.join(''), width: W, height: H, model: m };
}
