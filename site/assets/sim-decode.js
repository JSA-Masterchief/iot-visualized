// Pure helpers for the simulator's instruments (no DOM, no emulator): turn recorded pin histories into logic levels, decode UART / I2C / SPI,
// rebuild the waveforms of hardware peripherals that the emulator does not toggle on a pin, measure frequency and duty, write VCD.
// Everything here works on "edge lists":  { t: seconds[], l: levels[] }  with level 0 = low, 1 = high, 2 = floating (reads as high for decoding).
// tests/test_sim_decode_js.py runs this file under Node.

export const BAUDS = [300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 28800, 31250, 38400, 57600, 115200, 230400, 250000, 460800, 500000, 921600, 1000000];

// A sim trace ({ t: cycles[], v: volts[] }, v = -1 while nothing drives the net) -> edge list in seconds. Unchanged logic levels are merged.
export function toEdges(tr, hz, vcc, upTo = Infinity) {
  const t = [], l = [];
  for (let i = 0; i < tr.t.length; i++) {
    const s = tr.t[i] / hz; if (s > upTo) break;
    const lv = tr.v[i] < 0 ? 2 : tr.v[i] >= vcc * 0.5 ? 1 : 0;
    if (l.length && l[l.length - 1] === lv) continue;
    t.push(s); l.push(lv);
  }
  return { t, l };
}
// level at time s (before the first edge: the first recorded level)
export function levelAt(e, s) {
  if (!e.t.length) return 2;
  let lo = 0, hi = e.t.length - 1;
  if (s < e.t[0]) return e.l[0];
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (e.t[m] <= s) lo = m; else hi = m - 1; }
  return e.l[lo];
}
const hi = l => l !== 0;

// ---------------------------------------------------------------- UART (8N1 by default; LSB first; idle high)
export function detectBaud(e) {
  let m = Infinity;
  for (let i = 2; i < e.t.length; i++) m = Math.min(m, e.t[i] - e.t[i - 1]);   // the first interval only says when recording began
  if (!isFinite(m) || m <= 0) return null;
  const raw = 1 / m; let best = null;
  for (const b of BAUDS) if (!best || Math.abs(Math.log(b / raw)) < Math.abs(Math.log(best / raw))) best = b;
  return best;
}
export function decodeUart(e, baud, o = {}) {
  const bits = o.bits || 8, parity = o.parity || 'none', out = [], tb = 1 / baud;
  let i = 0;
  const n = e.t.length;
  while (i < n) {
    // a falling edge from idle-high is a start bit
    if (e.l[i] !== 0 || (i > 0 && e.l[i - 1] === 0)) { i++; continue; }
    const t0 = e.t[i];
    if (levelAt(e, t0 + tb * 0.5) !== 0) { i++; continue; }          // a glitch, not a start bit
    let v = 0; const raw = [];
    for (let k = 0; k < bits; k++) { const b = hi(levelAt(e, t0 + (k + 1.5) * tb)) ? 1 : 0; raw.push(b); v |= b << k; }
    let at = bits + 1, perr = false;
    if (parity !== 'none') { const p = hi(levelAt(e, t0 + (at + 0.5) * tb)) ? 1 : 0, ones = raw.reduce((s, b) => s + b, 0) + p; perr = parity === 'even' ? ones % 2 !== 0 : ones % 2 !== 1; at++; }
    const stop = hi(levelAt(e, t0 + (at + 0.5) * tb));
    const t1 = t0 + (at + 1) * tb;
    out.push({ t0, t1, v, ok: stop && !perr, err: !stop ? 'framing' : perr ? 'parity' : null });
    // continue with the first edge after the stop bit's midpoint
    const next = t0 + (at + 0.5) * tb;
    while (i < n && e.t[i] <= next) i++;
  }
  return out;
}

