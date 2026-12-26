// ESP32 (classic, Xtensa LX6) for the in-browser simulator: the project's real compiled Arduino firmware runs on esp32sim
// (github.com/mikroverk/esp32sim, MIT, compiled to WebAssembly, vendor/esp32sim/) inside a Web Worker (esp32-worker.js).
// sim.js picks this class when firmware.mcu === 'esp32'; everything else (the nets, LEDs, buttons, pots, servo, sim3d.js,
// sim-ui.js) is the same code the AVR and RP2040 builds use. This file is only the MCU side of the interface that AvrMcu / RpMcu
// implement in sim.js: handle(), state(), setInput(), setAnalog(), cycles(), after(), run(), serialRx(), i2cPins.
//
// How the pins are read (the emulator has no "pin direction" output, only levels and edges):
//   * outputs: the emulator's GPIO trace ({t:'gpio_trace'}) streams every edge [emulated ns, gpio, level]. PWM (LEDC) shows up as
//     fast edges, so LED brightness is the time-weighted average of those edges (exactly what the AVR Avg class does) and servo pulse
//     widths are measured from the same edges. Which pins are outputs comes from build_sim.py (it reads pinMode / ledcAttach /
//     Servo.attach ... in the sketch) and is published in site/sim/index.json as entry.pins {gpio: 'out'|'in'|'pullup'|'pulldown'}.
//   * inputs: {t:'btn', pin, v} drives a pad low (v=1) or lets it float to its pull-up (v=0); ADC voltages go in through the
//     emulator's script channel ("0 adc <gpio> <volts>", loaded while it runs).
// Time: this MCU's "cycles" are emulated nanoseconds (hz = 1e9) taken from the edge timestamps and the 20 ms stat messages.
const WASM_URL = new URL('./vendor/esp32sim/esp32sim.wasm', import.meta.url);
const romUrl = f => new URL('./vendor/esp32sim/' + f, import.meta.url);
// per chip: esp32sim board name, mask ROM, flash MB, which GPIOs are ADC pads, console messages' source (see build_sim.py CHIPS for the fqbns)
const CHIPS = {
  esp32:   { board: 'wroom32', rom: 'esp32_rev300_rom.elf', flash: 4, adc: [36, 37, 38, 39, 32, 33, 34, 35, 0, 2, 4, 12, 13, 14, 15, 25, 26, 27] },
  esp32s3: { board: 'none', rom: 'esp32s3_rev0_rom.elf', flash: 8, adc: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20] },
  esp32c3: { board: 'esp32c3', rom: 'esp32c3_rev3_rom.elf', flash: 4, adc: [0, 1, 2, 3, 4, 5] },
  esp32c6: { board: 'esp32c6', rom: 'esp32c6_rev0_rom.elf', flash: 4, adc: [0, 1, 2, 3, 4, 5, 6] },
};
const WORKER_URL = new URL('./esp32-worker.js', import.meta.url);


// ---- one shared worker + wasm for the page ------------------------------------------------------------------------------
let shared = null, current = null; const waiting = {};
function getWorker() {
  if (shared) return shared;
  shared = (async () => {
    const worker = new Worker(WORKER_URL, { type: 'module' });
    worker.onmessage = ev => {
      const m = ev.data;
      for (const k of ['ready', 'created', 'loaded', 'started']) if (m[k] !== undefined && waiting[k]) { const r = waiting[k]; waiting[k] = null; r(m); return; }
      if (current) current.onWorker(m);
    };
    const bytes = await (await fetch(WASM_URL)).arrayBuffer();
    const ready = reply('ready'); worker.postMessage({ op: 'init', wasm: bytes }); await ready;
    return worker;
  })();
  return shared;
}
const reply = k => new Promise(r => { waiting[k] = r; });

const fetchBuf = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.arrayBuffer(); };

