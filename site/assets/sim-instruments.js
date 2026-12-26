// Bench instruments for the simulator panel: logic analyzer (UART / I2C / SPI decoders, cursors, VCD export), multimeter, oscilloscope.
//   const inst = createInstruments({ sim, host, names });   inst.mount(containerElement);   inst.api  (also on window.iotInstruments)
// What is real and what is rebuilt:
//   * every board pin and any other net you pick is recorded from the emulator's own pin changes, stamped with the CPU cycle (AVR: 62.5 ns steps, RP2040: 1 ns);
//   * the emulators do not toggle a pin for hardware UART / I2C bytes, so those waveforms are rebuilt from the bytes at the bus clock (sim-decode.js) and labelled so;
//   * voltages are the simulator's idealised net voltages (no noise, no ringing, no analog bandwidth).
import * as D from './sim-decode.js';

const CSS = `
.instr{margin-top:6px;border-top:1px solid var(--line);padding-top:10px}
.instr>summary{cursor:pointer;font:500 12px/1 var(--mono);letter-spacing:.06em;color:var(--brass2);list-style:none;padding:4px 0}
.instr>summary::-webkit-details-marker{display:none}.instr>summary:before{content:"+ ";}.instr[open]>summary:before{content:"- ";}
.instr .itabs{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}
.instr button,.instr select,.instr input[type=text]{font:500 12px/1 var(--mono);letter-spacing:.03em;color:var(--ink2);background:var(--panel2);border:1px solid var(--line2);border-radius:999px;padding:8px 12px;cursor:pointer;max-width:100%}
.instr button:hover:not(:disabled),.instr select:hover{border-color:var(--brass);color:var(--brass2)}
.instr button[aria-pressed="true"],.instr button.on{background:var(--brass-dim);color:var(--brass2);border-color:var(--brass)}
.instr .ipane{display:grid;gap:10px}.instr .ipane[hidden]{display:none}
.instr .irow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font:12px/1.3 var(--mono);color:var(--ink2)}
.instr .irow label{display:inline-flex;gap:6px;align-items:center}
.instr canvas{width:100%;display:block;background:#07080a;border:1px solid var(--line);border-radius:10px;touch-action:pan-y}
.instr .chip{display:inline-flex;gap:6px;align-items:center;border:1px solid var(--line2);border-radius:999px;padding:4px 6px 4px 10px;font:12px var(--mono);color:var(--ink)}
.instr .chip i{width:9px;height:9px;border-radius:50%;display:inline-block}
.instr .chip button{padding:2px 7px;border-radius:999px;font-size:11px}
.instr pre.dec{margin:0;max-height:150px;overflow:auto;background:#050506;border:1px solid var(--line);border-radius:10px;padding:10px 12px;font:12px/1.5 var(--mono);color:#cfd6e2;white-space:pre}
.instr .note{font:12px/1.4 var(--mono);color:var(--ink3);margin:0}
.instr .dmm{display:grid;gap:8px;grid-template-columns:minmax(0,1fr);max-width:560px}
.instr .dmm .lcd{background:#cfe6c4;color:#16301a;border-radius:12px;border:3px solid #2b2f36;padding:12px 16px;font:600 38px/1.1 var(--mono);text-align:right;letter-spacing:.04em;min-height:52px;box-shadow:inset 0 2px 6px rgba(0,0,0,.35)}
.instr .dmm .lcd small{display:block;font:500 11px/1.4 var(--mono);color:#35563a;text-align:right;letter-spacing:.02em;margin-top:2px}
.instr .read{display:flex;flex-wrap:wrap;gap:6px 16px;font:12px/1.4 var(--mono);color:var(--ink2)}.instr .read b{color:var(--brass2);font-weight:500}
`;
const COLORS = ['#ffd24a', '#4cc9f0', '#ff6b8b', '#7ee081', '#c792ea', '#ff9f43', '#2ee6c8', '#c8d0dc'];
const RAILS = /^(GND|5V|3V3|VIN|VBUS|VSYS|5V0|IOREF|3V3_OUT)/i;
const h = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (k === 'class') e.className = v; else if (k.startsWith('on')) e[k] = v; else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v); } for (const c of kids.flat()) if (c != null) e.append(c); return e; };
// first index with arr[i] > x
const upper = (arr, x) => { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] > x) hi = m; else lo = m + 1; } return lo; };
const NICE = [1e-6, 2e-6, 5e-6, 1e-5, 2e-5, 5e-5, 1e-4, 2e-4, 5e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 5e-2, 0.1, 0.2, 0.5, 1, 2, 5];