// ---------------------------------------------------------------- I2C
// Returns { items: [{ kind: 'start'|'stop'|'addr'|'data', t0, t1, v, ack, rw?, addr? }], transactions: [{ t0, addr, rw, ack, bytes: [{ v, ack, t0, t1 }], stop }] }
export function decodeI2C(sda, scl) {
  const ev = [];
  for (let i = 0; i < sda.t.length; i++) ev.push({ t: sda.t[i], who: 'sda', l: sda.l[i] });
  for (let i = 0; i < scl.t.length; i++) ev.push({ t: scl.t[i], who: 'scl', l: scl.l[i] });
  ev.sort((a, b) => a.t - b.t || (a.who === 'scl' ? -1 : 1));          // at an equal time the clock edge counts first
  let d = 1, c = 1;
  const items = [], txs = [];
  let inFrame = false, bitN = 0, cur = 0, byteT0 = 0, tx = null, lastRise = 0, ackPending = null, firstByte = true;
  const finishAck = (t1) => { if (!ackPending) return; ackPending.t1 = t1; };
  for (const e of ev) {
    if (e.who === 'sda') {
      const nd = hi(e.l) ? 1 : 0;
      if (nd !== d && c) {                                             // SDA moved while SCL high
        if (!nd) {                                                     // START (or repeated START)
          finishAck(e.t); items.push({ kind: 'start', t0: e.t, t1: e.t, rep: inFrame });
          inFrame = true; bitN = 0; cur = 0; firstByte = true; ackPending = null;
          tx = { t0: e.t, addr: null, rw: null, ack: null, bytes: [], stop: false }; txs.push(tx);
        } else if (inFrame) {                                          // STOP
          finishAck(e.t); items.push({ kind: 'stop', t0: e.t, t1: e.t }); inFrame = false; bitN = 0; if (tx) tx.stop = true; tx = null; ackPending = null;
        }
      }
      d = nd;
    } else {
      const nc = hi(e.l) ? 1 : 0;
      if (nc && !c && inFrame) {                                       // SCL rising: the data bit is valid now
        if (bitN === 0) byteT0 = e.t;
        if (bitN < 8) { cur = (cur << 1) | d; bitN++; lastRise = e.t; }
        else {                                                         // 9th clock: ACK (SDA low) or NACK
          const ack = !d, b = { t0: byteT0, t1: e.t, v: cur, ack };
          if (firstByte) {
            const it = { kind: 'addr', t0: byteT0, t1: e.t, v: cur, ack, addr: cur >> 1, rw: cur & 1 ? 'R' : 'W' };
            items.push(it); if (tx) { tx.addr = it.addr; tx.rw = it.rw; tx.ack = ack; } firstByte = false; ackPending = it;
          } else { const it = { kind: 'data', ...b }; items.push(it); if (tx) tx.bytes.push(b); ackPending = it; }
          bitN = 0; cur = 0;
        }
      }
      if (!nc && c && ackPending) { ackPending.t1 = e.t; ackPending = null; }
      c = nc;
    }
  }
  return { items, transactions: txs };
}

// ---------------------------------------------------------------- SPI
// o: { cpol, cpha, msbFirst (true), bits (8), csActiveLow (true) }; cs / mosi / miso may be null. Returns [{ t0, t1, mosi, miso }]
export function decodeSpi({ clk, mosi, miso, cs }, o = {}) {
  const cpol = o.cpol | 0, cpha = o.cpha | 0, msb = o.msbFirst !== false, nb = o.bits || 8, csLow = o.csActiveLow !== false;
  const sampleOnRise = (cpol === 0) === (cpha === 0);                   // modes 0 and 3 sample the rising edge
  const out = []; let nbit = 0, mo = 0, mi = 0, t0 = 0, last = 0, gap = 0;
  const push = t => { out.push({ t0, t1: t, mosi: mosi ? mo : null, miso: miso ? mi : null }); nbit = 0; mo = 0; mi = 0; };
  const ev = [...clk.t.map((t, i) => ({ t, who: 'clk', l: clk.l[i] })), ...(cs ? cs.t.map((t, i) => ({ t, who: 'cs', l: cs.l[i] })) : [])].sort((a, b) => a.t - b.t);
  let clkL = clk.l.length ? (hi(clk.l[0]) ? 1 : 0) : cpol;
  let selected = true; if (cs) { const f = hi(levelAt(cs, -1)); selected = csLow ? !f : f; }
  for (const e of ev) {
    if (e.who === 'cs') { const sel = csLow ? !hi(e.l) : hi(e.l); if (sel && !selected) { nbit = 0; mo = 0; mi = 0; } selected = sel; continue; }
    const nl = hi(e.l) ? 1 : 0; if (nl === clkL) continue;
    clkL = nl;
    const isSample = sampleOnRise ? nl === 1 : nl === 0;
    if (!isSample || !selected) continue;
    if (!cs && nbit > 0 && gap > 0 && e.t - last > gap * 8) { nbit = 0; mo = 0; mi = 0; }   // a long pause: the previous word was cut short
    if (nbit === 0) t0 = e.t; else gap = e.t - last;
    last = e.t;
    const bm = mosi ? (hi(levelAt(mosi, e.t - 1e-12)) ? 1 : 0) : 0, bi = miso ? (hi(levelAt(miso, e.t - 1e-12)) ? 1 : 0) : 0;
    if (msb) { mo = (mo << 1) | bm; mi = (mi << 1) | bi; } else { mo |= bm << nbit; mi |= bi << nbit; }
    nbit++;
    if (nbit === nb) push(e.t);
  }
  return out;
}