// everything the page needs before the MCU object exists: images, pin table, pin modes
export async function loadEsp32(o) {
  const url = new URL(o.firmware.url, location.href), name = url.pathname.split('/').pop();
  const apiUrl = new URL('../api/parts/' + o.boardId + '.json', url);
  const index = await fetch(new URL('index.json', url)).then(r => r.json()).catch(() => ({}));
  const entry = Object.values(index).find(e => e && e.file === name) || {}, chip = CHIPS[entry.chip || 'esp32'];
  const [app, boot, ptable, rom, part] = await Promise.all([
    fetchBuf(url), fetchBuf(new URL(entry.boot || 'esp32-bootloader.bin', url)), fetchBuf(new URL(entry.ptable || 'esp32-partitions.bin', url)), fetchBuf(romUrl(chip.rom)),
    fetch(apiUrl).then(r => r.json()).then(j => j.part),
  ]);
  // GPIO number of a board pin: the data's `gpio`, else its silk name (IO4 / GPIO4), else the XIAO ESP32-S3's D-labels (Seeed's pinout)
  const XIAO_S3 = { D0: 1, D1: 2, D2: 3, D3: 4, D4: 5, D5: 6, D6: 43, D7: 44, D8: 7, D9: 8, D10: 9 };
  const gpioOf = new Map(), names = new Map();
  for (const p of part.pins) {
    names.set(p.id, p.name);
    const m = /^(?:GPIO|IO)(\d+)$/.exec(p.name), g = p.gpio != null ? p.gpio : m ? +m[1] : o.boardId === 'seeed-xiao-esp32s3' ? XIAO_S3[p.name] : undefined;
    if (g != null) gpioOf.set(p.id, g);
  }
  return { app, boot, ptable, rom, gpioOf, names, chip, adc: new Set(chip.adc), modes: entry.pins || {}, touch: entry.touch || [] };
}

// time-weighted average of a pin level (what a PWM'd LED shows); same maths as the Avg class in sim.js
class EspAvg {
  constructor(sim, v = 0) { this.sim = sim; this.v = v; this.t = sim.cycles(); this.cur = 0; this.curT = 0; this.prev = 0; this.prevT = 0; this.out = v; sim.avgs.add(this); }
  set(v) { if (this.fixed != null) return; const t = this.sim.cycles(); this.cur += this.v * (t - this.t); this.curT += t - this.t; this.t = t; this.v = v; }
  snap(window) {
    if (this.fixed != null) { this.out = this.fixed; return; }       // a fast PWM pin nobody listens to edge by edge: its duty is the average
    const t = this.sim.cycles(); this.cur += this.v * (t - this.t); this.curT += t - this.t; this.t = t;
    const span = this.prevT + this.curT; this.out = span > 0 ? (this.prev + this.cur) / span : this.v;
    if (this.curT >= window) { this.prev = this.cur; this.prevT = this.curT; this.cur = 0; this.curT = 0; }
  }
}

export class Esp32Mcu {
  constructor(sim, fw) {
    this.sim = sim; this.fw = fw; this.hz = 1e9; this.vcc = 3.3; this.kind = 'esp32';
    // I2C: the firmware's Wire calls are answered by the page (sim_i2c_shim.cpp); the bus the parts attach to is the pair of board pins
    // that the project's SDA / SCL wires end on
    this.i2c = { sim, devs: new Map(), hzScl: () => 100000 }; this.i2cKnown = new Set(); this.i2cPins = [];
    const ends = { SDA: [], SDI: [], SCL: [], SCK: [] }, bk = sim.o.boardKey;
    for (const w of sim.o.wires) for (const [x, y] of [[w.a, w.b], [w.b, w.a]]) if (y[0] === bk && x[0] !== bk && ends[x[1]]) ends[x[1]].push(y[1]);
    if (ends.SDA.length + ends.SDI.length) this.i2cPins.push({ sda: [...ends.SDA, ...ends.SDI], scl: [...ends.SCL, ...ends.SCK], bus: this.i2c });
    // touch pads (touchRead): the board itself has them, so the page gets one 'Touched' toggle per pad the sketch reads
    this.touch = {};
    for (const g of fw.touch || []) {
      const key = '@touch' + g;
      sim.parts.set(key, { id: 'Touch pad GPIO' + g, key, state: { on: false }, interact: null, snap() {},
        controls: [{ id: 'on', label: 'Touched', kind: 'toggle', value: false, set: v => this.setTouch(g, v) }] });
    }
    this.handles = new Map(); this.byGpio = new Map(); this.pinCb = null;
    this.nowNs = 0; this.events = []; this.level = {}; this.sent = {}; this.adcWant = {}; this.adcSent = {}; this.adcTimer = 0;
    this.rxSrc = 'uart0'; this.pwm = {}; this.frame = null; this.seq = 0; this.booted = false; this.entered = false; this.rom = ''; this.speed = 1; this.wantRun = true; this.dead = false;
    this.stats = { mips: 0, speed: 0, edges: 0, lostEdges: 0 }; this.error = null;
    // sim.frame() measures speed from the cycles it ran itself; here the worker runs the emulator, so report its own measure
    this.statHook = () => { if (!this.dead) sim.stats.speed = this.stats.speed; }; sim.onFrame.push(this.statHook);
    this.ready = this.boot().catch(e => { this.error = e; console.error('esp32 boot failed', e); });
  }
  async boot() {
    const w = await getWorker(); this.worker = w;
    if (this.dead) return;
    let r = reply('created'); w.postMessage({ op: 'create', board: this.fw.chip.board, flash_mb: this.fw.chip.flash, psram_mb: 0 });
    if (!(await r).created) throw new Error('esp32sim refused to create the machine');
    current = this;                          // from here on the worker's messages are ours
    for (const [kind, buf] of [[0, this.fw.rom], [1, this.fw.boot], [2, this.fw.ptable], [3, this.fw.app]]) {
      r = reply('loaded'); w.postMessage({ op: 'load', kind, data: buf.slice(0) }); if (!(await r).ok) throw new Error('esp32sim could not load image ' + kind);
    }
    r = reply('started'); w.postMessage({ op: 'start', speed: this.sim.speed || 1 });
    if (!(await r).started) throw new Error('esp32sim could not boot');
    this.booted = true; this.speed = this.sim.speed || 1;
    const outs = Object.entries(this.fw.modes).filter(([, m]) => m === 'out').map(([g]) => g);
    if (outs.length) this.send({ t: 'gpio_trace', cmd: 'start', cap: '8192', pins: outs.join(',') });
    for (const g of Object.keys(this.sent)) this.sendBtn(+g, this.sent[g], true);
    this.scriptDirty = true; this.flushScript();
    if (!this.wantRun) w.postMessage({ op: 'run', on: false });
  }
  send(o) { if (this.booted && !this.dead) this.worker.postMessage({ op: 'text', data: JSON.stringify(o) }); }
  sendBtn(g, level, force) { this.sent[g] = level; if (this.booted) this.send({ t: 'btn', pin: g, v: level ? 0 : 1 }); }