export function createInstruments({ sim, host, names = {} }) {
  if (!document.getElementById('instrcss')) { const s = document.createElement('style'); s.id = 'instrcss'; s.textContent = CSS; document.head.appendChild(s); }
  const hz = () => sim.mcu.hz, vcc = () => sim.mcu.vcc, nowS = () => sim.cycles() / hz();
  const isPico = () => sim.mcu.kind === 'pico';
  const boardKey = sim.o.boardKey;
  const nameOf = key => key === boardKey ? 'Board' : (names[key] || key);

  // ---------------------------------------------------------------- rebuilt peripheral waveforms
  let syn = null;
  const fresh = () => ({ tx: new D.UartWave(vcc(), hz()), rx: new D.UartWave(vcc(), hz()), buses: new Map(), uartBytes: [], baud: null });
  const trim = w => { if (w.t.length > 300000) { w.t.splice(0, 100000); w.v.splice(0, 100000); } };
  syn = fresh();
  sim.listeners.push((type, d, cyc) => {
    if (type === 'reset') { syn = fresh(); return; }
    if (type === 'uart-tx' || type === 'uart-rx') {
      const baud = d.baud || (isPico() ? 115200 : 9600); syn.baud = baud;
      (type === 'uart-tx' ? syn.tx : syn.rx).byte(cyc, d.byte, baud); trim((type === 'uart-tx' ? syn.tx : syn.rx).w);
    } else if (type === 'i2c') {
      let w = syn.buses.get(d.bus); if (!w) { w = new D.I2CWave(vcc(), hz(), d.bus.hzScl()); syn.buses.set(d.bus, w); }
      w.setClock(d.bus.hzScl());
      if (d.ev === 'start') w.start(cyc); else if (d.ev === 'stop') w.stop(cyc);
      else if (d.ev === 'addr') w.byte(cyc, (d.addr << 1) | (d.write ? 0 : 1), d.ack ? 0 : 1);
      else if (d.ev === 'wr') w.byte(cyc, d.v, d.ack ? 0 : 1);
      else if (d.ev === 'rd') w.byte(cyc, d.v, d.ack ? 0 : 1);
      trim(w.sda); trim(w.scl);
    }
  });

  // ---------------------------------------------------------------- channels: nets and rebuilt lines
  function boardPinsOfBuses() {
    const out = []; for (const bp of sim.mcu.i2cPins || []) if (bp.bus.devs.size) out.push(bp);
    return out;
  }
  let catCache = null, catKey = '';
  function catalogue() {
    const key = sim.nodeList.length + ':' + sim.mcu.kind;
    if (catCache && catKey === key) return catCache;
    const by = new Map();
    sim.nodeList.forEach(([k, pin], i) => { const r = sim.rep[i]; if (r == null) return; if (!by.has(r)) by.set(r, []); by.get(r).push({ key: k, pin, i }); });
    const hidden = new Set();                               // board pins whose waveform only exists as rebuilt lines
    const synCh = [];
    const buses = boardPinsOfBuses();
    for (const bp of buses) {
      const sdaPin = bp.sda.find(p => sim.nodeIx.has(boardKey + '|' + p)), sclPin = bp.scl.find(p => sim.nodeIx.has(boardKey + '|' + p));
      if (!sdaPin || !sclPin) continue;
      bp.sda.concat(bp.scl).forEach(p => hidden.add(p));
      const wave = () => { let w = syn.buses.get(bp.bus); if (!w) { w = new D.I2CWave(vcc(), hz(), bp.bus.hzScl()); syn.buses.set(bp.bus, w); } return w; };
      synCh.push({ id: 'syn:i2c:' + sdaPin, label: `${sdaPin === 'SDA' ? '' : sdaPin + ' '}SDA (I2C, rebuilt)`, group: 'Rebuilt from the I2C bytes', get: () => wave().sda, synth: true, role: 'sda', bus: bp.bus });
      synCh.push({ id: 'syn:i2c:' + sclPin, label: `${sclPin === 'SCL' ? '' : sclPin + ' '}SCL (I2C, rebuilt)`, group: 'Rebuilt from the I2C bytes', get: () => wave().scl, synth: true, role: 'scl', bus: bp.bus });
    }
    if (!isPico()) {
      for (const [pin, role] of [['D1', 'tx'], ['D0', 'rx']]) for (const k of sim.nodeIx.keys()) if (k.startsWith(boardKey + '|' + pin) && /^D[01](_|$)/.test(k.split('|')[1])) hidden.add(k.split('|')[1]);
      synCh.push({ id: 'syn:uart-tx', label: 'TX (D1) UART, rebuilt', group: 'Rebuilt from the UART bytes', get: () => syn.tx.w, synth: true, role: 'tx' });
      synCh.push({ id: 'syn:uart-rx', label: 'RX (D0) UART, rebuilt', group: 'Rebuilt from the UART bytes', get: () => syn.rx.w, synth: true, role: 'rx' });
    } else {
      synCh.push({ id: 'syn:uart-tx', label: 'USB serial out (virtual UART)', group: 'Rebuilt from the USB serial bytes', get: () => syn.tx.w, synth: true, role: 'tx' });
      synCh.push({ id: 'syn:uart-rx', label: 'USB serial in (virtual UART)', group: 'Rebuilt from the USB serial bytes', get: () => syn.rx.w, synth: true, role: 'rx' });
    }
    const nets = [];
    for (const [r, mem] of by) {
      const bp = mem.filter(m => m.key === boardKey), rep = bp[0] || mem[0];
      if (bp.some(m => hidden.has(m.pin))) continue;
      const rail = bp.length && bp.every(m => RAILS.test(m.pin)) || (!bp.length && mem.length === 1 && false);
      const others = mem.filter(m => m.key !== boardKey);
      const label = bp.length ? bp.map(m => m.pin).join('/') + (others.length ? ` > ${others[0].pin}${others.length > 1 ? ' +' + (others.length - 1) : ''}` : '')
        : `${nameOf(mem[0].key)} ${mem[0].pin}${mem.length > 1 ? ' +' + (mem.length - 1) : ''}`;
      nets.push({ id: 'net:' + rep.key + '|' + rep.pin, label, group: bp.length ? 'Board pins and their nets' : 'Part pins', get: () => sim.trace(rep.key, rep.pin), key: rep.key, pin: rep.pin, rail, board: bp.length > 0, members: mem });
    }
    nets.sort((a, b) => (b.board - a.board) || (a.rail - b.rail) || a.label.localeCompare(b.label, undefined, { numeric: true }));
    catCache = { nets, synth: synCh, all: [...synCh, ...nets] }; catKey = key; return catCache;
  }
  sim.listeners.push(t => { if (t === 'reset') catCache = null; });
  const byId = id => catalogue().all.find(c => c.id === id) || null;

  // ---------------------------------------------------------------- shared canvas helpers
  const theme = () => { const cs = getComputedStyle(document.documentElement); const g = n => cs.getPropertyValue(n).trim(); return { ink: g('--ink2') || '#aab', dim: g('--ink3') || '#778', line: g('--line2') || '#334', brass: g('--brass2') || '#ffc857' }; };
  function fit(cv, hCss) {
    const dpr = Math.min(devicePixelRatio || 1, 2), w = Math.max(280, Math.floor(cv.clientWidth)); const wp = Math.round(w * dpr), hp = Math.round(hCss * dpr);
    if (cv.width !== wp || cv.height !== hp) { cv.width = wp; cv.height = hp; cv.style.height = hCss + 'px'; }
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); return { g, w, h: hCss };
  }
  const tickStep = span => { const raw = span / 8; const p = Math.pow(10, Math.floor(Math.log10(raw))); for (const m of [1, 2, 5, 10]) if (m * p >= raw) return m * p; return p; };

  // ---------------------------------------------------------------- logic analyzer
  const LA = { sel: [], live: true, span: 0.02, end: 0, cur: { a: null, b: null }, hover: null, dec: { type: 'none', uart: { line: null, baud: 'auto' }, i2c: { sda: null, scl: null }, spi: { clk: null, mosi: null, miso: null, cs: null, mode: 0, lsb: false } }, cache: { key: '', res: null, at: 0 }, frozenNow: 0 };
  const LH = 38, GUT = 112, TOP = 24;
  const laTrace = id => { const c = byId(id); return c ? c.get() : null; };
  const edgesOf = id => { const tr = laTrace(id); return tr ? D.toEdges(tr, hz(), vcc()) : { t: [], l: [] }; };
  function setChannels(ids) { LA.sel = ids.filter(id => byId(id)).slice(0, 8); LA.sel.forEach(id => laTrace(id)); }
  function autoPick() {
    const cat = catalogue(), picks = [];
    const used = cat.nets.filter(n => n.board && !n.rail).map(n => ({ n, e: sim.trace(n.key, n.pin).t.length })).filter(x => x.e > 1).sort((a, b) => b.e - a.e);
    const sampleBytes = syn.tx.w.t.length > 1 || syn.rx.w.t.length > 1;
    if (sampleBytes) picks.push('syn:uart-tx');
    for (const bp of boardPinsOfBuses()) { const sda = bp.sda.find(p => sim.nodeIx.has(boardKey + '|' + p)), scl = bp.scl.find(p => sim.nodeIx.has(boardKey + '|' + p)); if (sda && scl && (syn.buses.get(bp.bus)?.sda.t.length > 1)) { picks.push('syn:i2c:' + sda, 'syn:i2c:' + scl); break; } }
    for (const x of used) if (picks.length < 4) picks.push(x.n.id);
    if (!picks.length) for (const n of cat.nets.filter(n => n.board && !n.rail).slice(0, 4)) picks.push(n.id);
    setChannels(picks); autoDecoder(); frameBurst();
  }
  // frame the latest burst of activity on the chosen channels (edges closer than 2 ms belong to one burst), capped at 50 ms
  function frameBurst() {
    const ts = []; for (const id of LA.sel) { const tr = laTrace(id); if (!tr) continue; for (let k = Math.max(1, tr.t.length - 4000); k < tr.t.length; k++) ts.push(tr.t[k] / hz()); }
    ts.sort((a, b) => a - b); const now = nowS(); const live = ts.filter(t => t <= now); if (live.length < 2) return false;
    let e = live.length - 1, b = e; while (b > 0 && live[b] - live[b - 1] < 0.002) b--;
    let t0 = live[b], t1 = live[e]; if (t1 - t0 > 0.05) t0 = t1 - 0.05;
    const pad = Math.max((t1 - t0) * 0.07, 2e-6); LA.span = Math.max(1e-5, t1 - t0 + 2 * pad); LA.end = t1 + pad; LA.live = false; return true;
  }
  function autoDecoder() {
    const cat = catalogue(), D_ = LA.dec;
    const has = r => LA.sel.find(id => byId(id)?.role === r);
    if (has('tx') && syn.tx.w.t.length > 1) { D_.type = 'uart'; D_.uart.line = has('tx'); D_.uart.baud = 'auto'; return; }
    if (has('sda') && has('scl')) { D_.type = 'i2c'; D_.i2c.sda = has('sda'); D_.i2c.scl = has('scl'); return; }
    // SPI by pin names on the parts: shift registers and displays name their pins SRCLK / SCK / SER / MOSI / RCLK / CS ...
    const nm = (re) => cat.nets.find(n => n.members.some(m => m.key !== boardKey && re.test(m.pin)) && n.board);
    const clk = nm(/^(SRCLK|SCK|SCLK|CLK|SHCP)$/i), mosi = nm(/^(SER|MOSI|SDI|DIN|DS|SI)$/i), cs = nm(/^(RCLK|CS|SS|NSS|LATCH|STCP|CE)$/i), miso = nm(/^(MISO|SDO|DOUT|SO)$/i);
    if (clk && (mosi || miso)) {
      Object.assign(D_.spi, { clk: clk.id, mosi: mosi?.id || null, miso: miso?.id || null, cs: cs?.id || null, mode: 0, lsb: false }); D_.type = 'spi';
      setChannels([...new Set([clk.id, mosi?.id, miso?.id, cs?.id, ...LA.sel].filter(Boolean))]);
    }
  }
  function decode() {
    const D_ = LA.dec; if (D_.type === 'none') return null;
    const tr = id => id ? laTrace(id) : null;
    const sig = [D_.type, JSON.stringify(D_[D_.type])].join('|') + '|' + LA.sel.map(id => { const t = tr(id); return t ? t.t.length : 0; }).join(',') + '|' + (syn.baud || '');
    const now = performance.now();
    if (LA.cache.key === sig && LA.cache.res) return LA.cache.res;
    if (now - LA.cache.at < 200 && LA.cache.res) return LA.cache.res;
    let res = null;
    const E = id => id ? edgesOf(id) : null;
    if (D_.type === 'uart' && D_.uart.line) {
      const e = E(D_.uart.line); let baud = D_.uart.baud === 'auto' ? (byId(D_.uart.line)?.synth ? syn.baud : D.detectBaud(e)) : +D_.uart.baud;
      if (D_.uart.baud === 'auto' && byId(D_.uart.line)?.synth && !baud) baud = 9600;
      res = baud ? { type: 'uart', baud, frames: D.decodeUart(e, baud) } : { type: 'uart', baud: null, frames: [] };
    } else if (D_.type === 'i2c' && D_.i2c.sda && D_.i2c.scl) {
      res = { type: 'i2c', ...D.decodeI2C(E(D_.i2c.sda), E(D_.i2c.scl)) };
    } else if (D_.type === 'spi' && D_.spi.clk) {
      const s = D_.spi; res = { type: 'spi', words: D.decodeSpi({ clk: E(s.clk), mosi: E(s.mosi), miso: E(s.miso), cs: E(s.cs) }, { cpol: s.mode >> 1, cpha: s.mode & 1, msbFirst: !s.lsb }) };
    }
    LA.cache = { key: sig, res, at: now }; return res;
  }
  const ascii = v => v >= 32 && v < 127 ? String.fromCharCode(v) : v === 10 ? '\\n' : v === 13 ? '\\r' : '.';
  function annotations(res) {   // -> [{ id (lane channel), t0, t1, text, bad }]
    const D_ = LA.dec, out = [];
    if (!res) return out;
    if (res.type === 'uart') for (const f of res.frames) out.push({ id: D_.uart.line, t0: f.t0, t1: f.t1, text: D.hex(f.v) + ' ' + ascii(f.v), bad: !f.ok });
    if (res.type === 'i2c') for (const it of res.items) {
      if (it.kind === 'start') out.push({ id: D_.i2c.sda, t0: it.t0, t1: it.t0, text: it.rep ? 'Sr' : 'S', mark: true });
      else if (it.kind === 'stop') out.push({ id: D_.i2c.sda, t0: it.t0, t1: it.t0, text: 'P', mark: true });
      else out.push({ id: D_.i2c.sda, t0: it.t0, t1: it.t1, text: (it.kind === 'addr' ? D.hex(it.addr) + ' ' + it.rw : D.hex(it.v)) + (it.ack ? '' : ' NACK'), bad: !it.ack, addr: it.kind === 'addr', alt: it.kind === 'addr' ? D.hex(it.addr) : null });
    }
    if (res.type === 'spi') for (const w of res.words) {
      if (D_.spi.mosi) out.push({ id: D_.spi.mosi, t0: w.t0, t1: w.t1, text: D.hex(w.mosi) });
      if (D_.spi.miso) out.push({ id: D_.spi.miso, t0: w.t0, t1: w.t1, text: D.hex(w.miso) });
    }
    return out;
  }
  function decodedText(res, t0, t1) {
    if (!res) return LA.dec.type === 'none' ? 'Pick a decoder to see bytes here. Cursors: click the waveform to place A, click again for B.' : 'Choose the lines for the decoder.';
    const L = [];
    if (res.type === 'uart') {
      if (!res.baud) return 'UART: no edges to measure the baud rate from yet.';
      const nom = D.BAUDS.find(b => Math.abs(b / res.baud - 1) < 0.03) || res.baud; L.push(`UART  ${nom} baud${nom !== res.baud ? ' (the chip divider gives ' + res.baud + ')' : ''}, 8N1   (${res.frames.length} bytes)`);
      const fr = res.frames; L.push('text: ' + fr.slice(-120).map(f => ascii(f.v)).join(''));
      for (const f of fr.slice(-40)) L.push(`${D.fmtTime(f.t0).padStart(10)}  ${D.hex(f.v)}  '${ascii(f.v)}'${f.ok ? '' : '  ' + f.err + ' error'}`);
    } else if (res.type === 'i2c') {
      L.push(`I2C  (${res.transactions.length} transactions)`);
      for (const t of res.transactions.slice(-60)) L.push(`${D.fmtTime(t.t0).padStart(10)}  addr ${t.addr == null ? '--' : D.hex(t.addr)} ${t.rw || ''} ${t.ack ? 'ACK' : 'NACK'}  [${t.bytes.slice(0, 12).map(b => D.hex(b.v) + (b.ack ? '' : '!')).join(' ')}${t.bytes.length > 12 ? ' ... ' + t.bytes.length + ' bytes' : ''}]${t.stop ? ' P' : ''}`);
    } else if (res.type === 'spi') {
      L.push(`SPI mode ${LA.dec.spi.mode}, ${LA.dec.spi.lsb ? 'LSB' : 'MSB'} first  (${res.words.length} words)`);
      for (const w of res.words.slice(-60)) L.push(`${D.fmtTime(w.t0).padStart(10)}  ${LA.dec.spi.mosi ? 'MOSI ' + D.hex(w.mosi) : ''}  ${LA.dec.spi.miso ? 'MISO ' + D.hex(w.miso) : ''}`);
    }
    return L.join('\n');
  }
  function drawLA(cv) {
    const { g, w } = fit(cv, TOP + Math.max(1, LA.sel.length) * LH + 6), T = theme(), H = TOP + Math.max(1, LA.sel.length) * LH + 6;
    g.fillStyle = '#07080a'; g.fillRect(0, 0, w, H);
    const now = LA.live ? nowS() : LA.end, t1 = now, t0 = t1 - LA.span, X = t => GUT + (t - t0) / LA.span * (w - GUT - 8);
    LA._x = X; LA._t0 = t0; LA._t1 = t1; LA._w = w;
    g.font = '11px ui-monospace,Consolas,monospace'; g.textBaseline = 'middle';
    const st = tickStep(LA.span), first = Math.ceil(t0 / st) * st;
    g.strokeStyle = '#1b2029'; g.fillStyle = T.dim; g.lineWidth = 1;
    for (let t = first; t <= t1 + 1e-12; t += st) { const x = Math.round(X(t)) + .5; g.beginPath(); g.moveTo(x, TOP - 4); g.lineTo(x, H); g.stroke(); g.fillText('+' + D.fmtTime(t - t0), x + 3, 10); }
    if (!LA.sel.length) { g.fillStyle = T.dim; g.fillText('Add up to 8 channels above (Auto-pick chooses the busy ones).', GUT, TOP + 18); return; }
    const res = decode(), ann = annotations(res);
    LA.sel.forEach((id, i) => {
      const c = byId(id); if (!c) return; const tr = c.get(), y0 = TOP + i * LH, hasAnn = ann.some(a => a.id === id), yH = y0 + (hasAnn ? 18 : 7), yL = y0 + LH - (hasAnn ? 5 : 9), col = COLORS[i % COLORS.length];
      g.fillStyle = col; g.textAlign = 'left'; g.fillText(c.label.length > 17 ? c.label.slice(0, 16) + '..' : c.label, 6, y0 + LH / 2); g.fillStyle = col; g.fillRect(0, y0 + 6, 3, LH - 16);
      g.strokeStyle = '#161a21'; g.beginPath(); g.moveTo(GUT, y0 + LH - 1.5); g.lineTo(w, y0 + LH - 1.5); g.stroke();
      const times = tr.t, s0 = t0 * hz(), s1 = t1 * hz(); let k = upper(times, s0) - 1;
      const lvl = v => v < 0 ? 2 : v >= vcc() * 0.5 ? 1 : 0, Y = l => l === 1 ? yH : l === 0 ? yL : (yH + yL) / 2;
      let cur = k >= 0 ? lvl(tr.v[k]) : 2, x = GUT;
      g.strokeStyle = col; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, Y(cur));
      let lastPx = -9, dense = 0;
      for (k = k + 1; k < times.length && times[k] <= s1; k++) {
        const nl = lvl(tr.v[k]); if (nl === cur) continue; const px = X(times[k] / hz());
        if (px - lastPx < 1.2) { dense++; if (dense > 1) { g.stroke(); g.fillStyle = col + '55'; g.fillRect(Math.floor(px), yH, 2, yL - yH); g.beginPath(); g.moveTo(px, Y(nl)); cur = nl; lastPx = px; continue; } }
        else dense = 0;
        g.lineTo(px, Y(cur)); g.lineTo(px, Y(nl)); cur = nl; lastPx = px;
      }
      g.lineTo(w - 8, Y(cur)); g.stroke(); g.lineWidth = 1;
      // decoder bubbles
      g.textAlign = 'center';
      for (const a of ann) {
        if (a.id !== id || a.t1 < t0 || a.t0 > t1) continue;
        const xa = X(a.t0), xb = Math.max(X(a.t1), xa + 2), bw = xb - xa;
        if (a.mark) { g.fillStyle = '#fff'; g.fillText(a.text, xa, y0 + 8); continue; }
        g.fillStyle = a.bad ? 'rgba(255,90,90,.45)' : a.addr ? 'rgba(76,201,240,.38)' : 'rgba(255,255,255,.20)'; g.fillRect(xa, y0 + 2, Math.max(bw - 1, 1), 13);
        const tx = bw > a.text.length * 6.2 + 4 ? a.text : a.alt && bw > a.alt.length * 6.2 + 4 ? a.alt : null; if (tx) { g.fillStyle = '#fff'; g.fillText(tx, xa + bw / 2, y0 + 8.5); }
      }
      g.textAlign = 'left';
    });
    // cursors and hover
    const cur = (t, col, tag) => { if (t == null || t < t0 || t > t1) return; const x = Math.round(X(t)) + .5; g.strokeStyle = col; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(x, TOP - 4); g.lineTo(x, H); g.stroke(); g.setLineDash([]); g.fillStyle = col; g.fillText(tag, x + 3, TOP + 6); };
    cur(LA.cur.a, '#ffd24a', 'A'); cur(LA.cur.b, '#4cc9f0', 'B'); if (LA.hover != null) cur(LA.hover, '#ffffff66', '');
  }
  function laReadout() {
    const { a, b } = LA.cur; let s = `window ${D.fmtTime(LA.span)} starting at ${D.fmtTime(LA._t0 ?? 0)} (ticks show time from the window start)  |  ${LA.live ? 'live' : 'paused'}`;
    if (a != null) s += `  |  A ${D.fmtTime(a)}`; if (b != null) s += `  |  B ${D.fmtTime(b)}`;
    if (a != null && b != null) { const d = Math.abs(b - a); s += `  |  delta ${D.fmtTime(d)}  (${D.fmtFreq(d > 0 ? 1 / d : null)})`; }
    return s;
  }
  function exportVcd() {
    const ch = LA.sel.map(id => byId(id)).filter(Boolean).map(c => { const t = c.get(); return { name: c.label.replace(/\s*\(.*$/, '') || c.label, t: t.t, v: t.v, synth: c.synth }; });
    const synthed = ch.filter(c => c.synth).length;
    return D.toVcd(ch, hz(), vcc(), { module: 'iot_sim', comment: `${sim.o.boardId} ${isPico() ? 'RP2040' : 'AVR'} ${hz() / 1e6} MHz clock; ${synthed ? synthed + ' channel(s) rebuilt from UART/I2C bytes (the emulator does not toggle a pin for them)' : 'all channels are recorded pin changes'}` });
  }
  function download(name, text) { const a = h('a', { href: URL.createObjectURL(new Blob([text], { type: 'text/plain' })), download: name }); document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); }

  // ---------------------------------------------------------------- multimeter
  const M = { mode: 'V', red: null, black: null, link: 0, pick: null, markers: [] };
  const endpoints = () => {
    const seen = new Set(), out = [];
    sim.nodeList.forEach(([key, pin], i) => { if (sim.rep[i] == null) return; const id = key + '|' + pin; if (seen.has(id)) return; seen.add(id); out.push({ id, key, pin, node: i, label: `${nameOf(key)} ${pin}` }); });
    out.sort((a, b) => (a.key === boardKey ? 0 : 1) - (b.key === boardKey ? 0 : 1) || a.label.localeCompare(b.label, undefined, { numeric: true }));
    return out;
  };
  const LED_VF = { red: 1.9, green: 2.2, yellow: 2.0, blue: 3.0, white: 3.0, orange: 2.0 };
  // voltage of a pin as a meter would show it: the net's time-averaged (DC mode) Thevenin voltage; an LED's forward drop clamps its anode
  function pinVolts(key, pin) {
    const node = sim.nodeIx.get(key + '|' + pin); if (node == null) return { v: null, note: 'not wired' };
    const t = sim.thev(node, 'avg'); if (!t) return { v: null, note: 'floating: nothing drives this net' };
    let v = t.v, note = '';
    const p = sim.parts.get(key);
    if (p && p.id === 'led-5mm' && pin === 'A') {
      const k = sim.thev(sim.node(key, 'K'), 'avg'), vf = LED_VF[p.state.color] || 2, vk = k ? k.v : 0;
      if (v - vk > vf) { v = vk + vf; note = 'LED forward drop applied (idealised Vf ' + vf + ' V)'; }
    }
    return { v, note };
  }
  const strong = node => { const net = sim.nets.get(sim.rep[node]); return !!net && net.drivers.some(d => !d.weak && d.v() != null); };
  function resistorLinks() { return sim.via.map(([a, b, r], i) => ({ i, a, b, r, na: sim.nodeList[a], nb: sim.nodeList[b] })); }
  function linkLabel(l) { const f = n => `${nameOf(n[0])} ${n[1]}`; const R = l.r >= 1000 ? l.r / 1000 + 'k' : l.r; return `${R} ohm: ${f(l.na)} to ${f(l.nb)}`; }
  function linkCurrent(l) {
    for (const [node, nd] of [[l.a, l.na], [l.b, l.nb]]) {
      const p = sim.parts.get(nd[0]);
      if (p && /^led-5mm$/.test(p.id) && (nd[1] === 'A' || nd[1] === 'K')) return { i: p.state.i, note: `current of the LED this resistor feeds (${p.state.color}), duty-weighted when PWM'd` };
      if (p && p.id === 'rgb-led') { const k = { R: 0, G: 1, B: 2 }[nd[1]]; if (k != null) return { i: p.state.rgb[k] * 0.009, note: 'estimated from the LED brightness the simulator drew' }; }
    }
    if (strong(l.a) && strong(l.b)) { const va = sim.thev(l.a, 'avg'), vb = sim.thev(l.b, 'avg'); if (va && vb) return { i: (va.v - vb.v) / l.r, note: 'Ohm\'s law across the resistor: both ends are driven' }; }
    return { i: null, note: 'only one end is driven and the load on the other is not modelled, so the simulator has no current to show' };
  }
  function meterReading() {
    if (M.mode === 'V') {
      if (!M.red || !M.black) return { text: '-- V', sub: 'Pick a red and a black point (or click two pins in the 3D view).' };
      const [rk, rp] = M.red.split('|'), [bk, bp] = M.black.split('|'), r = pinVolts(rk, rp), b = pinVolts(bk, bp);
      if (r.v == null || b.v == null) return { text: '-- V', sub: (r.v == null ? 'red: ' + r.note : 'black: ' + b.note) };
      const d = r.v - b.v; const sub = [r.note, b.note].filter(Boolean).join('; ');
      return { text: (d < 0 ? '-' : '') + Math.abs(d).toFixed(2) + ' V', sub: 'DC, averaged over ~20-40 ms like a meter in DC mode' + (sub ? '; ' + sub : ''), v: d };
    }
    const ls = resistorLinks(); const l = ls[M.link]; if (!l) return { text: '-- mA', sub: 'This circuit has no resistor links.' };
    const c = linkCurrent(l); if (c.i == null) return { text: '-- mA', sub: c.note };
    return { text: (c.i * 1000).toFixed(2) + ' mA', sub: c.note, i: c.i };
  }
  // pick pins in 3D: nearest wired pin to the click, within 36 px
  function enablePick(on) {
    const dom = host.renderer.domElement; if (M.pick) { dom.removeEventListener('pointerdown', M.pick.down, true); dom.removeEventListener('pointerup', M.pick.up, true); dom.style.cursor = ''; M.pick = null; }
    if (!on || !host.pinPoint) return;
    const { THREE, camera } = host; let sx = 0, sy = 0;
    const down = e => { sx = e.clientX; sy = e.clientY; };
    const up = e => {
      if (Math.hypot(e.clientX - sx, e.clientY - sy) > 5) return;
      const r = dom.getBoundingClientRect(); let best = null, bd = 36;
      for (const ep of endpoints()) {
        const p = host.pinPoint(ep.key, ep.pin); if (!p) continue;
        const q = p.clone().project(camera); if (q.z > 1) continue;
        const px = (q.x * .5 + .5) * r.width + r.left, py = (-q.y * .5 + .5) * r.height + r.top, d = Math.hypot(px - e.clientX, py - e.clientY);
        if (d < bd) { bd = d; best = ep; }
      }
      if (!best) return;
      if (M.next === 'black') { M.black = best.id; M.next = 'red'; } else { M.red = best.id; M.next = 'black'; }
      syncMeter(); markers();
    };
    dom.addEventListener('pointerdown', down, true); dom.addEventListener('pointerup', up, true); dom.style.cursor = 'crosshair'; M.pick = { down, up };
  }
  function markers() {
    const { THREE, scene } = host;
    for (const m of M.markers) scene.remove(m); M.markers = [];
    for (const [id, col] of [[M.red, 0xff2d2d], [M.black, 0x20242b]]) {
      if (!id || !host.pinPoint) continue; const [k, p] = id.split('|'), pt = host.pinPoint(k, p); if (!pt) continue;
      const m = new THREE.Mesh(new THREE.SphereGeometry(1.5, 14, 10), new THREE.MeshBasicMaterial({ color: col, depthTest: false, transparent: true, opacity: .92 }));
      m.position.copy(pt); m.renderOrder = 30; scene.add(m); M.markers.push(m);
      const ring = new THREE.Mesh(new THREE.SphereGeometry(1.9, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, depthTest: false, transparent: true, opacity: .35, wireframe: true })); ring.position.copy(pt); ring.renderOrder = 29; scene.add(ring); M.markers.push(ring);
    }
  }

  // ---------------------------------------------------------------- oscilloscope
  const S = { ch: [null, null], tdiv: 1e-3, vdiv: 1, trigCh: 0, edge: 'rise', level: null, mode: 'auto', run: true, frozen: 0, lastTrig: null };
  function scopeWindow(trace) {
    const win = S.tdiv * 10, now = S.run ? nowS() : S.frozen, thr = S.level ?? vcc() / 2;
    let t0 = now - win, trig = null;
    if (trace) {
      const T = trace.t, V = trace.v; let k = upper(T, now * hz()) - 1;
      for (; k > 0; k--) {
        const s = T[k] / hz(); if (now - s > Math.max(win * 6, 0.5)) break;
        const a = Math.max(V[k - 1], 0), b = Math.max(V[k], 0), ok = S.edge === 'rise' ? a < thr && b >= thr : a >= thr && b < thr;
        if (ok && s + win * 0.8 <= now) { trig = s; break; }
      }
    }
    if (trig != null) { S.lastTrig = trig; t0 = trig - win * 0.2; } else if (S.mode === 'normal' && S.lastTrig != null) t0 = S.lastTrig - win * 0.2;
    return { t0, win, now, trig, thr };
  }
  function drawScope(cv, readEl) {
    const { g, w, h: H } = fit(cv, 300), T = theme(), c0 = S.ch[0] && byId(S.ch[0]), c1 = S.ch[1] && byId(S.ch[1]);
    g.fillStyle = '#07080a'; g.fillRect(0, 0, w, H);
    const L = 8, R = 8, Tp = 10, B = 22, pw = w - L - R, ph = H - Tp - B, trSrc = [c0, c1][S.trigCh] || c0 || c1;
    const win = scopeWindow(trSrc ? trSrc.get() : null);
    g.strokeStyle = '#1b2029'; g.lineWidth = 1;
    for (let i = 0; i <= 10; i++) { const x = Math.round(L + pw * i / 10) + .5; g.beginPath(); g.moveTo(x, Tp); g.lineTo(x, Tp + ph); g.stroke(); }
    for (let j = 0; j <= 8; j++) { const y = Math.round(Tp + ph * j / 8) + .5; g.beginPath(); g.moveTo(L, y); g.lineTo(L + pw, y); g.stroke(); }
    g.strokeStyle = '#2a313c'; g.beginPath(); g.moveTo(L, Tp + ph / 2 + .5); g.lineTo(L + pw, Tp + ph / 2 + .5); g.moveTo(L + pw / 2 + .5, Tp); g.lineTo(L + pw / 2 + .5, Tp + ph); g.stroke();
    g.font = '11px ui-monospace,Consolas,monospace'; g.fillStyle = T.dim; g.textBaseline = 'alphabetic';
    g.fillText(`${D.fmtTime(S.tdiv)}/div   ${S.vdiv} V/div   ground at bottom   trigger ${S.edge} @ ${(S.level ?? vcc() / 2).toFixed(1)} V ${win.trig == null ? '(no trigger: free run)' : ''}`, L + 2, H - 6);
    const Y = v => Tp + ph - (v / (S.vdiv * 8)) * ph, X = t => L + (t - win.t0) / win.win * pw;
    // trigger level marker
    g.strokeStyle = '#ffffff44'; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(L, Y(win.thr)); g.lineTo(L + pw, Y(win.thr)); g.stroke(); g.setLineDash([]);
    const out = [];
    [c0, c1].forEach((c, i) => {
      if (!c) return; const tr = c.get(), col = ['#ffd24a', '#4cc9f0'][i], s0 = win.t0 * hz(), s1 = (win.t0 + win.win) * hz();
      let k = upper(tr.t, s0) - 1, cur = k >= 0 ? Math.max(tr.v[k], 0) : 0;
      g.strokeStyle = col; g.lineWidth = 1.6; g.beginPath(); g.moveTo(L, Y(cur));
      for (k = k + 1; k < tr.t.length && tr.t[k] <= s1; k++) { const px = X(tr.t[k] / hz()), nv = Math.max(tr.v[k], 0); g.lineTo(px, Y(cur)); g.lineTo(px, Y(nv)); cur = nv; }
      g.lineTo(L + pw, Y(cur)); g.stroke(); g.lineWidth = 1;
      const m = D.measure(tr, hz(), vcc(), win.now, Math.max(win.win, 0.25));
      out.push({ name: `CH${i + 1} ${c.label}`, col, m });
    });
    readEl.replaceChildren(...out.map(o => h('div', { class: 'read' }, h('span', { style: `color:${o.col}` }, o.name),
      h('span', {}, 'freq ', h('b', {}, D.fmtFreq(o.m.freq))), h('span', {}, 'period ', h('b', {}, o.m.period != null ? D.fmtTime(o.m.period) : '--')),
      h('span', {}, 'duty ', h('b', {}, o.m.duty != null ? (o.m.duty * 100).toFixed(1) + ' %' : '--')),
      h('span', {}, 'Vmax ', h('b', {}, o.m.vmax != null ? o.m.vmax.toFixed(2) + ' V' : '--')), h('span', {}, 'Vmin ', h('b', {}, o.m.vmin != null ? o.m.vmin.toFixed(2) + ' V' : '--')),
      h('span', {}, 'Vavg ', h('b', {}, o.m.vavg != null ? o.m.vavg.toFixed(2) + ' V' : '--')))));
    scopeReadings = out.map(o => ({ name: o.name, ...o.m }));
  }
  let scopeReadings = [];

  // ---------------------------------------------------------------- UI
  let root = null, lastDraw = 0, syncMeter = () => {}, redraw = () => {};
  function chanSelect(label, cur, onchange, { none = false, filter = c => true } = {}) {
    const sel = h('select', { 'aria-label': label });
    const fill = () => {
      sel.replaceChildren(); if (none) sel.append(h('option', { value: '' }, '(none)'));
      const groups = new Map(); for (const c of catalogue().all.filter(filter)) { if (!groups.has(c.group)) groups.set(c.group, h('optgroup', { label: c.group })); groups.get(c.group).append(h('option', { value: c.id }, c.label)); }
      sel.append(...groups.values()); sel.value = cur() || '';
    };
    fill(); sel.onchange = () => onchange(sel.value || null); sel.refill = fill; return sel;
  }
  function mount(el) {
    root = h('details', { class: 'instr' }, h('summary', {}, 'Instruments: logic analyzer, multimeter, oscilloscope'));
    el.append(root);
    const tabs = h('div', { class: 'itabs' }), panes = {};
    const tabDefs = [['la', 'Logic analyzer'], ['dmm', 'Multimeter'], ['osc', 'Oscilloscope']];
    const show = id => { for (const [k] of tabDefs) { panes[k].hidden = k !== id; tabBtn[k].setAttribute('aria-pressed', String(k === id)); } root.dataset.tab = id; redraw(); };
    const tabBtn = {};
    for (const [k, t] of tabDefs) { tabBtn[k] = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => show(k) }, t); tabs.append(tabBtn[k]); }
    root.append(tabs);

    // ---- logic analyzer pane
    const laCv = h('canvas', { 'aria-label': 'Logic analyzer waveforms', role: 'img' }), laRead = h('div', { class: 'irow' }), laDec = h('pre', { class: 'dec', 'aria-live': 'off' });
    const chipBox = h('div', { class: 'irow' }), decBox = h('div', { class: 'irow' });
    const addSel = h('select', { 'aria-label': 'Add a channel' });
    const refillAdd = () => { addSel.replaceChildren(h('option', { value: '' }, '+ add channel'));
      const gs = new Map(); for (const c of catalogue().all) { if (!gs.has(c.group)) gs.set(c.group, h('optgroup', { label: c.group })); gs.get(c.group).append(h('option', { value: c.id }, c.label)); } addSel.append(...gs.values()); };
    addSel.onchange = () => { if (addSel.value && LA.sel.length < 8 && !LA.sel.includes(addSel.value)) { LA.sel.push(addSel.value); laTrace(addSel.value); renderChips(); } addSel.value = ''; };
    const renderChips = () => {
      chipBox.replaceChildren(addSel, ...LA.sel.map((id, i) => { const c = byId(id); return h('span', { class: 'chip' }, h('i', { style: `background:${COLORS[i % COLORS.length]}` }), c ? c.label : id, h('button', { type: 'button', 'aria-label': 'Remove ' + (c ? c.label : id), onclick: () => { LA.sel.splice(i, 1); renderChips(); } }, 'x')); }));
      renderDec();
    };
    const sp = [['Auto', 'auto'], ...D.BAUDS.map(b => [b + ' baud', b])];
    function renderDec() {
      const d = LA.dec, mk = (label, cur, set, none) => h('label', {}, label, chanSelect(label, cur, v => { set(v); LA.cache.key = ''; }, { none, filter: c => LA.sel.includes(c.id) || c.id === cur() }));
      const typeSel = h('select', { 'aria-label': 'Decoder' }, ...[['none', 'No decoder'], ['uart', 'UART'], ['i2c', 'I2C'], ['spi', 'SPI']].map(([v, t]) => h('option', { value: v }, t))); typeSel.value = d.type;
      typeSel.onchange = () => { d.type = typeSel.value; LA.cache.key = ''; renderDec(); };
      const kids = [typeSel];
      if (d.type === 'uart') { const b = h('select', { 'aria-label': 'Baud rate' }, ...sp.map(([t, v]) => h('option', { value: v }, t))); b.value = d.uart.baud; b.onchange = () => { d.uart.baud = b.value; LA.cache.key = ''; };
        kids.push(mk('line', () => d.uart.line, v => { d.uart.line = v; }, false), b); }
      if (d.type === 'i2c') kids.push(mk('SDA', () => d.i2c.sda, v => { d.i2c.sda = v; }, false), mk('SCL', () => d.i2c.scl, v => { d.i2c.scl = v; }, false));
      if (d.type === 'spi') {
        const mode = h('select', { 'aria-label': 'SPI mode' }, ...[0, 1, 2, 3].map(m => h('option', { value: m }, 'mode ' + m))); mode.value = d.spi.mode; mode.onchange = () => { d.spi.mode = +mode.value; LA.cache.key = ''; };
        const ord = h('select', { 'aria-label': 'Bit order' }, h('option', { value: 'msb' }, 'MSB first'), h('option', { value: 'lsb' }, 'LSB first')); ord.value = d.spi.lsb ? 'lsb' : 'msb'; ord.onchange = () => { d.spi.lsb = ord.value === 'lsb'; LA.cache.key = ''; };
        kids.push(mk('CLK', () => d.spi.clk, v => { d.spi.clk = v; }, false), mk('MOSI', () => d.spi.mosi, v => { d.spi.mosi = v; }, true), mk('MISO', () => d.spi.miso, v => { d.spi.miso = v; }, true), mk('CS (active low)', () => d.spi.cs, v => { d.spi.cs = v; }, true), mode, ord);
      }
      decBox.replaceChildren(...kids);
    }
    const syncPause = () => { pauseBtn.setAttribute('aria-pressed', String(!LA.live)); pauseBtn.textContent = LA.live ? 'Pause view' : 'Resume live'; };
    const pauseBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { LA.live = !LA.live; if (!LA.live) LA.end = nowS(); pauseBtn.setAttribute('aria-pressed', String(!LA.live)); pauseBtn.textContent = LA.live ? 'Pause view' : 'Resume live'; } }, 'Pause view');
    const zoom = f => () => { const c = LA.hover ?? (LA.live ? nowS() : LA.end) - LA.span / 2; const t1 = LA.live ? nowS() : LA.end; const frac = (c - (t1 - LA.span)) / LA.span; LA.span = Math.max(2e-6, Math.min(30, LA.span * f)); if (!LA.live) LA.end = c + (1 - frac) * LA.span; };
    const laBtns = h('div', { class: 'irow' }, pauseBtn, h('button', { type: 'button', onclick: zoom(0.5) }, 'Zoom in'), h('button', { type: 'button', onclick: zoom(2) }, 'Zoom out'),
      h('button', { type: 'button', onclick: () => { autoPick(); renderChips(); syncPause(); } }, 'Auto-pick'), h('button', { type: 'button', onclick: () => { frameBurst(); syncPause(); } }, 'Last burst'), h('button', { type: 'button', onclick: () => { LA.cur = { a: null, b: null }; } }, 'Clear cursors'),
      h('button', { type: 'button', onclick: () => download('sim-capture.vcd', exportVcd()) }, 'Export VCD'));
    panes.la = h('div', { class: 'ipane' }, chipBox, decBox, laBtns, laCv, laRead, laDec,
      h('p', { class: 'note' }, 'Pins are recorded from the emulator\'s own pin changes, stamped to the CPU cycle (about 62 ns on AVR, 1 ns on RP2040). Hardware UART and I2C bytes do not toggle a pin in the emulator, so those lines are rebuilt from the bytes at the bus clock and marked "rebuilt"; the emulator completes an I2C byte instantly, so a rebuilt burst can run later than the simulated clock. Levels are idealised: no noise, ringing or rise time. Click the waveform to place cursor A, click again for B, drag to scroll back.'));
    // pointer: click cursors, drag pans
    let drag = null;
    const tAt = e => { const r = laCv.getBoundingClientRect(), px = e.clientX - r.left; return LA._t0 + (px - GUT) / (LA._w - GUT - 8) * LA.span; };
    laCv.onpointerdown = e => { drag = { x: e.clientX, end: LA.live ? nowS() : LA.end, moved: false, id: e.pointerId }; laCv.setPointerCapture?.(e.pointerId); };
    laCv.onpointermove = e => {
      if (drag) { const dx = e.clientX - drag.x; if (Math.abs(dx) > 4) { drag.moved = true; if (LA.live) { LA.live = false; pauseBtn.setAttribute('aria-pressed', 'true'); pauseBtn.textContent = 'Resume live'; } LA.end = drag.end - dx / (LA._w - GUT - 8) * LA.span; } }
      else LA.hover = tAt(e);
    };
    laCv.onpointerup = e => { if (drag && !drag.moved) { const t = tAt(e); if (LA.cur.a == null || (LA.cur.a != null && LA.cur.b != null)) LA.cur = { a: t, b: null }; else LA.cur.b = t; } drag = null; };
    laCv.onpointerleave = () => { LA.hover = null; };
    laCv.onwheel = e => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.4 : 1 / 1.4)(); };

    // ---- multimeter pane
    const eps = () => endpoints();
    const optsFor = () => eps().map(e => h('option', { value: e.id }, e.label));
    const redSel = h('select', { 'aria-label': 'Red probe' }), blkSel = h('select', { 'aria-label': 'Black probe' }), lnkSel = h('select', { 'aria-label': 'Resistor to measure through' });
    const lcd = h('div', { class: 'lcd', 'aria-live': 'polite' }), lcdSub = h('small');
    lcd.append(h('span', { class: 'v' }, '-- V'), lcdSub);
    const modeV = h('button', { type: 'button', 'aria-pressed': 'true', onclick: () => { M.mode = 'V'; syncMeter(); } }, 'DC volts'), modeA = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { M.mode = 'A'; syncMeter(); } }, 'Current through a resistor');
    const pickBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { const on = pickBtn.getAttribute('aria-pressed') !== 'true'; pickBtn.setAttribute('aria-pressed', String(on)); M.next = 'red'; enablePick(on); pickBtn.textContent = on ? 'Picking: click red, then black, in 3D' : 'Pick points in 3D'; } }, 'Pick points in 3D');
    const fillMeter = () => { redSel.replaceChildren(h('option', { value: '' }, '(choose)'), ...optsFor()); blkSel.replaceChildren(h('option', { value: '' }, '(choose)'), ...optsFor());
      lnkSel.replaceChildren(...resistorLinks().map((l, i) => h('option', { value: i }, linkLabel(l))));
      if (!M.black) { const g = eps().find(e => e.key === boardKey && /^GND/i.test(e.pin)); if (g) M.black = g.id; }
      redSel.value = M.red || ''; blkSel.value = M.black || ''; lnkSel.value = M.link; };
    redSel.onchange = () => { M.red = redSel.value || null; syncMeter(); markers(); }; blkSel.onchange = () => { M.black = blkSel.value || null; syncMeter(); markers(); }; lnkSel.onchange = () => { M.link = +lnkSel.value; };
    syncMeter = () => { modeV.setAttribute('aria-pressed', String(M.mode === 'V')); modeA.setAttribute('aria-pressed', String(M.mode === 'A')); redSel.value = M.red || ''; blkSel.value = M.black || ''; vRow.hidden = M.mode !== 'V'; aRow.hidden = M.mode !== 'A'; };
    const vRow = h('div', { class: 'irow' }, h('label', {}, 'red +', redSel), h('label', {}, 'black -', blkSel), pickBtn), aRow = h('div', { class: 'irow' }, h('label', {}, 'through', lnkSel));
    panes.dmm = h('div', { class: 'ipane' }, h('div', { class: 'irow' }, modeV, modeA), vRow, aRow, h('div', { class: 'dmm' }, lcd),
      h('p', { class: 'note' }, 'Idealised: voltages are the simulator\'s own net voltages (average in DC mode), an LED anode shows its forward drop, and the meter itself draws no current. Current is only shown where the simulator models it: through a resistor that feeds a simulated LED, or between two driven ends.'));

    // ---- oscilloscope pane
    const oscCv = h('canvas', { 'aria-label': 'Oscilloscope trace', role: 'img' }), oscRead = h('div');
    const c1 = chanSelect('Channel 1', () => S.ch[0], v => { S.ch[0] = v; v && byId(v).get(); }, { none: true }), c2 = chanSelect('Channel 2', () => S.ch[1], v => { S.ch[1] = v; v && byId(v).get(); }, { none: true });
    const tdiv = h('select', { 'aria-label': 'Time per division' }, ...NICE.map(v => h('option', { value: v }, D.fmtTime(v) + '/div'))); tdiv.value = S.tdiv; tdiv.onchange = () => { S.tdiv = +tdiv.value; };
    const vdiv = h('select', { 'aria-label': 'Volts per division' }, ...[0.1, 0.2, 0.5, 1, 2].map(v => h('option', { value: v }, v + ' V/div'))); vdiv.value = S.vdiv; vdiv.onchange = () => { S.vdiv = +vdiv.value; };
    const trSel = h('select', { 'aria-label': 'Trigger source' }, h('option', { value: 0 }, 'trigger CH1'), h('option', { value: 1 }, 'trigger CH2')); trSel.onchange = () => { S.trigCh = +trSel.value; };
    const edge = h('select', { 'aria-label': 'Trigger edge' }, h('option', { value: 'rise' }, 'rising'), h('option', { value: 'fall' }, 'falling')); edge.onchange = () => { S.edge = edge.value; };
    const lvl = h('input', { type: 'range', min: 0, max: 5, step: 0.1, value: 2.5, 'aria-label': 'Trigger level' }); lvl.oninput = () => { S.level = +lvl.value; };
    const tmode = h('select', { 'aria-label': 'Trigger mode' }, h('option', { value: 'auto' }, 'auto'), h('option', { value: 'normal' }, 'normal')); tmode.onchange = () => { S.mode = tmode.value; };
    const runBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => { S.run = !S.run; if (!S.run) S.frozen = nowS(); runBtn.setAttribute('aria-pressed', String(!S.run)); runBtn.textContent = S.run ? 'Stop' : 'Run'; } }, 'Stop');
    panes.osc = h('div', { class: 'ipane' }, h('div', { class: 'irow' }, h('label', {}, 'CH1', c1), h('label', {}, 'CH2', c2), tdiv, vdiv, runBtn),
      h('div', { class: 'irow' }, trSel, edge, tmode, h('label', {}, 'level', lvl)), oscCv, oscRead,
      h('p', { class: 'note' }, 'Pins show the emulator\'s ideal levels (PWM edges are exact to the CPU cycle). Frequency, period and duty come from the last full cycles on screen (or 0.25 s). There is no analog bandwidth, noise or ringing.'));
    for (const k of Object.keys(panes)) root.append(panes[k]);
    refillAdd(); fillMeter();
    const dmmTick = () => { const r = meterReading(); lcd.firstChild.textContent = r.text; lcdSub.textContent = r.sub || ''; };
    redraw = () => {
      const tab = root.dataset.tab; if (!root.open) return;
      if (tab === 'la') { drawLA(laCv); laRead.replaceChildren(laReadout()); const ev = decode(); const txt = decodedText(ev); if (laDec.textContent !== txt) { const bottom = laDec.scrollTop + laDec.clientHeight >= laDec.scrollHeight - 8; laDec.textContent = txt; if (bottom) laDec.scrollTop = laDec.scrollHeight; } }
      else if (tab === 'osc') drawScope(oscCv, oscRead);
      else if (tab === 'dmm') dmmTick();
    };
    root.addEventListener('toggle', () => { if (root.open && !root.dataset.opened) { root.dataset.opened = '1'; autoPick(); refillAdd(); renderChips(); syncPause(); const ids = catalogue().nets.filter(n => n.board && !n.rail); if (!S.ch[0]) { S.ch[0] = (LA.sel.find(i => byId(i)?.board) || ids[0]?.id) ?? null; S.ch[0] && byId(S.ch[0]).get(); c1.refill(); } } redraw(); });
    api.refreshUi = () => { renderChips(); syncPause(); syncMeter(); }; show('la'); renderChips(); syncMeter();
    (function loop(t) { if (root.isConnected) { if (root.open && t - lastDraw > 45 && root.getBoundingClientRect().bottom > 0) { lastDraw = t; try { redraw(); } catch (e) { console.error(e); } } requestAnimationFrame(loop); } })(0);
    sim.listeners.push(t => { if (t === 'reset') { catCache = null; LA.cache = { key: '', res: null, at: 0 }; } });
  }

  const api = {
    mount, catalogue, setChannels: ids => { setChannels(ids); api.refreshUi && api.refreshUi(); }, autoPick, autoDecoder, decode, edgesOf, exportVcd, laState: LA, meter: M, meterReading, resistorLinks, scope: S,
    get scopeReadings() { return scopeReadings; }, syn: () => syn, pinVolts, linkCurrent, endpoints,
    frameBurst,
    setDecoder(type, cfg = {}) { LA.dec.type = type; Object.assign(LA.dec[type] || {}, cfg); LA.cache = { key: '', res: null, at: 0 }; api.refreshUi && api.refreshUi(); },
    view(spanS, endS) { LA.span = spanS; if (endS != null) { LA.live = false; LA.end = endS; } else LA.live = true; api.refreshUi && api.refreshUi(); },
  };
  return { mount, api };
}