// ---------------------------------------------------------------- waveforms of peripherals the emulator does not toggle on a pin
// A growing edge list in cycles (so it can sit next to the real traces): { t: cycles[], v: volts[] }
export class Wave {
  constructor(vcc) { this.t = []; this.v = []; this.vcc = vcc; this.set(0, vcc); }
  set(t, hiLevel) { const v = hiLevel ? this.vcc : 0; if (this.v.length && this.v[this.v.length - 1] === v) return; const lt = this.t.length ? this.t[this.t.length - 1] : -Infinity; this.t.push(Math.max(t, lt)); this.v.push(v); }
  clear() { this.t.length = 0; this.v.length = 0; this.set(0, 1); }
}
// UART TX line: frames laid back to back (a byte that arrives while the previous frame is still being "sent" waits for it)
export class UartWave {
  constructor(vcc, hz) { this.w = new Wave(vcc); this.hz = hz; this.end = 0; }
  byte(t, b, baud, bits = 8) {
    const tb = this.hz / baud, t0 = Math.max(t, this.end); this.w.set(t0, 0);
    for (let k = 0; k < bits; k++) this.w.set(t0 + (k + 1) * tb, (b >> k) & 1);
    this.w.set(t0 + (bits + 1) * tb, 1); this.end = t0 + (bits + 2) * tb;
  }
}
// I2C SDA + SCL: a transaction is laid out at the bus clock, each byte 9 clocks (8 data + ACK)
export class I2CWave {
  constructor(vcc, hz, sclHz = 100000) { this.sda = new Wave(vcc); this.scl = new Wave(vcc); this.hz = hz; this.setClock(sclHz); this.end = 0; this.low = false; }
  setClock(f) { this.T = this.hz / f; }
  at(t) { return Math.max(t, this.end); }
  start(t) {
    let c = this.at(t); const q = this.T / 4;
    if (this.low) { this.sda.set(c, 1); c += q; this.scl.set(c, 1); c += q; }         // repeated START: release both first
    this.sda.set(c, 0); c += q; this.scl.set(c, 0); c += q; this.low = true; this.end = c;
  }
  // value = 8 data bits, ackBit = level on the 9th clock (0 = ACK)
  byte(t, value, ackBit) {
    let c = this.at(t); const q = this.T / 4;
    for (let k = 7; k >= -1; k--) {
      this.sda.set(c, k >= 0 ? (value >> k) & 1 : ackBit); c += q; this.scl.set(c, 1); c += 2 * q; this.scl.set(c, 0); c += q;
    }
    this.end = c; this.low = true;
  }
  stop(t) {
    let c = this.at(t); const q = this.T / 4;
    this.sda.set(c, 0); c += q; this.scl.set(c, 1); c += q; this.sda.set(c, 1); c += q; this.low = false; this.end = c;
  }
}