  // ---- the MCU interface sim.js expects ----------------------------------------------------------------------------------
  handle(id) {
    if (this.handles.has(id)) return this.handles.get(id);
    const g = this.fw.gpioOf.get(id); let h = null;
    if (g != null) {
      h = { id, port: 'esp', bit: g, gpio: g, adc: this.fw.adc.has(g) ? g : undefined, last: 'in', avg: new EspAvg(this.sim, 0), node: -1, mode: this.fw.modes[g] || 'in' };
      this.byGpio.set(g, h);
    }
    this.handles.set(id, h); return h;
  }
  state(h) {
    if (h.mode === 'out') return this.level[h.gpio] ? 'high' : 'low';
    return h.mode === 'pullup' ? 'pullup' : 'in';
  }
  setInput(h, level) {
    if (h.mode === 'out' || this.sent[h.gpio] === level) return;
    this.sendBtn(h.gpio, level);
  }
  setAnalog(h, v) {
    if (h.adc == null) return;
    const q = Math.round(Math.max(0, Math.min(3.3, v)) * 100) / 100;
    if (this.adcWant[h.gpio] === q) return;
    this.adcWant[h.gpio] = q; this.scriptSoon();
  }
  setTouch(g, on) { this.touch[g] = on ? 1 : 0; this.scriptSoon(); }
  scriptSoon() { this.scriptDirty = true; if (!this.adcTimer) this.adcTimer = setTimeout(() => this.flushScript(), 80); }     // at most ~12 script loads per second
  flushScript() {
    this.adcTimer = 0;
    if (!this.booted || this.dead || !this.scriptDirty) return;
    this.scriptDirty = false;
    // the emulator's script channel is its only ADC / touch input in the browser build: "<seconds> adc <gpio> <volts>", 0 = now
    const text = Object.entries(this.adcWant).map(([g, v]) => `0 adc ${g} ${v}`).concat(Object.entries(this.touch).map(([g, v]) => `0 touchpad ${g} ${v}`)).join('\n') + '\n';
    this.worker.postMessage({ op: 'load', kind: 6, data: new TextEncoder().encode(text).buffer });
  }
  cycles() { return this.nowNs; }
  after(ns, fn) { this.events.push({ t: this.nowNs + Math.max(1, ns), fn }); this.events.sort((a, b) => a.t - b.t); }
  advance(ns) {
    while (this.events.length && this.events[0].t <= ns) { const e = this.events.shift(); if (e.t > this.nowNs) this.nowNs = e.t; e.fn(); }
    this.synth(ns);
    if (ns > this.nowNs) this.nowNs = ns;
  }
  // the worker paces the emulator itself; this only forwards slow-motion changes
  run() { const sp = this.sim.speed || 1; if (sp !== this.speed && this.booted) { this.speed = sp; this.worker.postMessage({ op: 'run', on: true, speed: sp }); } }
  setRunning(on) { this.wantRun = on; if (this.booted && !this.dead) this.worker.postMessage({ op: 'run', on, speed: this.speed }); }
  dispose() { this.dead = true; const i = this.sim.onFrame.indexOf(this.statHook); if (i >= 0) this.sim.onFrame.splice(i, 1); if (current === this) { current = null; if (this.worker) this.worker.postMessage({ op: 'run', on: false }); } }
  serialRx(b) { this.sim.emit('uart-rx', { byte: b, baud: 115200 }); this.send({ t: 'key', src: this.rxSrc, data: String.fromCharCode(b) }); }