// ---------------------------------------------------------------- measurements (scope readouts)
// tr: { t: cycles[], v: volts[] } ; looks at the last `spanS` seconds up to `nowS`. Returns { freq, period, duty, vmax, vmin, vavg, vpp, rise } (null where not measurable)
export function measure(tr, hz, vcc, nowS, spanS) {
  const r = { freq: null, period: null, duty: null, vmax: null, vmin: null, vavg: null, vpp: null, edges: 0 };
  const n = tr.t.length; if (!n) return r;
  const t0 = nowS - spanS, thr = vcc / 2;
  let vmax = -Infinity, vmin = Infinity, area = 0, tot = 0;
  const rises = [], falls = [];
  for (let i = 0; i < n; i++) {
    const s = tr.t[i] / hz, v = Math.max(tr.v[i], 0), e = i + 1 < n ? Math.min(tr.t[i + 1] / hz, nowS) : nowS;
    if (e < t0) continue;
    const a = Math.max(s, t0);
    if (e > a) { vmax = Math.max(vmax, v); vmin = Math.min(vmin, v); area += v * (e - a); tot += e - a; }
    else if (s >= t0 && s <= nowS) { vmax = Math.max(vmax, v); vmin = Math.min(vmin, v); }
    if (i > 0 && s >= t0 && s <= nowS) { const p = Math.max(tr.v[i - 1], 0); if (p < thr && v >= thr) rises.push(s); else if (p >= thr && v < thr) falls.push(s); }
  }
  if (isFinite(vmax)) { r.vmax = vmax; r.vmin = vmin; r.vpp = vmax - vmin; r.vavg = tot > 0 ? area / tot : vmax; }
  r.edges = rises.length + falls.length;
  if (rises.length >= 2) {
    const per = (rises[rises.length - 1] - rises[0]) / (rises.length - 1);
    r.period = per; r.freq = 1 / per;
    // duty: high time of each complete cycle (a rise followed by its fall before the next rise)
    let hs = 0, cnt = 0;
    for (let k = 0; k + 1 < rises.length; k++) { const f = falls.find(x => x > rises[k] && x < rises[k + 1]); if (f != null) { hs += f - rises[k]; cnt++; } }
    if (cnt) r.duty = hs / cnt / per;
  }
  return r;
}

// ---------------------------------------------------------------- VCD (IEEE 1364 value change dump)
// channels: [{ name, t: cycles[], v: volts[] }] ; v < 0 -> 'z'. Timescale 1 ns.
export function toVcd(channels, hz, vcc, meta = {}) {
  const idOf = i => { let s = '', n = i; do { s = String.fromCharCode(33 + (n % 94)) + s; n = Math.floor(n / 94) - 1; } while (n >= 0); return s; };
  const clean = s => String(s).replace(/[^A-Za-z0-9_.\[\]]+/g, '_').replace(/^_+|_+$/g, '') || 'ch';
  const used = new Set(), names = channels.map(c => { let b = clean(c.name), n = b, k = 2; while (used.has(n)) n = b + '_' + k++; used.add(n); return n; });
  const sym = v => v < 0 ? 'z' : v >= vcc * 0.5 ? '1' : '0';
  const ns = c => Math.round(c / hz * 1e9);
  const L = [];
  L.push('$date', '  ' + (meta.date || new Date().toISOString()), '$end');
  L.push('$version', '  ' + (meta.version || 'IoT Visualized in-browser simulator'), '$end');
  if (meta.comment) L.push('$comment', '  ' + meta.comment, '$end');
  L.push('$timescale 1 ns $end', '$scope module ' + clean(meta.module || 'sim') + ' $end');
  channels.forEach((c, i) => L.push(`$var wire 1 ${idOf(i)} ${names[i]} $end`));
  L.push('$upscope $end', '$enddefinitions $end');
  const evs = [];
  channels.forEach((c, i) => { let last = null; for (let k = 0; k < c.t.length; k++) { const s = sym(c.v[k]); if (s === last) continue; last = s; evs.push([ns(c.t[k]), i, s]); } });
  evs.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  L.push('#0', '$dumpvars'); channels.forEach((c, i) => L.push('x' + idOf(i))); L.push('$end');
  let cur = -1;
  for (const [t, i, s] of evs) {
    if (t !== cur) { if (t > 0 || cur >= 0) L.push('#' + t); else L.push('#0'); cur = t; }
    L.push(s + idOf(i));
  }
  return L.join('\n') + '\n';
}

// ---------------------------------------------------------------- text helpers
export const hex = (v, n = 2) => '0x' + v.toString(16).toUpperCase().padStart(n, '0');
export function fmtTime(s) {
  const a = Math.abs(s);
  if (a === 0) return '0 s'; if (a < 1e-6) return (s * 1e9).toFixed(0) + ' ns'; if (a < 1e-3) return +(s * 1e6).toFixed(2) + ' us';
  if (a < 1) return +(s * 1e3).toFixed(3) + ' ms'; return +s.toFixed(4) + ' s';
}
export function fmtFreq(f) { if (f == null) return '--'; if (f >= 1e6) return (f / 1e6).toFixed(3) + ' MHz'; if (f >= 1e3) return (f / 1e3).toFixed(2) + ' kHz'; return f.toFixed(1) + ' Hz'; }