  // ---- worker -> here --------------------------------------------------------------------------------------------------------
  onWorker(m) {
    if (this.dead) return;
    if (m.pace) { this.stats.mips = m.pace.mips; this.stats.speed = m.pace.speed; return; }
    if (m.log) { console.warn(m.log); return; }
    if (m.stopped) { this.error = new Error('emulator stopped, code ' + m.stopped); return; }
    if (m.text === undefined) return;
    let j; try { j = JSON.parse(m.text); } catch { return; }
    if (j.t === 'serial') { if (j.src) this.rxSrc = j.src === 'usb' ? 'usb' : 'uart0'; this.onSerialText(j.data || ''); }
    else if (j.t === 'gpio_trace') this.onTrace(j);
    else if (j.t === 'stat') this.advance(j.time * 1e9);
  }
  onSerialText(s) {
    // drop the mask ROM's and the bootloader's chatter ("ets ...", "load:0x...", "entry 0x...") and show what the sketch prints
    let out = '';
    for (const ch of s) {
      if (this.frame != null) { if (ch === '') { this.onFrame(this.frame); this.frame = null; } else this.frame += ch; continue; }
      if (ch === '' && this.entered) { this.frame = ''; continue; }
      if (!this.entered) { this.rom += ch; if (ch === '\n' && /entry 0x[0-9a-f]+\s*$/i.test(this.rom.trimEnd())) { this.entered = true; this.rom = ''; if (this.fw.chip.board !== 'wroom32') this.noiseUntil = this.nowNs + 8e9; } else if (this.rom.length > 30000) this.entered = true; continue; }
      // the RISC-V / S3 bootloaders print further 'entry' / 'load' / IDF log lines through the same UART: hold the first seconds back line by line
      if (this.noiseUntil) {
        if (this.nowNs < this.noiseUntil) {
          this.lineBuf = (this.lineBuf || '') + ch;
          if (ch !== '\n') continue;
          const line = this.lineBuf; this.lineBuf = '';
          if (/^\s*(entry 0x|load:0x|[IWE] \(\d+\) |ESP-ROM|Build:|rst:|SPIWP|mode:|clk_drv|configsip|ets )/.test(line)) continue;
          for (const c2 of line) { this.sim.emit('uart-tx', { byte: c2.charCodeAt(0), baud: 115200 }); out += c2; }
          continue;
        }
        this.noiseUntil = 0; for (const c2 of this.lineBuf || '') out += c2; this.lineBuf = '';
      }
      this.sim.emit('uart-tx', { byte: ch.charCodeAt(0), baud: 115200 }); out += ch;
    }
    // one monitor update per message: 115200 baud sketches print far more than the serial monitor's per-character DOM update can take
    if (out) { const sim = this.sim; sim.serialText += out; if (sim.serialText.length > 20000) sim.serialText = sim.serialText.slice(-16000); sim.onSerial && sim.onSerial(out); }
  }
  // sideband from the sim build's LEDC shim (tools/esp32_shim): "L<gpio>,<duty>,<max duty>,<hz>"
  onFrame(f) {
    if (f[0] === 'I') return this.onI2c(f.slice(1));
    const m = /^L(\d+),(\d+),(\d+),(\d+)$/.exec(f); if (!m) return;
    const g = +m[1], h = this.byGpio.get(g); if (!h) return;
    const frac = Math.min(1, +m[2] / Math.max(1, +m[3])), hz = +m[4];
    h.mode = 'out'; h.avg.fixed = null;
    const p = this.pwm[g] = { frac, hz, synth: false };
    if (frac <= 0 || frac >= 1) { this.setLevel(h, frac >= 1 ? 1 : 0); return; }
    // edges are generated only when a part listens to this net's edges (servo pulse width, buzzer pitch); otherwise the duty is the average
    // (the pin's net, or one reached through a series resistor: a speaker or servo lead behind a "via" wire)
    const sim = this.sim, reps = new Set([sim.rep[h.node]]);
    for (const [x, y] of sim.via) { if (sim.rep[x] === sim.rep[h.node]) reps.add(sim.rep[y]); if (sim.rep[y] === sim.rep[h.node]) reps.add(sim.rep[x]); }
    p.synth = hz <= 8000 && sim.watchers.some(w => reps.has(sim.rep[w.node]));
    if (p.synth) { p.tc = this.nowNs; p.next = this.nowNs; p.level = 1; }
    else { h.avg.fixed = frac * this.vcc; this.setLevel(h, 1, true); }
  }
  // one Wire transaction from sim_i2c_shim.cpp: "<W|R|X>,<bus>,<addr>,<read count>,<hex to write>" -> a device model on this.i2c
  onI2c(f) {
    const m = /^([WRX]),(\d+),(\d+),(\d+),([0-9a-f]*)$/.exec(f); if (!m) return;
    const kind = m[1], addr = +m[3], rn = +m[4], w = (m[5].match(/../g) || []).map(h => parseInt(h, 16));
    const dev = this.i2c.devs.get(addr), quick = kind === 'W' && w.length > 0 && this.i2cKnown.has(addr);      // mirrors the shim: no reply to a write it did not wait for
    let ack = !!dev, data = [];
    try {
      if (dev && w.length && kind !== 'R') { dev.start && dev.start(true); for (const b of w) if (dev.write(b) === false) { ack = false; break; } }
      if (dev && ack && kind !== 'W' && rn > 0) { dev.start && dev.start(false); for (let i = 0; i < rn; i++) data.push(dev.read() & 255); }
      if (dev && dev.stop) dev.stop();
    } catch (e) { console.error(e); ack = false; }
    if (ack) this.i2cKnown.add(addr);
    if (quick) return;
    this.send({ t: 'key', src: this.rxSrc, data: '\x1eA' + (ack ? 1 : 0) + ',' + data.map(b => b.toString(16).padStart(2, '0')).join('') + '\x1f' });
  }
  setLevel(h, lv, keep) {
    const g = h.gpio; if (!keep && h.avg.fixed != null) h.avg.fixed = null;
    const changed = !!this.level[g] !== !!lv; this.level[g] = lv;
    if (h.avg.fixed == null) h.avg.set(lv ? this.vcc : 0);
    if (changed || keep) { h.last = this.state(h); this.pinCb && this.pinCb(h); }
  }
  // synthesise the edges of the PWM waveforms up to emulated time ns
  synth(ns) {
    for (const [g, p] of Object.entries(this.pwm)) {
      if (!p.synth) continue;
      const h = this.byGpio.get(+g), period = 1e9 / p.hz;
      if (ns - p.next > period * 2000) { p.tc = ns - (ns - p.tc) % period; p.next = p.tc; p.level = 1; }     // far behind (paused tab): skip ahead
      for (let n = 0; p.next <= ns && n < 4000; n++) {
        this.nowNs = Math.max(this.nowNs, p.next); this.setLevel(h, p.level);
        if (p.level) { p.next = p.tc + p.frac * period; p.level = 0; } else { p.tc += period; p.next = p.tc; p.level = 1; }
      }
    }
  }
  onTrace(j) {
    const edges = j.edges || []; if (!edges.length) return;
    let skip = this.seq - j.first;                                // edges already seen (a message carries the newest 512)
    if (skip < 0) { this.stats.lostEdges += -skip; skip = 0; }
    this.seq = j.first + edges.length;
    const fresh = edges.slice(skip); if (!fresh.length) return;
    this.stats.edges += fresh.length;
    // a pin with a slow, meaningful waveform (LED, servo, button feedback) gets every edge through the circuit; a fast PWM pin
    // (LEDC at kHz) only feeds its time-weighted average and the final level, which is all an LED or buzzer can show anyway
    const count = {}; for (const e of fresh) count[e[1]] = (count[e[1]] || 0) + 1;
    const last = {};
    for (const [ns, g, lv] of fresh) {
      const h = this.byGpio.get(g); if (!h) { this.level[g] = lv; continue; }
      this.advance(ns);
      if (!!this.level[g] === !!lv) continue;
      this.level[g] = lv; h.avg.set(lv ? this.vcc : 0);
      if (count[g] <= 64) { h.last = this.state(h); this.pinCb && this.pinCb(h); } else last[g] = h;
    }
    for (const h of Object.values(last)) { h.last = this.state(h); this.pinCb && this.pinCb(h); }
  }
}

export function makeEsp32(sim, fw) { return new Esp32Mcu(sim, fw); }
