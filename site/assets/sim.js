// In-browser circuit simulator: runs the project's real compiled firmware on avr8js (ATmega328P: Uno, Nano) and drives
// virtual parts through the project's wiring. No DOM and no 3D in this file: sim3d.js draws the parts, sim-ui.js the panel.
//
//   const sim = await createSim({ boardKey, boardId, parts: [{ key, id }], wires: [{ a: [key, pin], b: [key, pin], via }],
//                                 firmware: { url, mcu: 'avr', fqbn } });
//   sim.start(); sim.pause(); sim.reset(); sim.frame(dtMs)          // call frame() from requestAnimationFrame
//   sim.parts  Map key -> part { id, key, state, controls[], interact, label }   (what sim3d.js reads every frame)
//   sim.unsupported  [{ key, id }] parts with no behaviour yet (they stay inert, the rest still runs)
//   sim.onSerial = text => ...; sim.stats = { speed, simSeconds, cycles }
//
// How the wiring is used: every pin joined by a plain wire is one net. A wire with a resistor ("via") is a resistive link
// between two nets: it carries voltage (an LED anode behind 680 ohm sees the 595's output) and sets the LED current.
// Switches (buttons) merge nets while closed. Voltages come from drivers: board power pins, MCU output pins (weak pull-ups
// too), and part outputs (74HC595 Qx, pot wiper, sensors, HC-SR04 echo). Timing is the real CPU cycle count (16 MHz).
import * as AVR from './vendor/avr8js-0.21.1.js';
import { makeParts } from './sim-parts.js';        // the second table of part models (sensors, loads, displays, drivers)

const OHM = s => { const m = /([\d.]+)\s*([kKmM]?)/.exec(s || ''); if (!m) return 0; return parseFloat(m[1]) * ({ k: 1e3, K: 1e3, M: 1e6, m: 1e6 }[m[2]] || 1); };
export const ohms = OHM;

// ---------- Intel HEX -> flash words ----------
export function parseHex(text, words = 0x4000) {
  const bytes = new Uint8Array(words * 2).fill(0xff); let ext = 0, top = 0;
  for (const line of text.split(/\r?\n/)) {
    if (line[0] !== ':') continue;
    const n = parseInt(line.substr(1, 2), 16), addr = parseInt(line.substr(3, 4), 16), type = parseInt(line.substr(7, 2), 16);
    if (type === 0) for (let i = 0; i < n; i++) { bytes[ext + addr + i] = parseInt(line.substr(9 + i * 2, 2), 16); top = Math.max(top, ext + addr + i + 1); }
    else if (type === 2) ext = parseInt(line.substr(9, 4), 16) << 4;
    else if (type === 4) ext = parseInt(line.substr(9, 4), 16) << 16;
  }
  return { words: new Uint16Array(bytes.buffer), size: top };
}

// ---------- ATmega328P board: pin ids of the Uno / Nano components -> port bits and ADC channels ----------
function avr328Pin(id) {
  let m = /^D(\d+)$/.exec(id);
  if (m) { const n = +m[1]; if (n <= 7) return { port: 'D', bit: n }; if (n <= 13) return { port: 'B', bit: n - 8 }; }
  m = /^A(\d)$/.exec(id);
  if (m) { const n = +m[1]; return n <= 5 ? { port: 'C', bit: n, adc: n } : { adc: n }; }   // Nano A6/A7 are analog only
  if (id === 'SDA') return { port: 'C', bit: 4, adc: 4 };
  if (id === 'SCL') return { port: 'C', bit: 5, adc: 5 };
  return null;
}
// ---------- ATmega2560 (Arduino Mega) ----------
// Pin map: digital_pin_to_port_PGM / digital_pin_to_bit_mask_PGM in arduino:avr 1.8.6 variants/mega/pins_arduino.h (Arduino pin n -> port+bit).
const MEGA_PINS = 'E0E1E4E5G5E3H3H4H5H6B4B5B6B7J1J0H1H0D3D2D1D0A0A1A2A3A4A5A6A7C7C6C5C4C3C2C1C0D7G2G1G0L7L6L5L4L3L2L1L0B3B2B1B0F0F1F2F3F4F5F6F7K0K1K2K3K4K5K6K7';
function avr2560Pin(id) {
  const m = /^(?:D(\d+)(?:_\w+)?|A(\d+))$/.exec(id); if (!m) return null;
  const n = m[1] != null ? +m[1] : 54 + +m[2]; if (n > 69) return null;
  return { port: MEGA_PINS[n * 2], bit: +MEGA_PINS[n * 2 + 1], adc: m[2] != null ? +m[2] : undefined };
}
// Register addresses and vector numbers (word address = 2 x vector number) come from avr-libc's iomxx0_1.h (ATmega640/1280/2560):
// timers 0-5, USART0, ADC (MUX5 for channels 8-15), TWI, SPI, INT0-7 (PD0-3, PE4-7) and PCINT0 (PB).
const mega = (() => {
  const v = n => n * 2, P = c => AVR['port' + c + 'Config'].PORT;
  const bits = { TOV: 1, OCFA: 2, OCFB: 4, OCFC: 8, TOIE: 1, OCIEA: 2, OCIEB: 4, OCIEC: 8 };
  const d01 = AVR.timer0Config.dividers, d2 = AVR.timer2Config.dividers;
  const base = { captureInterrupt: 0, compCInterrupt: 0, OCRC: 0, ICR: 0, TCCRC: 0, compPortC: 0, compPinC: 0, externalClockPort: 0, externalClockPin: 0 };
  const T = o => Object.assign({}, base, bits, o);
  const tim = (n, bitsN, vec, tifr, tccr, tcnt, ocr, icr, timsk, comp, ext) => T({
    bits: bitsN, captureInterrupt: icr ? v(vec[0]) : 0, compAInterrupt: v(vec[1]), compBInterrupt: v(vec[2]), compCInterrupt: bitsN === 16 ? v(vec[3]) : 0, ovfInterrupt: v(vec[4]),
    TIFR: tifr, TCCRA: tccr, TCCRB: tccr + 1, TCCRC: bitsN === 16 ? tccr + 2 : 0, TCNT: tcnt, OCRA: ocr, OCRB: ocr + (bitsN === 16 ? 2 : 1), OCRC: bitsN === 16 ? ocr + 4 : 0, ICR: icr, TIMSK: timsk,
    dividers: n === 2 ? d2 : d01, compPortA: P(comp[0][0]), compPinA: comp[0][1], compPortB: P(comp[1][0]), compPinB: comp[1][1],
    compPortC: comp[2] ? P(comp[2][0]) : 0, compPinC: comp[2] ? comp[2][1] : 0, externalClockPort: ext ? P(ext[0]) : 0, externalClockPin: ext ? ext[1] : 0 });
  const timers = [
    tim(0, 8, [0, 21, 22, 0, 23], 0x35, 0x44, 0x46, 0x47, 0, 0x6e, [['B', 7], ['G', 5]], ['D', 7]),
    tim(1, 16, [16, 17, 18, 19, 20], 0x36, 0x80, 0x84, 0x88, 0x86, 0x6f, [['B', 5], ['B', 6], ['B', 7]], ['D', 6]),
    tim(2, 8, [0, 13, 14, 0, 15], 0x37, 0xb0, 0xb2, 0xb3, 0, 0x70, [['B', 4], ['H', 6]], null),
    tim(3, 16, [31, 32, 33, 34, 35], 0x38, 0x90, 0x94, 0x98, 0x96, 0x71, [['E', 3], ['E', 4], ['E', 5]], ['E', 6]),
    tim(4, 16, [41, 42, 43, 44, 45], 0x39, 0xa0, 0xa4, 0xa8, 0xa6, 0x72, [['H', 3], ['H', 4], ['H', 5]], ['H', 7]),
    tim(5, 16, [46, 47, 48, 49, 50], 0x3a, 0x120, 0x124, 0x128, 0x126, 0x73, [['L', 3], ['L', 4], ['L', 5]], ['L', 2]),
  ];
  const ints = [0, 1, 2, 3].map(i => ({ EICR: 0x69, EIMSK: 0x3d, EIFR: 0x3c, index: i, iscOffset: i * 2, interrupt: v(i + 1) }))
    .concat([4, 5, 6, 7].map(i => ({ EICR: 0x6a, EIMSK: 0x3d, EIFR: 0x3c, index: i, iscOffset: (i - 4) * 2, interrupt: v(i + 1) })));
  const ports = {};
  for (const c of 'ABCDEFGHJKL') ports[c] = Object.assign({}, AVR['port' + c + 'Config'], { pinChange: undefined, externalInterrupts: [] });
  ports.B.pinChange = Object.assign({}, AVR.PCINT0, { pinChangeInterrupt: v(9) });
  ports.D.externalInterrupts = ints.slice(0, 4); ports.E.externalInterrupts = [null, null, null, null, ...ints.slice(4)];
  const ch = {}; for (let i = 0; i < 8; i++) { ch[i] = { type: AVR.ADCMuxInputType.SingleEnded, channel: i }; ch[0x20 + i] = { type: AVR.ADCMuxInputType.SingleEnded, channel: 8 + i }; }
  const adc = Object.assign({}, AVR.adcConfig, { adcInterrupt: v(29), numChannels: 16, muxInputMask: 0x3f, muxChannels: ch,
    adcReferences: [AVR.ADCReference.AREF, AVR.ADCReference.AVCC, AVR.ADCReference.Internal1V1, AVR.ADCReference.Internal2V56] });
  return { timers, ports, adc,
    usart: Object.assign({}, AVR.usart0Config, { rxCompleteInterrupt: v(25), dataRegisterEmptyInterrupt: v(26), txCompleteInterrupt: v(27) }),
    twi: Object.assign({}, AVR.twiConfig, { twiInterrupt: v(39) }), spi: Object.assign({}, AVR.spiConfig, { spiInterrupt: v(24) }) };
})();

const RAIL = id => /^GND/i.test(id) ? 0 : /^(5V|VIN|VBUS|VSYS|5V0)$/i.test(id) ? 5 : /^(3V3|3V3_OUT)$/i.test(id) ? 3.3 : /^IOREF$/i.test(id) ? 5 : null;

// time-weighted average of a value that changes at known CPU cycles (what a PWM'd LED or a multiplexed digit shows)
class Avg {
  constructor(sim, v = 0) { this.sim = sim; this.v = v; this.t = sim.cycles(); this.cur = 0; this.curT = 0; this.prev = 0; this.prevT = 0; this.out = v; sim.avgs.add(this); }
  set(v) { const t = this.sim.cycles(); this.cur += this.v * (t - this.t); this.curT += t - this.t; this.t = t; this.v = v; }
  snap(window) {
    const t = this.sim.cycles(); this.cur += this.v * (t - this.t); this.curT += t - this.t; this.t = t;
    const span = this.prevT + this.curT; this.out = span > 0 ? (this.prev + this.cur) / span : this.v;
    if (this.curT >= window) { this.prev = this.cur; this.prevT = this.curT; this.cur = 0; this.curT = 0; }
  }
}

// ---------- the AVR (ATmega328P) as the MCU behind the board pins ----------
class AvrMcu {
  constructor(sim, program, kind = 'uno') {
    this.sim = sim; this.hz = 16e6; this.vcc = 5; this.kind = kind; this.pinOf = kind === 'mega' ? avr2560Pin : avr328Pin;
    const cpu = this.cpu = new AVR.CPU(program.words, kind === 'mega' ? 0x2100 : 0x800);   // 8 KB / 2 KB of SRAM like the real chips
    if (kind === 'mega') {
      this.ports = {}; for (const c of 'ABCDEFGHJKL') this.ports[c] = new AVR.AVRIOPort(cpu, mega.ports[c]);
      this.timers = mega.timers.map(c => new AVR.AVRTimer(cpu, c));
      this.usart = new AVR.AVRUSART(cpu, mega.usart, this.hz);
      this.adc = new AVR.AVRADC(cpu, mega.adc);
      this.twi = new AVR.AVRTWI(cpu, mega.twi, this.hz);
      this.spi = new AVR.AVRSPI(cpu, mega.spi, this.hz);
    } else {
    this.ports = { B: new AVR.AVRIOPort(cpu, AVR.portBConfig), C: new AVR.AVRIOPort(cpu, AVR.portCConfig), D: new AVR.AVRIOPort(cpu, AVR.portDConfig) };
    this.timers = [new AVR.AVRTimer(cpu, AVR.timer0Config), new AVR.AVRTimer(cpu, AVR.timer1Config), new AVR.AVRTimer(cpu, AVR.timer2Config)];
    this.usart = new AVR.AVRUSART(cpu, AVR.usart0Config, this.hz);
    this.adc = new AVR.AVRADC(cpu, AVR.adcConfig);
    this.twi = new AVR.AVRTWI(cpu, AVR.twiConfig, this.hz);
    this.spi = new AVR.AVRSPI(cpu, AVR.spiConfig, this.hz);
    this.eeprom = new AVR.AVREEPROM(cpu, new AVR.EEPROMMemoryBackend(1024));
    this.wdt = new AVR.AVRWatchdog(cpu, AVR.watchdogConfig, this.hz);
    }
    this.i2c = new I2CBus(sim, this.twi);
    this.i2cPins = [{ sda: ['SDA', 'A4', 'D20_SDA'], scl: ['SCL', 'A5', 'D21_SCL'], bus: this.i2c }];
    this.handles = new Map();       // board pin id -> handle
    for (const [name, port] of Object.entries(this.ports)) {
      port.addListener(() => this.portChanged(name));
    }
    this.pinCb = null;
    this.usart.onByteTransmit = b => { this.sim.serialByte(b); this.sim.emit('uart-tx', { byte: b, baud: this.usart.baudRate }); };
  }
  handle(pinId) {
    if (this.handles.has(pinId)) return this.handles.get(pinId);
    const p = this.pinOf(pinId); let h = null;
    if (p) {
      h = { id: pinId, port: p.port, bit: p.bit, adc: p.adc, last: p.port ? this.ports[p.port].pinState(p.bit) : 2, avg: null, node: -1 };
      if (p.port) h.avg = new Avg(this.sim, 0);
    }
    this.handles.set(pinId, h); return h;
  }
  // 'low' | 'high' | 'in' | 'pullup'
  state(h) { if (!h.port) return 'in'; return ['low', 'high', 'in', 'pullup'][this.ports[h.port].pinState(h.bit)]; }
  portChanged(name) {
    for (const h of this.handles.values()) {
      if (!h || h.port !== name) continue;
      const s = this.state(h);
      if (s !== h.last) { h.avg.set(s === 'high' ? this.vcc : 0); h.last = s; this.pinCb && this.pinCb(h); }
    }
  }
  setInput(h, level) { if (h.port) this.ports[h.port].setPin(h.bit, level); }
  setAnalog(h, v) { if (h.adc != null) this.adc.channelValues[h.adc] = Math.max(0, Math.min(5, v)); }
  cycles() { return this.cpu.cycles; }
  after(cycles, fn) { this.cpu.addClockEvent(fn, Math.max(1, Math.round(cycles))); }
  run(cycles, deadline) {
    const cpu = this.cpu, end = cpu.cycles + cycles;
    if (this.sim.dbg && this.sim.dbg.armed()) return this.sim.dbg.run(this, cycles, deadline, AVR);   // breakpoints / stepping (debugger.js)
    while (cpu.cycles < end) {
      for (let i = 0; i < 4000; i++) { AVR.avrInstruction(cpu); cpu.tick(); }
      if (performance.now() > deadline) break;
    }
  }
  serialRx(b) { this.sim.emit('uart-rx', { byte: b, baud: this.usart.baudRate }); this.usart.writeByte(b); }
}

// ---------- RP2040 (Raspberry Pi Pico) on rp2040js: GPIO, ADC (GP26-28), PWM, I2C0/1, USB serial. Cycles here are nanoseconds. ----------
class RpMcu {
  constructor(sim, flash, RP, bootrom) {
    this.sim = sim; this.RP = RP; this.hz = 1e9; this.vcc = 3.3; this.kind = 'pico';
    const rp = this.rp = new RP.RP2040(); rp.logger = new RP.ConsoleLogger(RP.LogLevel.Error); rp.loadBootrom(bootrom);
    rp.flash.set(flash.subarray(0, Math.min(flash.length, rp.flash.length)));
    rp.core.PC = 0x10000000;                     // run the second-stage loader from flash, then the sketch (what the rp2040js demos do)
    this.handles = new Map(); this.pinCb = null; this.nanosPerCycle = 8;      // 125 MHz
    const cdc = this.cdc = new RP.USBCDC(rp.usbCtrl);
    cdc.onSerialData = buf => { for (const b of buf) { sim.emit('uart-tx', { byte: b, baud: null }); if (!(sim.serialTap && sim.serialTap(b))) sim.serialByte(b); } };   // serialTap (mpy.js) may swallow REPL protocol bytes
    cdc.onDeviceConnected = () => {};
    const buses = [0, 1].map(n => new I2CBus(sim, null, rp.i2c[n], RP.I2CMode));
    this.i2cPins = [];                            // I2C0: SDA on GP0/4/8/12/16/20, I2C1: SDA on GP2/6/10/14/18/26 (SCL is the next pin)
    for (const [bi, sdas] of [[0, [0, 4, 8, 12, 16, 20]], [1, [2, 6, 10, 14, 18, 26]]]) for (const s of sdas) this.i2cPins.push({ sda: ['GP' + s], scl: ['GP' + (s + 1)], bus: buses[bi] });
  }
  handle(id) {
    if (this.handles.has(id)) return this.handles.get(id);
    const m = /^GP(\d+)$/.exec(id); let h = null;
    if (m && +m[1] <= 28) {
      const n = +m[1], pin = this.rp.gpio[n];
      h = { id, port: 'rp', bit: n, gp: n, adc: n >= 26 ? n - 26 : undefined, last: 'in', avg: new Avg(this.sim, 0), node: -1 };
      pin.addListener(() => { if (pin.outputEnable && pin.rawInputValue !== pin.outputValue) pin.setInputValue(pin.outputValue);   // reading an output pin returns the pad level: what it drives (MicroPython's led.value(), digitalRead)
        const s = this.state(h); if (s !== h.last) { h.avg.set(s === 'high' ? this.vcc : 0); h.last = s; this.pinCb && this.pinCb(h); } });
    }
    this.handles.set(id, h); return h;
  }
  state(h) { const p = this.rp.gpio[h.gp]; if (p.outputEnable) return p.outputValue ? 'high' : 'low'; return p.pullupEnabled ? 'pullup' : 'in'; }
  setInput(h, level) { this.rp.gpio[h.gp].setInputValue(!!level); }
  setAnalog(h, v) { if (h.adc != null && h.adc < 3) this.rp.adc.channelValues[h.adc] = Math.round(Math.max(0, Math.min(3.3, v)) / 3.3 * 4095); }
  cycles() { return this.rp.clock.nanos; }
  after(ns, fn) { const a = this.rp.clock.createAlarm(fn); a.schedule(Math.max(1, ns)); }
  run(ns, deadline) {
    const rp = this.rp, clock = rp.clock, end = clock.nanos + ns, core = rp.core;
    while (clock.nanos < end) {
      for (let i = 0; i < 2000; i++) {
        if (core.waiting) { const d = Math.min(clock.nanosToNextAlarm, end - clock.nanos + 1); clock.tick(d > 0 ? d : 8); }
        else clock.tick(core.executeInstruction() * 8);
      }
      if (performance.now() > deadline) break;
    }
  }
  serialRx(b) { this.sim.emit('uart-rx', { byte: b, baud: null }); this.cdc.sendSerialByte(b); }
}

// ---------- the simulator ----------
export class Sim {
  constructor(o) {
    this.o = o; this.avgs = new Set(); this.parts = new Map(); this.unsupported = []; this.watchers = []; this.drivers = new Map();
    this.switches = []; this.running = false; this.speed = 1; this.stats = { speed: 0, simSeconds: 0, cycles: 0 };
    this.serialText = ''; this.onSerial = null; this.onFrame = []; this.window = 0; this.lastWall = 0; this.err = null;
    this.listeners = []; this.traces = new Map();
  }
  // peripheral events for the instruments (sim-instruments.js): sim.listeners.push((type, data, cycle) => ...); types 'uart-tx', 'uart-rx', 'i2c', 'reset'
  emit(type, d) { for (const f of this.listeners) { try { f(type, d, this.cycles()); } catch (e) { console.error(e); } } }
  // -- signal history of a net: trace(key, pin) -> { id, key, pin, node, t: cycles[], v: volts[] } (v = -1 while nothing drives the net).
  // Board pins are always recorded (set up in setup()); any other net starts recording the first time trace() is called for it.
  trace(key, pin, always = false) {
    const id = key + '|' + pin; let tr = this.traces.get(id);
    if (!tr) { tr = { id, key, pin, node: -1, t: [], v: [], always }; this.traces.set(id, tr); }
    this.bindTrace(tr); return tr;
  }
  bindTrace(tr) { const n = this.nodeIx.get(tr.id); tr.node = n == null ? -1 : n; if (tr.node >= 0 && !tr.t.length) this.sampleTrace(tr); }
  sampleTrace(tr) {
    if (tr.node < 0 || this.rep[tr.node] == null) return;
    const th = this.thev(tr.node), v = th ? Math.round(th.v * 100) / 100 : -1, n = tr.v.length;
    if (n && tr.v[n - 1] === v) return;
    tr.t.push(this.cycles()); tr.v.push(v);
    if (n > 300000) { tr.t.splice(0, 100000); tr.v.splice(0, 100000); }
  }
  sampleTraces(skipAlways) { for (const tr of this.traces.values()) if (!(skipAlways && tr.always)) this.sampleTrace(tr); }
  cycles() { return this.mcu ? this.mcu.cycles() : 0; }

  // -- nets: every (part key, pin) is a node; plain wires union nodes, resistor wires are resistive links, closed switches union too
  node(key, pin) { const k = key + '|' + pin; if (!this.nodeIx.has(k)) { this.nodeIx.set(k, this.nodeList.length); this.nodeList.push([key, pin]); } return this.nodeIx.get(k); }
  buildNets() {
    this.nodeIx = new Map(); this.nodeList = []; this.via = [];
    this.plain = [];
    for (const w of this.o.wires) {
      const a = this.node(...w.a), b = this.node(...w.b);
      if (w.via) this.via.push([a, b, OHM(w.via)]); else this.plain.push([a, b]);
    }
  }
  rebuild() {
    const n = this.nodeList.length, p = Array.from({ length: n }, (_, i) => i);
    const f = x => { while (p[x] !== x) { p[x] = p[p[x]]; x = p[x]; } return x; };
    for (const [a, b] of this.plain) p[f(a)] = f(b);
    for (const [a, b] of this.switches.filter(s => s.closed)) p[f(a.n)] = f(b.n);
    this.rep = p.map((_, i) => f(i));
    this.nets = new Map();
    const net = r => { if (!this.nets.has(r)) this.nets.set(r, { drivers: [], via: [] }); return this.nets.get(r); };
    for (let i = 0; i < n; i++) { const net_ = net(this.rep[i]); for (const d of this.drivers.get(i) || []) net_.drivers.push(d); }
    for (const [a, b, r] of this.via) { net(this.rep[a]).via.push({ other: b, r }); net(this.rep[b]).via.push({ other: a, r }); }
  }
  addDriver(node, d) { if (!this.drivers.has(node)) this.drivers.set(node, []); this.drivers.get(node).push(d); }

  // Thevenin equivalent seen at a node: { v, r, vhi } or null when nothing drives it. mode 'avg' uses time-averaged drivers.
  thev(node, mode = 'inst', seen = new Set()) {
    const rep = this.rep[node];
    if (seen.has(rep)) return null; seen.add(rep);
    const net = this.nets.get(rep); if (!net) return null;
    let best = null; const weak = [];
    for (const d of net.drivers) {
      const v = mode === 'avg' ? d.avg() : d.v(); if (v == null) continue;
      const t = { v, r: d.r || 0, vhi: d.vhi != null ? Math.max(d.vhi, v) : v, p: d.prio || 1 };
      if (d.weak) weak.push(t); else if (!best || t.p > best.p) best = t;
    }
    if (best) return best;
    const par = weak.slice();
    for (const e of net.via) { const t = this.thev(e.other, mode, seen); if (t) par.push({ v: t.v, vhi: t.vhi, r: t.r + (typeof e.r === 'function' ? e.r() : e.r) }); }
    if (!par.length) return null;
    let g = 0, gv = 0, vhi = 0;
    for (const t of par) { const c = 1 / Math.max(t.r, 0.01); g += c; gv += c * t.v; vhi = Math.max(vhi, t.vhi); }
    return { v: gv / g, r: 1 / g, vhi };
  }
  level(node) { const t = this.thev(node); return !!t && t.v >= this.mcu.vcc * 0.5; }

  // -- parts get a small context
  ctxFor(part) {
    const sim = this, key = part.key;
    const nd = pin => sim.node(key, pin);
    return {
      sim, key, id: part.id, hz: this.mcu.hz, vcc: this.mcu.vcc,
      has: pin => sim.nodeIx.has(key + '|' + pin),
      node: nd,
      thev: (pin, mode) => sim.thev(nd(pin), mode),
      v: (pin, mode) => sim.thev(nd(pin), mode)?.v ?? null,
      high: pin => sim.level(nd(pin)),
      avg: v => new Avg(sim, v),
      cycles: () => sim.cycles(),
      after: (c, fn) => sim.mcu.after(c, fn),
      us: us => us * sim.mcu.hz / 1e6,
      drive(pin, d) { sim.addDriver(nd(pin), d); },
      // fn(level, cycles) runs when the net the pin is on changes; it may return a function that is run after all
      // watchers of the same event have sampled (parts sharing a clock must not see each other's new outputs)
      watch(pin, fn) { sim.watchers.push({ node: nd(pin), fn, last: sim.level(nd(pin)) }); },
      switchOf(a, b) { const s = { n: nd(a), closed: false }, t = { n: nd(b) }; const sw = [s, t]; sw.closed = false; sim.switches.push(sw); return v => { if (sw.closed !== v) { sw.closed = v; sim.rebuild(); sim.changed(); } }; },
      changed: () => sim.changed(),
      // a two-pin resistive part (LDR, thermistor, resistor): r is ohms or a function returning ohms (read every time the net is solved)
      link(a, b, r) { sim.via.push([nd(a), nd(b), r]); },
      // the bus this part sits on, or null when its SDA / SCL pins are not wired to the board's (pin id lists: the part's own names)
      i2cBus(sda, scl) {
        const pick = ids => ids.find(p => sim.nodeIx.has(key + '|' + p)); const a = pick(sda), c = pick(scl); if (!a || !c) return null;
        const na = sim.nodeIx.get(key + '|' + a), nc = sim.nodeIx.get(key + '|' + c);
        for (const bp of sim.mcu.i2cPins) {
          const bd = ids => ids.map(p => sim.nodeIx.get(sim.o.boardKey + '|' + p)).filter(x => x != null);
          if (bd(bp.sda).some(n => sameNet(sim, n, na)) && bd(bp.scl).some(n => sameNet(sim, n, nc))) return bp.bus;
        }
        return null;
      },
    };
  }

  // after a part changed an output: re-read MCU inputs and tell watchers
  changed() { if (!this.mcu) return; this.dispatch(); this.refreshInputs(); this.sampleTraces(false); }
  dispatch() {
    const commits = [];
    for (const w of this.watchers) {
      const lv = this.level(w.node);
      if (lv !== w.last) { w.last = lv; const c = w.fn(lv, this.cycles()); if (c) commits.push(c); }
    }
    for (const c of commits) c();
  }
  refreshInputs() {
    const mcu = this.mcu;
    for (const h of this.pinHandles) {
      if (!h.port) continue;
      const s = mcu.state(h);
      if (s === 'in' || s === 'pullup') { const t = this.thev(h.node); mcu.setInput(h, t ? t.v >= mcu.vcc * 0.5 : false); }
    }
  }
  refreshAnalog() {
    for (const h of this.pinHandles) { if (h.adc == null) continue; const t = this.thev(h.node); this.mcu.setAnalog(h, t ? t.v : 0); }
  }
  serialByte(b) {
    const c = String.fromCharCode(b); this.serialText += c;
    if (this.serialText.length > 20000) this.serialText = this.serialText.slice(-16000);
    this.onSerial && this.onSerial(c);
  }
  serialSend(text) { for (const ch of text) this.mcu.serialRx(ch.charCodeAt(0) & 255); }

  // -- run control
  async load() {
    const o = this.o; this.buildNets();
    if (o.firmware.mcu === 'esp32') {                // ESP32: esp32sim (WebAssembly) in a worker, see sim_esp32.js
      const E = await import('./sim_esp32.js'); this.esp = Object.assign(await E.loadEsp32(o), { make: E.makeEsp32 });
      return this.setup();
    }
    const res = await fetch(o.firmware.url);
    if (o.firmware.mcu === 'rp2040') {              // the emulator and its boot ROM load only for Pico pages
      const [RP, rom] = await Promise.all([import('./vendor/rp2040js-1.4.4.js'), import('./vendor/rp2040-bootrom-b1.js')]);
      this.rp = { RP, bootrom: rom.bootromB1 }; const raw = new Uint8Array(await res.arrayBuffer());
      this.flash = o.firmware.fmt === 'uf2' ? (await import('./mpy.js')).uf2ToFlash(raw) : raw;      // .bin from arduino-pico, or the official MicroPython .uf2
    } else this.program = parseHex(await res.text(), /mega/i.test(o.boardId) ? 0x20000 : 0x4000);
    this.setup();
  }
  setup() {
    const o = this.o;
    this.parts.clear(); this.unsupported = []; this.watchers = []; this.drivers = new Map(); this.switches = []; this.avgs = new Set();
    this.serialText = ''; this.buildNets();
    if (this.mcu && this.mcu.dispose) this.mcu.dispose();
    this.mcu = this.esp ? this.esp.make(this, this.esp) : this.rp ? new RpMcu(this, this.flash, this.rp.RP, this.rp.bootrom) : new AvrMcu(this, this.program, /mega/i.test(this.o.boardId) ? 'mega' : 'uno');
    this.mcu.pinCb = h => this.pinChanged(h);
    // board pins: rails and MCU pins are drivers
    this.pinHandles = [];
    for (const [key, pin] of this.nodeList.slice()) {
      if (key !== o.boardKey) continue;
      const node = this.node(key, pin), rail = RAIL(this.esp ? this.esp.names.get(pin) || pin : pin);
      if (rail != null) { this.addDriver(node, { v: () => rail, avg: () => rail, r: 0, prio: 3 }); continue; }
      const h = this.mcu.handle(pin); if (!h) continue;
      h.node = node; this.pinHandles.push(h);
      if (h.port) {
        const mcu = this.mcu;
        this.addDriver(node, { v: () => { const s = mcu.state(h); return s === 'high' ? mcu.vcc : s === 'low' ? 0 : null; }, avg: () => { const s = mcu.state(h); return s === 'in' || s === 'pullup' ? null : h.avg.out; }, vhi: this.mcu.vcc, r: 25, prio: 2 });
        this.addDriver(node, { weak: true, v: () => mcu.state(h) === 'pullup' ? mcu.vcc : null, avg: () => mcu.state(h) === 'pullup' ? mcu.vcc : null, r: 35000 });
      }
    }
    // parts
    this.rebuild();
    for (const p of this.o.parts) {
      const make = PERIPHERALS[p.id];
      if (!make) { this.unsupported.push(p); continue; }
      const ctx = this.ctxFor(p);
      const part = { id: p.id, key: p.key, state: {}, controls: [], interact: null, ctx, snap() {} };
      Object.assign(part, make(ctx, part) || {});
      this.parts.set(p.key, part);
    }
    this.buildNetsExtra();
    if (this.rp) this.attachProbeAck();
    this.rebuild();
    for (const w of this.watchers) w.last = this.level(w.node);
    this.refreshInputs(); this.refreshAnalog();
    for (const tr of this.traces.values()) { tr.t.length = 0; tr.v.length = 0; }
    for (const h of this.pinHandles) if (h.port) this.trace(o.boardKey, h.id, true);
    for (const tr of this.traces.values()) this.bindTrace(tr);
    this.snapshot();
  }
  // arduino-pico probes an I2C address (Wire.endTransmission() with no data, used by Adafruit_BusIO's device check) by bit-banging
  // START + address on the SDA / SCL pins as plain GPIO. Watch those two pins and pull SDA low in the ACK slot when a device with that address is on the bus.
  attachProbeAck() {
    const bid = this.o.boardKey;
    for (const bp of this.mcu.i2cPins) {
      if (!bp.bus.devs.size || bp.done) continue;
      const sda = this.nodeIx.get(bid + '|' + bp.sda[0]), scl = this.nodeIx.get(bid + '|' + bp.scl[0]); if (sda == null || scl == null) continue;
      bp.done = true;
      let active = false, bits = 0, addr = 0, ack = false, lastSda = this.level(sda), lastScl = this.level(scl);
      this.addDriver(sda, { v: () => (ack ? 0 : null), avg() { return this.v(); }, r: 100, prio: 2 });
      const onChange = () => {
        const s = this.level(sda), c = this.level(scl);
        if (c && lastScl && lastSda && !s) { active = true; bits = 0; addr = 0; }                  // START: SDA falls while SCL is high
        else if (c && !lastScl && active) {                                                       // SCL rising edge
          if (bits < 8) { addr = (addr << 1) | (s ? 1 : 0); bits++; }
          else if (bits === 8) { bits = 9; if (bp.bus.devs.has(addr >> 1)) { ack = true; this.changed(); } }
        } else if (!c && lastScl && active && bits === 9) { active = false; if (ack) { ack = false; this.changed(); } }   // end of the ACK clock
        lastSda = s; lastScl = c;
      };
      this.watchers.push({ node: sda, fn: () => { onChange(); }, last: lastSda });
      this.watchers.push({ node: scl, fn: () => { onChange(); }, last: lastScl });
    }
  }
  buildNetsExtra() { /* parts may have added nodes after buildNets(); rep arrays are rebuilt in rebuild() */ }
  pinChanged(h) {
    // a board pin changed: parts watching its net (or nets behind a resistor) see the new level; inputs are re-read
    this.dispatch(); this.refreshInputs();
    if (this.traces.size) { for (const tr of this.traces.values()) if (!tr.always || tr.node === h.node) this.sampleTrace(tr); }
  }
  snapshot() {
    for (const a of this.avgs) a.snap(this.mcu.hz * 0.02);
    for (const p of this.parts.values()) p.snap && p.snap();
  }
  start() { this.running = true; this.lastWall = performance.now(); if (this.mcu && this.mcu.setRunning) this.mcu.setRunning(true); }
  pause() { this.running = false; if (this.mcu && this.mcu.setRunning) this.mcu.setRunning(false); }
  reset() { const was = this.running; this.setup(); this.running = was; this.stats = { speed: 0, simSeconds: 0, cycles: 0 }; this.onReset && this.onReset(); this.emit('reset', {}); }
  frame(dtMs) {
    if (!this.mcu) return;
    if (this.running) {
      const t0 = performance.now(), want = Math.min(dtMs, 50) / 1000 * this.mcu.hz * this.speed, c0 = this.mcu.cycles();
      try { this.mcu.run(want, t0 + 12); } catch (e) { this.err = e; this.running = false; console.error(e); }
      const done = this.mcu.cycles() - c0, wall = Math.max(performance.now() - t0, 0.001);
      // speed = simulated time per wall time over a ~0.5 s smoothing window
      const inst = done / this.mcu.hz / (Math.max(dtMs, wall) / 1000);
      this.stats.speed = this.stats.speed ? this.stats.speed * 0.9 + inst * 0.1 : inst;
      this.stats.cycles = this.mcu.cycles(); this.stats.simSeconds = this.stats.cycles / this.mcu.hz;
      this.refreshAnalog();
    }
    this.snapshot();
    for (const f of this.onFrame) f(dtMs);
  }
}

// project.json wiring ({ from: 'ref:pin', to: 'D9' | 'ref:pin', via }) -> the wires createSim() takes
export function wiresFromProject(pj, boardKey = '@board') {
  return pj.wiring.map(w => {
    const [ra, pa] = w.from.split(':'), to = w.to.includes(':') ? w.to.split(':') : [boardKey, w.to];
    return { a: [ra, pa], b: [to[0], to[1]], via: w.via || null };
  });
}

export async function createSim(o) { const s = new Sim(o); await s.load(); return s; }

// ======================================================================================================================
// Parts. Each entry: (ctx, part) => { state fills, controls, interact, snap() }.
// part.state is read by sim3d.js. controls are sliders / toggles the panel shows. interact tells the 3D view how a click
// or drag on the part works: { kind: 'button', set(down) } or { kind: 'knob', get(), set(0..1) }.
// ======================================================================================================================
const LED_VF = { red: 1.9, green: 2.2, yellow: 2.0, blue: 3.0, white: 3.0, orange: 2.0 };
// brightness 0..1 and current (A) of an LED between two nodes (duty-weighted when either side is PWM'd)
function ledDrive(sim, na, nk, vf) {
  const a = sim.thev(na, 'avg'), k = sim.thev(nk, 'avg');
  if (!a || !k) return { b: 0, i: 0 };
  const hiV = Math.max(a.vhi, k.vhi), lo = 0;
  const duty = Math.max(0, Math.min(1, (a.v - k.v) / Math.max(hiV - lo, 0.001)));
  const r = Math.max(a.r + k.r, 0.5);
  const ion = Math.max(0, hiV - vf) / r;
  const i = duty * ion;
  return { b: Math.min(1, Math.pow(Math.min(1, i / 0.009), 0.55)), i, ion, over: ion > 0.04 };
}

const led = color => (ctx, part) => {
  part.state = { b: 0, color, i: 0, over: false };
  return { snap() { const r = ledDrive(ctx.sim, ctx.node('A'), ctx.node('K'), LED_VF[color]); part.state.b = r.b; part.state.i = r.i; part.state.over = r.over; } };
};

function pushButton(ctx, part) {
  const groups = [['1a', '1b'], ['2a', '2b']];
  const set = ctx.switchOf('1a', '2a');
  // the two legs on each side are one piece of metal inside the switch
  const s2 = ctx.switchOf('1a', '1b'), s3 = ctx.switchOf('2a', '2b'); s2(true); s3(true);
  part.state = { down: false };
  return { interact: { kind: 'button', set: v => { part.state.down = v; set(v); } }, label: 'press' };
}

function pot(ctx, part) {
  part.state = { pos: 0.5 };
  ctx.drive('WIPER', { v: () => { const lo = ctx.sim.thev(ctx.node('CCW'))?.v ?? 0, hi = ctx.sim.thev(ctx.node('CW'))?.v ?? 0; return lo + part.state.pos * (hi - lo); }, avg() { return this.v(); }, r: 2500, prio: 2 });
  const set = v => { part.state.pos = Math.max(0, Math.min(1, v)); ctx.changed(); ctx.sim.refreshAnalog(); };
  part.controls.push({ id: 'pos', label: 'Knob', min: 0, max: 100, step: 1, unit: '%', value: 50, set: v => set(v / 100) });
  return { interact: { kind: 'knob', get: () => part.state.pos, set } };
}

// a sensor whose single output is an analog voltage set by a slider
const analogSensor = (pin, label, min, max, step, unit, init, volts, note) => (ctx, part) => {
  part.state = { x: init };
  ctx.drive(pin, { v: () => Math.max(0, Math.min(ctx.vcc, volts(part.state.x, ctx.vcc))), avg() { return this.v(); }, r: 10000, prio: 2 });
  part.controls.push({ id: 'x', label, min, max, step, unit, value: init, note, set: v => { part.state.x = v; ctx.changed(); ctx.sim.refreshAnalog(); } });
};

// a sensor whose single output is a digital level toggled by the visitor (PIR motion, touch pad)
const digitalToggle = (pin, label, activeHigh = true, momentary = false) => (ctx, part) => {
  part.state = { on: false };
  ctx.drive(pin, { v: () => (part.state.on === activeHigh ? ctx.vcc : 0), avg() { return this.v(); }, r: 100, prio: 2 });
  part.controls.push({ id: 'on', label, kind: 'toggle', value: false, set: v => { part.state.on = !!v; ctx.changed(); } });
  return { interact: { kind: 'button', set: v => { part.state.on = momentary ? v : (v ? !part.state.on : part.state.on); ctx.changed(); } } };
};

function shift595(ctx, part) {
  const st = part.state = { reg: 0, latch: 0, q: Array(8).fill(0), oeLow: true };
  const names = ['QA', 'QB', 'QC', 'QD', 'QE', 'QF', 'QG', 'QH'];
  const outs = names.map((n, i) => { const a = ctx.avg(0); ctx.drive(n, { v: () => (st.oeLow ? (st.latch >> i & 1) * ctx.vcc : null), avg: () => (st.oeLow ? a.out : null), vhi: ctx.vcc, r: 60, prio: 2 }); return a; });
  ctx.drive('QH_', { v: () => (st.reg >> 7 & 1) * ctx.vcc, avg() { return this.v(); }, vhi: ctx.vcc, r: 60, prio: 2 });
  const upd = () => { st.q = names.map((_, i) => st.latch >> i & 1); outs.forEach((a, i) => a.set(st.oeLow ? (st.latch >> i & 1) * ctx.vcc : 0)); };
  const tie = (pin, def) => ctx.has(pin) ? ctx.high(pin) : def;
  ctx.watch('SRCLK', lv => {
    if (!lv || !ctx.high('SRCLR') && ctx.has('SRCLR')) return;
    const bit = ctx.high('SER') ? 1 : 0;               // sampled now, shifted after every watcher has sampled
    return () => { st.reg = ((st.reg << 1) | bit) & 255; };
  });
  if (ctx.has('RCLK')) ctx.watch('RCLK', lv => { if (lv) return () => { st.latch = st.reg; upd(); }; });
  if (ctx.has('SRCLR')) ctx.watch('SRCLR', lv => { if (!lv) return () => { st.reg = 0; }; });
  if (ctx.has('OE')) ctx.watch('OE', lv => () => { st.oeLow = !lv; upd(); });
  st.oeLow = ctx.has('OE') ? !ctx.high('OE') : true;
  return { snap() { part.state.out = outs.map(a => a.out / ctx.vcc); } };
}

// common-cathode digit: each segment is an LED between its pin and COM
function sevenSeg(ctx, part) {
  const segs = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'DP'];
  part.state = { seg: segs.map(() => 0) };
  const com = ctx.has('COM_3') ? 'COM_3' : 'COM_8';
  return { snap() {
    segs.forEach((s, i) => { if (!ctx.has(s)) { part.state.seg[i] = 0; return; } part.state.seg[i] = ledDrive(ctx.sim, ctx.node(s), ctx.node(com), LED_VF.red).b; });
  } };
}

function rgbLed(ctx, part) {
  part.state = { rgb: [0, 0, 0] };
  const vf = [LED_VF.red, LED_VF.green, LED_VF.blue];
  return { snap() { part.state.rgb = ['R', 'G', 'B'].map((p, i) => ledDrive(ctx.sim, ctx.node(p), ctx.node('K'), vf[i]).b); } };
}

function barGraph(ctx, part) {   // DC-10EWA: segment i has its anode on P<i> and its cathode on P<21-i>
  part.state = { leds: Array(10).fill(0) };
  return { snap() { part.state.leds = part.state.leds.map((_, i) => ledDrive(ctx.sim, ctx.node('P' + (i + 1)), ctx.node('P' + (20 - i)), LED_VF.red).b); } };
}

function servo(ctx, part) {
  part.state = { angle: 90, us: 0, target: 90 };
  let tRise = null, last = 0;
  ctx.watch('SIG', (lv, t) => {
    if (lv) { tRise = t; return; }
    if (tRise == null) return;
    const us = (t - tRise) / ctx.hz * 1e6; tRise = null;
    if (us > 400 && us < 2700) { part.state.us = us; part.state.target = Math.max(0, Math.min(180, (us - 544) / (2400 - 544) * 180)); last = t; }
  });
  return { snap() { part.state.angle = part.state.target; } };
}

function buzzer(ctx, part, pin = 'SIG') {
  part.state = { freq: 0 };
  let lastRise = 0, lastEdge = 0, periodEma = 0;
  ctx.watch(pin, (lv, t) => { lastEdge = t; if (lv) { if (lastRise) { const per = t - lastRise; periodEma = periodEma ? periodEma * 0.5 + per * 0.5 : per; } lastRise = t; } });
  return { snap() {
    const now = ctx.cycles();
    part.state.freq = periodEma && now - lastEdge < ctx.hz * 0.03 ? ctx.hz / periodEma : 0;
    if (!part.state.freq) periodEma = 0;
  } };
}

function hcsr04(ctx, part) {
  part.state = { cm: 100, echo: 0 };
  let tRise = null, echoHigh = false;
  ctx.drive('ECHO', { v: () => (echoHigh ? ctx.vcc : 0), avg() { return this.v(); }, r: 50, prio: 2 });
  ctx.watch('TRIG', (lv, t) => {
    if (lv) { tRise = t; return; }
    if (tRise == null) return;
    const w = (t - tRise) / ctx.hz * 1e6; tRise = null;
    if (w < 8) return;                                   // datasheet: a 10 us trigger pulse
    const cm = part.state.cm; if (cm > 400 || cm < 2) return;
    // the module sends 8 pulses of 40 kHz (about 200 us), then ECHO goes high for the time sound takes there and back
    ctx.after(ctx.us(200), () => { echoHigh = true; part.state.echo = 1; ctx.changed(); ctx.after(ctx.us(cm * 58.31), () => { echoHigh = false; part.state.echo = 0; ctx.changed(); }); });
  });
  part.controls.push({ id: 'cm', label: 'Distance to object', min: 2, max: 450, step: 1, unit: 'cm', value: 100, note: 'above 400 cm there is no echo (module range)', set: v => { part.state.cm = v; } });
}

// ---- HD44780 character LCD (parallel 4-bit / 8-bit) ----
export class HD44780 {
  constructor() { this.reset(); }
  reset() {
    this.ddram = new Uint8Array(80).fill(32); this.cgram = new Uint8Array(64); this.addr = 0; this.inCg = false; this.id = 1; this.shiftEntry = 0;
    this.on = false; this.cursor = false; this.blink = false; this.shift = 0; this.lines2 = false; this.bits4 = false; this.pending = null; this.initDone = false; this.busyUntil = 0;
    this.version = 0;
  }
  nibbleMode() { return this.bits4; }
  command(c) {
    if (c & 0x80) { this.inCg = false; this.addr = c & 0x7f; }
    else if (c & 0x40) { this.inCg = true; this.addr = c & 0x3f; }
    else if (c & 0x20) { this.bits4 = !(c & 0x10); this.lines2 = !!(c & 8); }
    else if (c & 0x10) { const sc = c & 8, rl = c & 4; if (sc) this.shift = (this.shift + (rl ? 1 : -1) + 40) % 40; else this.addr = (this.addr + (rl ? 1 : -1)) & 0x7f; }
    else if (c & 8) { this.on = !!(c & 4); this.cursor = !!(c & 2); this.blink = !!(c & 1); }
    else if (c & 4) { this.id = (c & 2) ? 1 : -1; this.shiftEntry = c & 1; }
    else if (c & 2) { this.addr = 0; this.shift = 0; this.inCg = false; }
    else if (c & 1) { this.ddram.fill(32); this.addr = 0; this.shift = 0; this.id = 1; this.inCg = false; }
    this.version++;
  }
  // DDRAM: line 1 is addresses 0x00-0x27, line 2 is 0x40-0x67 (datasheet, Figure/Table "DDRAM address"); 0x28-0x3F do not exist
  slot(a) { return a < 0x28 ? a : a >= 0x40 && a < 0x68 ? a - 0x18 : -1; }
  step(a) { a = (a + this.id) & 0x7f; if (this.lines2) { if (this.id > 0 && a === 0x68) a = 0; if (this.id < 0 && a === 0x7f) a = 0x67; } else if (a >= 0x50) a = this.id > 0 ? 0 : 0x4f; return a; }
  data(d) {
    if (this.inCg) { this.cgram[this.addr & 63] = d; this.addr = (this.addr + this.id) & 63; }
    else { const s = this.slot(this.addr); if (s >= 0) this.ddram[s] = d; this.addr = this.step(this.addr); if (this.shiftEntry) this.shift = (this.shift + this.id + 40) % 40; }
    this.version++;
  }
  // text of line n (0/1), 16 chars, through the display shift
  line(n, cols = 16) {
    const out = [];
    for (let i = 0; i < cols; i++) out.push(this.ddram[n * 40 + ((i + this.shift) % 40)]);
    return out;
  }
}

function lcd1602(ctx, part) {
  const lcd = new HD44780(); part.state = { lcd };
  const data = (n) => { let v = 0; for (let i = 0; i < n; i++) if (ctx.has('D' + (8 - n + i)) && ctx.high('D' + (8 - n + i))) v |= 1 << i; return v; };
  const eightWired = ctx.has('D0') && ctx.has('D1') && ctx.has('D2') && ctx.has('D3');
  let hi = null;
  ctx.watch('E', lv => {
    if (lv) return;                                       // data is latched on the falling edge of E
    if (ctx.has('RW') && ctx.high('RW')) return;          // reads are not simulated (busy flag always clear)
    const rs = ctx.has('RS') && ctx.high('RS');
    if (eightWired) { const d = data(8); if (rs) lcd.data(d); else lcd.command(d); return; }
    const nib = data(4);                                  // D7..D4 only
    if (!lcd.bits4) {                                     // power-on state: 8-bit interface, one nibble = one command
      if (!rs && ((nib << 4) & 0x20) && !((nib << 4) & 0x10)) lcd.command(0x20 | 0);   // 0x2: switch to 4-bit
      return;
    }
    if (hi == null) { hi = nib; return; }
    const d = hi << 4 | nib; hi = null;
    if (rs) lcd.data(d); else lcd.command(d);
  });
  return {};
}

// the same panel behind a PCF8574 I2C backpack: handled by i2cLcd below via the TWI bus
// (kept out of this first parts table: needs the TWI slave, see README of the sim)

// ======================================================================================================================
// I2C: the MCU's TWI hardware talks to device objects { addr, write(byte) -> ack, read() -> byte, start(), stop() } that parts
// register with ctx.i2c(). A device only joins the bus if its SDA and SCL pins are wired to the board's SDA / SCL pins.
// ======================================================================================================================
class I2CBus {
  // twi: avr8js AVRTWI (uses eventHandler), or rp: an rp2040js RPI2C controller (uses on* callbacks); both expose completeStart/Connect/Write/Read/Stop
  constructor(sim, twi, rp, modes) {
    this.sim = sim; this.devs = new Map(); this.cur = null;
    this.hzScl = () => (twi && twi.sclFrequency) || 100000;      // bus clock for the instruments (the Pico model has no register to read: 100 kHz, arduino-pico's default)
    if (rp) {
      this.twi = rp;
      rp.onStart = () => this.start(); rp.onConnect = (a, m) => this.connectToSlave(a, m === modes.Write); rp.onWriteByte = v => this.writeByte(v);
      rp.onReadByte = ack => this.readByte(ack); rp.onStop = () => this.stop();
    } else { this.twi = twi; twi.eventHandler = this; }
  }
  start() { this.sim.emit('i2c', { bus: this, ev: 'start' }); this.cur = null; this.twi.completeStart(); }
  stop() { this.sim.emit('i2c', { bus: this, ev: 'stop' }); this.cur && this.cur.stop && this.cur.stop(); this.cur = null; this.twi.completeStop(); }
  connectToSlave(addr, write) { const d = this.devs.get(addr); this.sim.emit('i2c', { bus: this, ev: 'addr', addr, write, ack: !!d }); this.cur = d || null; if (d && d.start) d.start(write); this.twi.completeConnect(!!d); }
  writeByte(v) { const ok = this.cur ? this.cur.write(v) !== false : false; this.sim.emit('i2c', { bus: this, ev: 'wr', v, ack: ok }); this.twi.completeWrite(ok); }
  readByte(ack) { const v = this.cur ? this.cur.read() & 255 : 0xff; this.sim.emit('i2c', { bus: this, ev: 'rd', v, ack: !!ack }); this.twi.completeRead(v); }
}
const sameNet = (sim, a, b) => a >= 0 && b >= 0 && sim.rep[a] === sim.rep[b];

// SSD1306 128x(32|64) OLED, I2C 0x3C. Control byte: Co (bit 7) and D/C# (bit 6). GDDRAM is pages of 8 vertical pixels.
export class SSD1306 {
  constructor(w = 128, h = 32) {
    this.w = w; this.h = h; this.pages = h / 8; this.fb = new Uint8Array(w * this.pages); this.on = false; this.invert = false; this.contrast = 0x7f;
    this.mode = 0; this.col = 0; this.page = 0; this.colLo = 0; this.colHi = 0; this.colStart = 0; this.colEnd = w - 1; this.pgStart = 0; this.pgEnd = this.pages - 1;
    this.segRemap = false; this.comFlip = false; this.version = 0; this.ctl = null; this.pend = null; this.args = [];
  }
  start() { this.ctl = null; }   // a command and its argument bytes may come in separate transactions
  stop() { this.ctl = null; }
  read() { return 0; }     // status register reads are not modelled
  write(b) {
    if (this.ctl == null) { this.ctl = b; this.dc = !!(b & 0x40); this.co = !!(b & 0x80); return true; }
    if (this.dc) this.data(b); else this.cmd(b);
    if (this.co) this.ctl = null;      // Co = 1: every byte is preceded by its own control byte
    return true;
  }
  data(b) {
    this.fb[this.page * this.w + this.col] = b; this.version++;
    if (this.mode === 2) { this.col = (this.col + 1) % this.w; return; }              // page addressing: wraps inside the page
    if (this.col >= this.colEnd) { this.col = this.colStart; if (this.mode === 0) this.page = this.page >= this.pgEnd ? this.pgStart : this.page + 1; else this.page = this.page >= this.pgEnd ? this.pgStart : this.page + 1; }
    else this.col++;
  }
  cmd(b) {
    if (this.pend) { this.args.push(b); if (this.args.length >= this.pend.n) { this.pend.f(this.args); this.pend = null; this.args = []; } return; }
    const arg = (n, f) => { this.pend = { n, f }; this.args = []; };
    if (b === 0xae || b === 0xaf) { this.on = b === 0xaf; this.version++; }
    else if (b === 0xa6 || b === 0xa7) { this.invert = b === 0xa7; this.version++; }
    else if (b === 0x20) arg(1, a => { this.mode = a[0] & 3; });
    else if (b === 0x21) arg(2, a => { this.colStart = a[0]; this.colEnd = a[1]; this.col = a[0]; });
    else if (b === 0x22) arg(2, a => { this.pgStart = a[0]; this.pgEnd = a[1]; this.page = a[0]; });
    else if (b === 0x81) arg(1, a => { this.contrast = a[0]; this.version++; });
    else if ([0xd5, 0xa8, 0xd3, 0x8d, 0xda, 0xd9, 0xdb].includes(b)) arg(1, () => {});
    else if (b >= 0xb0 && b <= 0xb7) this.page = (b & 7) % this.pages;
    else if (b <= 0x0f) { this.colLo = b; this.col = (this.colHi << 4 | this.colLo) % this.w; }
    else if (b >= 0x10 && b <= 0x1f) { this.colHi = b & 15; this.col = (this.colHi << 4 | this.colLo) % this.w; }
    else if (b === 0xa0 || b === 0xa1) { this.segRemap = b === 0xa1; this.version++; }
    else if (b === 0xc0 || b === 0xc8) { this.comFlip = b === 0xc8; this.version++; }
    // 0x40-0x7f start line, 0xa4/a5 entire display on, scroll commands: ignored
  }
  // pixel (x, y) as a viewer of the module sees it
  pixel(x, y) {
    // the module is mounted so that the library's remap (0xA1) + COM scan decrement (0xC8) give an upright picture; without them it is rotated 180 degrees
    const sx = this.segRemap ? x : this.w - 1 - x, sy = this.comFlip ? y : this.h - 1 - y;
    const v = this.fb[(sy >> 3) * this.w + sx] >> (sy & 7) & 1;
    return this.invert ? !v : !!v;
  }
}

function oled(ctx, part) {
  const dev = new SSD1306(128, 32); part.state = { oled: dev };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(0x3c, dev);
  return {};
}

// MPU-6050: accelerometer 16384 LSB/g at +-2 g, gyro, temperature; registers per the datasheet register map (0x3B..0x48, 0x6B, 0x75).
function mpu6050(ctx, part) {
  part.state = { roll: 0, pitch: 0, temp: 25 };
  const regs = new Uint8Array(256); regs[0x6b] = 0x40; regs[0x75] = 0x68;
  const s16 = (v, o) => { v = Math.max(-32768, Math.min(32767, Math.round(v))); regs[o] = v >> 8 & 255; regs[o + 1] = v & 255; };
  const refresh = () => {
    const r = part.state.roll * Math.PI / 180, p = part.state.pitch * Math.PI / 180;   // board lying flat = +1 g on Z
    s16(-Math.sin(p) * 16384, 0x3b); s16(Math.sin(r) * Math.cos(p) * 16384, 0x3d); s16(Math.cos(r) * Math.cos(p) * 16384, 0x3f);
    s16((part.state.temp - 36.53) * 340, 0x41); s16(0, 0x43); s16(0, 0x45); s16(0, 0x47);
  };
  let ptr = 0, first = true; const addr = ctx.has('AD0') && ctx.high('AD0') ? 0x69 : 0x68;
  const dev = { start() { first = true; }, stop() {}, write(b) { if (first) { ptr = b; first = false; } else { if (ptr === 0x6b) regs[ptr] = b & 0x80 ? 0x40 : b; else regs[ptr] = b; /* DEVICE_RESET self-clears and restores the sleep default */ ptr = (ptr + 1) & 255; } return true; },
    read() { refresh(); const v = regs[ptr]; ptr = (ptr + 1) & 255; return v; } };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(addr, dev);
  part.controls.push({ id: 'roll', label: 'Roll (tilt left/right)', min: -90, max: 90, step: 1, unit: '°', value: 0, set: v => { part.state.roll = v; } });
  part.controls.push({ id: 'pitch', label: 'Pitch (tilt forward/back)', min: -90, max: 90, step: 1, unit: '°', value: 0, set: v => { part.state.pitch = v; } });
  return {};
}

// DS3231 RTC, 0x68: time registers in BCD (datasheet table 1); starts from the visitor's clock
function ds3231(ctx, part) {
  let offset = 0; part.state = { now: new Date() };
  const regs = new Uint8Array(0x13); regs[0x0e] = 0x1c; regs[0x0f] = 0;                  // OSF (lost power) clear
  const bcd = n => (Math.floor(n / 10) << 4) | (n % 10);
  const time = () => { const d = new Date(Date.now() + offset); part.state.now = d; return d; };
  const load = () => { const d = time(); regs[0] = bcd(d.getSeconds()); regs[1] = bcd(d.getMinutes()); regs[2] = bcd(d.getHours()); regs[3] = d.getDay() + 1; regs[4] = bcd(d.getDate()); regs[5] = bcd(d.getMonth() + 1); regs[6] = bcd(d.getFullYear() - 2000); regs[0x11] = 25; regs[0x12] = 0x40; };
  const unbcd = v => (v >> 4) * 10 + (v & 15);
  let ptr = 0, first = true, wrote = false;
  const dev = { start() { first = true; wrote = false; }, stop() { if (wrote) { const d = new Date(2000 + unbcd(regs[6]), unbcd(regs[5]) - 1, unbcd(regs[4]), unbcd(regs[2] & 0x3f), unbcd(regs[1]), unbcd(regs[0] & 0x7f)); offset = d - Date.now(); } },
    write(b) { if (first) { ptr = b; first = false; load(); } else { regs[ptr % 0x13] = b; ptr++; wrote = true; } return true; },
    read() { if (ptr <= 6) load(); const v = regs[ptr % 0x13]; ptr++; return v; } };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(0x68, dev);
  part.controls.push({ id: 'skip', label: 'Skip the clock ahead', kind: 'action', value: 'ahead', note: 'jumps the RTC forward 30 minutes (to reach an alarm time)', set: () => { offset += 30 * 60 * 1000; } });
  return {};
}

// PCF8574 8-bit I/O expander: its P0..P7 pins become real drivers, so an LCD wired to them (the usual I2C backpack) just works.
function pcf8574(ctx, part) {
  const st = part.state = { out: 0xff };
  for (let i = 0; i < 8; i++) ctx.drive('P' + i, { v: () => (st.out >> i & 1 ? ctx.vcc : 0), avg() { return this.v(); }, r: st.out >> i & 1 ? 20000 : 100, vhi: ctx.vcc, prio: 2 });
  const a = (ctx.has('A0') && ctx.high('A0') ? 1 : 0) | (ctx.has('A1') && ctx.high('A1') ? 2 : 0) | (ctx.has('A2') && ctx.high('A2') ? 4 : 0);
  const dev = { start() {}, stop() {}, write(b) { st.out = b; ctx.changed(); return true; }, read() { return st.out; } };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(0x20 | a, dev);
  return {};
}

// BME280 (Bosch datasheet BST-BME280-DS002, section 4.2.3 integer compensation). The part reports the temperature / humidity /
// pressure of its sliders: raw ADC values are found by inverting the datasheet's own compensation formulas for a fixed
// calibration set, so Adafruit's library computes back exactly the slider values.
const BME_CAL = { T: [27504, 26435, -1000], P: [36477, -10685, 3024, 2855, 140, -7, 15500, -14600, 6000], H1: 75, H2: 370, H3: 0, H4: 316, H5: 50, H6: 30 };
const bmeT = (adc, [T1, T2, T3]) => { const v1 = (((adc >> 3) - (T1 << 1)) * T2) >> 11; const v2 = (((((adc >> 4) - T1) * ((adc >> 4) - T1)) >> 12) * T3) >> 14; return v1 + v2; };   // t_fine
const bmeP = (adc, tf, c) => {
  const B = BigInt; let v1 = B(tf) - 128000n, v2 = v1 * v1 * B(c[5]); v2 += (v1 * B(c[4])) << 17n; v2 += B(c[3]) << 35n;
  v1 = ((v1 * v1 * B(c[2])) >> 8n) + ((v1 * B(c[1])) << 12n); v1 = (((1n << 47n) + v1) * B(c[0])) >> 33n; if (v1 === 0n) return 0;
  let p = 1048576n - B(adc); p = (((p << 31n) - v2) * 3125n) / v1; v1 = (B(c[8]) * (p >> 13n) * (p >> 13n)) >> 25n; v2 = (B(c[7]) * p) >> 19n;
  p = ((p + v1 + v2) >> 8n) + (B(c[6]) << 4n); return Number(p) / 256;
};
const bmeH = (adc, tf) => {
  const C = BME_CAL; let v = tf - 76800;
  v = (((((adc << 14) - (C.H4 << 20) - (C.H5 * v)) + 16384) >> 15) * (((((((v * C.H6) >> 10) * (((v * C.H3) >> 11) + 32768)) >> 10) + 2097152) * C.H2 + 8192) >> 14));
  v = v - (((((v >> 15) * (v >> 15)) >> 7) * C.H1) >> 4); v = v < 0 ? 0 : v; v = v > 419430400 ? 419430400 : v; return (v >> 12) / 1024;
};
const bisect = (f, lo, hi, target, up) => { while (lo < hi) { const m = (lo + hi) >> 1; if ((f(m) < target) === up) lo = m + 1; else hi = m; } return lo; };
function bme280(ctx, part, chipId = 0x60) {      // chipId 0x58 = BMP280 (same registers and compensation, no humidity)
  part.state = { t: 22.5, h: 45, p: 1013 };
  const regs = new Uint8Array(256); regs[0xd0] = chipId; regs[0xf3] = 0; regs[0xf2] = 0; regs[0xf4] = 0; regs[0xf5] = 0;
  const w16 = (o, v) => { regs[o] = v & 255; regs[o + 1] = (v >> 8) & 255; };
  const C = BME_CAL; C.T.forEach((v, i) => w16(0x88 + i * 2, v)); C.P.forEach((v, i) => w16(0x8e + i * 2, v));
  regs[0xa1] = C.H1; w16(0xe1, C.H2); regs[0xe3] = C.H3; regs[0xe4] = C.H4 >> 4; regs[0xe5] = (C.H4 & 15) | ((C.H5 & 15) << 4); regs[0xe6] = C.H5 >> 4; regs[0xe7] = C.H6;
  const refresh = () => {
    const tC = part.state.t, tadc = bisect(a => bmeT(a, C.T), 0, 1048575, Math.round(tC * 5120 - 25.6), true);
    const tf = bmeT(tadc, C.T), padc = bisect(a => -bmeP(a, tf, C.P), 0, 1048575, -part.state.p * 100, true), hadc = bisect(a => bmeH(a, tf), 0, 65535, part.state.h, true);
    regs[0xfa] = tadc >> 12 & 255; regs[0xfb] = tadc >> 4 & 255; regs[0xfc] = (tadc & 15) << 4;
    regs[0xf7] = padc >> 12 & 255; regs[0xf8] = padc >> 4 & 255; regs[0xf9] = (padc & 15) << 4;
    regs[0xfd] = hadc >> 8; regs[0xfe] = hadc & 255;
  };
  let ptr = 0, first = true, fresh = false;
  const dev = { start() { first = true; }, stop() {}, write(b) { if (first) { ptr = b; first = false; fresh = true; } else { if (ptr === 0xe0 && b === 0xb6) regs[0xf4] = regs[0xf2] = regs[0xf5] = 0; else if (ptr >= 0xf2 && ptr <= 0xf5) regs[ptr] = b; ptr++; } return true; },
    read() { if (fresh && ptr >= 0xf7 && ptr <= 0xfe) refresh(); fresh = false; const v = regs[ptr]; ptr++; return v; } };
  const a = ctx.has('SDO') && !ctx.high('SDO') ? 0x76 : 0x77;     // SDO tied low selects 0x76; the Adafruit board pulls it high
  const bus = ctx.i2cBus(['SDI', 'SDA'], ['SCK', 'SCL']); if (bus) bus.devs.set(a, dev);
  part.controls.push({ id: 't', label: 'Temperature', min: -20, max: 60, step: 0.5, unit: '°C', value: 22.5, set: v => { part.state.t = v; } });
  if (chipId === 0x60) part.controls.push({ id: 'h', label: 'Humidity', min: 5, max: 95, step: 1, unit: '%', value: 45, set: v => { part.state.h = v; } });
  part.controls.push({ id: 'p', label: 'Pressure', min: 950, max: 1050, step: 1, unit: 'hPa', value: 1013, set: v => { part.state.p = v; } });
  return {};
}

// ---- DHT22 / AM2302 single-wire protocol (timings from the datasheet: start >= 1 ms low, 80 us low + 80 us high reply,
// then 40 bits of 50 us low + 26-28 us (0) or 70 us (1) high, then 50 us low and release) ----
function dht22(ctx, part, kind = 22) {          // kind 11: the DHT11 sends whole numbers (RH 20-90 %, 0-50 °C), same wire protocol and timings
  part.state = { t: 24, h: 45 };
  let out = null;                                         // null = released, 0 / vcc = driven
  ctx.drive('DATA', { v: () => out, avg() { return out; }, r: 100, prio: 2 });
  let fall = null, busy = false;
  const set = v => { out = v; ctx.changed(); };
  const frame = () => {
    const h = Math.round(part.state.h * 10), t = Math.round(Math.abs(part.state.t) * 10) | (part.state.t < 0 ? 0x8000 : 0);
    const b = kind === 11 ? [Math.round(part.state.h), 0, Math.round(part.state.t), 0] : [h >> 8, h & 255, t >> 8, t & 255]; b.push((b[0] + b[1] + b[2] + b[3]) & 255);
    return b.flatMap(x => [7, 6, 5, 4, 3, 2, 1, 0].map(i => x >> i & 1));
  };
  ctx.watch('DATA', (lv, c) => {
    if (busy) return;
    if (!lv) { fall = c; return; }
    if (fall == null) return;
    const low = (c - fall) / ctx.hz * 1e6; fall = null;
    if (low < 800) return;                                // too short to be a start signal
    busy = true;
    const steps = [[30, 0], [80, ctx.vcc], [80, null]];   // [duration us, level AFTER waiting], built below
    let t = 30; const ev = [[t, 0]]; t += 80; ev.push([t, ctx.vcc]); t += 80;
    for (const bit of frame()) { ev.push([t, 0]); t += 50; ev.push([t, ctx.vcc]); t += bit ? 70 : 27; }
    ev.push([t, 0]); t += 50; ev.push([t, null]);
    for (const [at, lvl] of ev) ctx.after(ctx.us(at), () => { set(lvl); if (at === t) busy = false; });
  });
  part.controls.push(kind === 11 ? { id: 't', label: 'Temperature', min: 0, max: 50, step: 1, unit: '°C', value: 24, note: 'DHT11 range 0 to 50 °C, whole degrees', set: v => { part.state.t = v; } } : { id: 't', label: 'Temperature', min: -40, max: 80, step: 0.5, unit: '°C', value: 24, set: v => { part.state.t = v; } });
  part.controls.push(kind === 11 ? { id: 'h', label: 'Humidity', min: 20, max: 90, step: 1, unit: '%', value: 45, note: 'DHT11 range 20 to 90 % RH, whole percent', set: v => { part.state.h = v; } } : { id: 'h', label: 'Humidity', min: 0, max: 100, step: 1, unit: '%', value: 45, set: v => { part.state.h = v; } });
  return { vis: () => ({ text: part.state.t + ' °C  ' + part.state.h + ' %' }) };
}

// ---- rotary encoder (mechanical, EC11 style): contacts A and B each close to C in quadrature, four phases per detent ----
function rotaryEncoder(ctx, part) {
  part.state = { pos: 0, detent: 0, phase: 0, pressed: false };
  const sa = ctx.switchOf('A', 'C'), sb = ctx.switchOf('B', 'C'), sw = ctx.has('SW1') && ctx.has('SW2') ? ctx.switchOf('SW1', 'SW2') : () => {};
  const PH = [[0, 0], [1, 0], [1, 1], [0, 1]];        // clockwise: A closes first, then B, then A opens, then B opens
  const apply = () => { const [a, b] = PH[part.state.phase & 3]; sa(!!a); sb(!!b); };
  let queue = 0, busy = false;
  const pump = () => {
    if (busy || !queue) return; busy = true;
    const dir = Math.sign(queue); let n = 0;
    const next = () => { part.state.phase = (part.state.phase + dir + 4) & 3; apply(); if (++n < 4) ctx.after(ctx.us(1500), next); else { queue -= dir; part.state.detent += dir; busy = false; pump(); } };
    next();
  };
  const set = v => { part.state.pos = v; const target = Math.round(v * 20); queue = target - part.state.detent; pump(); };
  part.controls.push({ id: 'push', label: 'Push the shaft', kind: 'toggle', value: false, set: v => { part.state.pressed = !!v; sw(!!v); } });
  return { interact: { kind: 'knob', get: () => part.state.pos, set }, status: () => 'encoder detents: ' + part.state.detent };
}

// ---- ULN2003A (7 open-collector sinks) and the 28BYJ-48 stepper behind it ----
function uln2003(ctx, part) {
  for (let i = 1; i <= 7; i++) if (ctx.has('IN' + i) || ctx.has('OUT' + i)) ctx.drive('OUT' + i, { v: () => (ctx.has('IN' + i) && ctx.high('IN' + i) ? 0.2 : null), avg() { return this.v(); }, r: 1, prio: 2 });
  part.state = {};
}
function stepper28byj(ctx, part) {
  const RING = { BLUE: 0, PINK: 90, YELLOW: 180, ORANGE: 270 };          // windings: BLUE/YELLOW and PINK/ORANGE (RED is the centre tap)
  part.state = { deg: 0, field: null, steps: 0 };
  const live = Object.keys(RING).filter(c => ctx.has(c));
  const redV = () => (ctx.has('RED') ? ctx.sim.thev(ctx.node('RED'))?.v ?? null : null);
  // each coil end is pulled up to the centre tap through its winding unless the ULN2003 sinks it
  for (const c of live) ctx.drive(c, { weak: true, v: () => redV(), avg() { return this.v(); }, r: 50 });
  const update = () => {
    let x = 0, y = 0;
    for (const c of live) { const tv = ctx.sim.thev(ctx.node(c)); const r = redV(); if (tv && r != null && r - tv.v > 2.5) { x += Math.cos(RING[c] * Math.PI / 180); y += Math.sin(RING[c] * Math.PI / 180); } }
    if (Math.abs(x) < 1e-6 && Math.abs(y) < 1e-6) return;
    const ang = Math.atan2(y, x) * 180 / Math.PI;
    if (part.state.field != null) { let d = ang - part.state.field; while (d > 180) d -= 360; while (d <= -180) d += 360; part.state.deg += d * (0.703 / 360); part.state.steps += Math.round(d / 45); }
    part.state.field = ang;
  };
  for (const c of live) ctx.watch(c, () => update());
  return { status: () => `shaft ${part.state.deg.toFixed(1)} deg, ${part.state.steps} half-steps` };
}
// Coil changes are caught the moment they happen (watchers), so fast stepping is counted exactly.

// ---- WS2812B: decode the 800 kHz bit stream by timing high pulses (a 0 is about 0.4 us high, a 1 about 0.8 us, datasheet) ----
function ws2812(ctx, part) {
  part.state = { rgb: [0, 0, 0] };
  let rise = 0, bits = 0, acc = 0, lastEdge = 0; const thr = ctx.hz * 0.6e-6;
  ctx.watch('DIN', (lv, t) => {
    if (lv) { if (t - lastEdge > ctx.hz * 50e-6) { bits = 0; acc = 0; } rise = t; lastEdge = t; return; }
    lastEdge = t; acc = (acc << 1) | ((t - rise) > thr ? 1 : 0); bits++;
    if (bits === 24) { part.state.rgb = [acc >> 8 & 255, acc >> 16 & 255, acc & 255].map(v => v / 255); bits = 24; acc = 0; bits = 25; }   // GRB order; later bits belong to the next pixel in a chain
  });
  return {};
}

// ---- TSOP38238 IR receiver: output idles high; buttons send a 38 kHz NEC frame (shown demodulated: low = burst) ----
const NEC_KEYS = { 'CH-': 0x45, 'CH': 0x46, 'CH+': 0x47, 'PREV': 0x44, 'NEXT': 0x40, 'PLAY': 0x43, 'VOL-': 0x07, 'VOL+': 0x15, 'EQ': 0x09, '0': 0x16, '1': 0x0c, '2': 0x18, '3': 0x5e, '4': 0x08, '5': 0x1c, '6': 0x5a, '7': 0x42, '8': 0x52, '9': 0x4a };
function tsop(ctx, part, pin = 'OUT') {
  let out = ctx.vcc; part.state = { sent: '' };
  ctx.drive(pin, { v: () => out, avg() { return out; }, r: 100, prio: 2 });
  const send = cmd => {
    const addr = 0x00, bytes = [addr, addr ^ 255, cmd, cmd ^ 255]; let t = 0; const ev = [];
    const mark = us => { ev.push([t, 0]); t += us; ev.push([t, ctx.vcc]); };
    mark(9000); t += 4500;
    for (const b of bytes) for (let i = 0; i < 8; i++) { mark(562); t += (b >> i & 1) ? 1687 : 562; }
    mark(562);
    part.state.sent = '0x' + cmd.toString(16).padStart(2, '0');
    for (const [at, lvl] of ev) ctx.after(ctx.us(at + 1), () => { out = lvl; ctx.changed(); });
  };
  for (const [k, v] of Object.entries(NEC_KEYS)) part.controls.push({ id: 'k' + k, label: k, kind: 'action', group: 'IR remote (NEC, address 0x00; codes of the common 21-key mini remote)', set: () => send(v) });
  return { status: () => part.state.sent ? 'IR sent ' + part.state.sent : '' };
}

// ---- DS18B20 on a 1-Wire bus (datasheet: reset/presence, ROM commands 0xF0/0x33/0xCC/0x55, 0x44 convert, 0xBE read scratchpad) ----
const crc8 = bytes => { let c = 0; for (const b of bytes) { let x = b; for (let i = 0; i < 8; i++) { const m = (c ^ x) & 1; c >>= 1; if (m) c ^= 0x8c; x >>= 1; } } return c; };
function ds18b20(ctx, part) {
  part.state = { t: 22.5 };
  const rom = [0x28, 0x12, 0x34, 0x56, 0x78, 0x9a, 0xbc]; rom.push(crc8(rom));
  let drive = null, fall = 0, state = 'idle', byte = 0, nbits = 0, cmdBuf = 0, readBits = null, rIdx = 0, searchBit = 0, searchStage = 0, scratch = null, matched = false, mi = 0;
  ctx.drive('DQ', { v: () => drive, avg() { return drive; }, r: 50, prio: 2 });
  let ownEdges = 0;                                               // our own pulls show up as watcher events too: skip them
  const pull = us => { ownEdges += 2; drive = 0; ctx.changed(); ctx.after(ctx.us(us), () => { drive = null; ctx.changed(); }); };
  const romBit = i => rom[i >> 3] >> (i & 7) & 1;
  const makeScratch = () => { const raw = Math.round(part.state.t * 16) & 0xffff; const s = [raw & 255, raw >> 8, 0x4b, 0x46, 0x7f, 0xff, 0x0c, 0x10]; s.push(crc8(s)); return s; };
  const startRead = (bits) => { readBits = bits; rIdx = 0; };
  ctx.watch('DQ', (lv, t) => {
    if (ownEdges > 0) { ownEdges--; return; }
    if (!lv) { fall = t; return; }
    const low = (t - fall) / ctx.hz * 1e6;
    if (low >= 400) {                                              // reset pulse: answer with a presence pulse
      state = 'cmd'; nbits = 0; byte = 0; readBits = null; matched = false; ctx.after(ctx.us(30), () => pull(120)); return;
    }
    // a time slot: low < ~15 us is a '1' write or a read slot, longer is a '0' write
    if (readBits) {                                                // master read slot: device drives the bit
      const b = readBits[rIdx++]; if (b === 0) ctx.after(ctx.us(1), () => pull(25));
      if (rIdx >= readBits.length) { const done = readBits.onDone; readBits = null; done && done(); }
      return;
    }
    if (state === 'search') {                                      // search ROM: per bit the device sends bit, then its complement, then reads the master's choice
      if (searchStage === 0 || searchStage === 1) {
        const b = romBit(searchBit); const out = searchStage === 0 ? b : 1 - b;
        if (out === 0) ctx.after(ctx.us(1), () => pull(25));
        searchStage++; return;
      }
      const wbit = low < 15 ? 1 : 0;
      if (wbit !== romBit(searchBit)) { state = 'idle'; return; }    // not selected: drop off the bus
      searchStage = 0; searchBit++; if (searchBit >= 64) { state = 'cmd'; nbits = 0; byte = 0; matched = true; }
      return;
    }
    const bit = low < 15 ? 1 : 0; byte |= bit << nbits; nbits++;
    if (nbits < 8) return;
    const v = byte; nbits = 0; byte = 0;
    if (state === 'match') { if (v === rom[mi]) { mi++; if (mi >= 8) { state = 'cmd'; matched = true; } } else state = 'idle'; return; }
    if (state === 'cmd' && !matched) {
      if (v === 0xcc) { matched = true; return; }
      if (v === 0x55) { state = 'match'; mi = 0; return; }
      if (v === 0xf0) { state = 'search'; searchBit = 0; searchStage = 0; return; }
      if (v === 0x33) { startRead(rom.flatMap(b => [0, 1, 2, 3, 4, 5, 6, 7].map(i => b >> i & 1))); return; }
      state = 'idle'; return;
    }
    if (state === 'cmd' && matched) {
      if (v === 0x44) { scratch = makeScratch(); return; }          // convert T: the result is ready at once in this model
      if (v === 0xbe) { const s = scratch || makeScratch(); startRead(s.flatMap(b => [0, 1, 2, 3, 4, 5, 6, 7].map(i => b >> i & 1))); return; }
      if (v === 0x4e) { return; }
      state = 'idle';
    }
  });
  part.controls.push({ id: 't', label: 'Temperature', min: -55, max: 125, step: 0.25, unit: '°C', value: 22.5, set: v => { part.state.t = v; scratch = makeScratch(); } });
  return {};
}

// ---- SparkFun Qwiic joystick (0x20) and keypad (0x4B). Register maps are the enums in SparkFun's own Arduino libraries
// (SparkFun_Qwiic_Joystick_Arduino_Library.h / SparkFun_Qwiic_Keypad_Arduino_Library.h, which these sketches compile against). ----
function simpleI2c(ctx, addr, onWrite, onRead) {
  let ptr = 0, first = true;
  const dev = { start() { first = true; }, stop() {}, write(b) { if (first) { ptr = b; first = false; } else { onWrite(ptr, b); ptr++; } return true; }, read() { const v = onRead(ptr); ptr++; return v; } };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(addr, dev);
}
function qwiicJoystick(ctx, part) {
  part.state = { x: 512, y: 512, down: false, clicked: false };
  const regs = { 0x00: 0x5e, 0x01: 1, 0x02: 1 };
  simpleI2c(ctx, 0x20, (r, v) => { if (r === 0x08) part.state.clicked = !!v; }, r => {
    const s = part.state; const x = Math.round(s.x) << 6, y = Math.round(s.y) << 6;
    switch (r) { case 0x03: return x >> 8; case 0x04: return x & 255; case 0x05: return y >> 8; case 0x06: return y & 255; case 0x07: return s.down ? 0 : 1; case 0x08: { const c = s.clicked; s.clicked = false; return c ? 1 : 0; } default: return regs[r] ?? 0; }
  });
  part.controls.push({ id: 'x', label: 'Stick left-right', min: 0, max: 1023, step: 1, unit: '', value: 512, set: v => { part.state.x = v; } });
  part.controls.push({ id: 'y', label: 'Stick up-down', min: 0, max: 1023, step: 1, unit: '', value: 512, set: v => { part.state.y = v; } });
  part.controls.push({ id: 'b', label: 'Press the stick', kind: 'toggle', value: false, set: v => { part.state.down = !!v; if (v) part.state.clicked = true; } });
  return {};
}
function qwiicKeypad(ctx, part) {
  part.state = { fifo: [], button: 0 };
  simpleI2c(ctx, 0x4b, (r, v) => { if (r === 6 && (v & 1)) part.state.button = part.state.fifo.shift() || 0; },
    r => (r === 0 ? 0x4b : r === 1 ? 1 : r === 2 ? 1 : r === 3 ? part.state.button : 0));
  for (const k of ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']) part.controls.push({ id: 'k' + k, label: k, kind: 'action', group: 'Keypad', set: () => part.state.fifo.push(k.charCodeAt(0)) });
  return {};
}
// ---- VL53L0X time-of-flight ranger, 0x29. The register behaviour here is just what ST's API (inside Adafruit_VL53L0X) polls
// during begin() and a single-shot ranging: model id 0xEE at 0xC0, handshake bits, GPIO status (0x13), 12-byte result block at 0x14. ----
// NVM words the API reads: 0x6B reference SPAD count (12) and type (aperture), 0x24/0x25 the good-SPAD map (all good)
const NVM = { 0x6b: 0x00008c00, 0x24: 0xffffffff, 0x25: 0xffff0000 };
function vl53l0x(ctx, part) {
  part.state = { mm: 400 };
  const regs = new Uint8Array(256); regs[0xc0] = 0xee; regs[0xc1] = 0xaa; regs[0xc2] = 0x10; regs[0x83] = 1; regs[0x92] = 0x8c; regs[0x91] = 0x3c; regs[0x13] = 0;
  for (let i = 0; i < 6; i++) regs[0xb0 + i] = 0xff;
  let ptr = 0, first = true;
  const result = () => { const mm = Math.round(part.state.mm); regs[0x14] = mm > 1200 ? 0x30 : 0x58; regs[0x1e] = mm >> 8 & 255; regs[0x1f] = mm & 255; regs[0x16] = 0; regs[0x17] = 100; regs[0x1a] = 0; regs[0x1b] = 0x20; };
  const dev = { start() { first = true; }, stop() {}, write(b) { if (first) { ptr = b; first = false; } else { regs[ptr] = ptr === 0 ? b & 0xfe : b; if (ptr === 0x0b) regs[0x13] = 0;   // SYSRANGE_START bit 0 self-clears once the measurement starts
         if (ptr === 0x00 && (b & 1)) { regs[0x13] = 0x04; result(); } ptr++; } return true; },
    read() {
      if (ptr === 0x14) result();
      let v = ptr === 0x83 ? 1 : regs[ptr];
      // NVM window: the API selects a word with 0x94 and reads it back big-endian from 0x90..0x93 (get_info_from_device)
      if (ptr >= 0x90 && ptr <= 0x93 && NVM[regs[0x94]] != null) v = NVM[regs[0x94]] >>> (24 - 8 * (ptr - 0x90)) & 255;
      ptr++; return v;
    } };   // 0x83: the handshake bit the API polls until it reads non-zero
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(0x29, dev);
  part.controls.push({ id: 'mm', label: 'Distance', min: 30, max: 1500, step: 5, unit: 'mm', value: 400, note: 'the sensor reports "out of range" above about 1.2 m', set: v => { part.state.mm = v; } });
  return {};
}
// ---- INA219 current / power monitor, 0x40 (datasheet register map: 0x01 shunt voltage 10 uV/LSB, 0x02 bus voltage 4 mV/LSB in bits 15:3,
// 0x03 power, 0x04 current = shunt x calibration / 4096, 0x05 calibration). The module's 0.1 ohm shunt turns load current into shunt voltage. ----
function ina219(ctx, part) {
  part.state = { v: 5, ma: 120 };
  const reg = { 0x00: 0x399f, 0x05: 0 }; let ptr = 0, first = true, hi = true;
  const s16 = v => (v < 0 ? v + 65536 : v) & 0xffff;
  const val = r => {
    const shunt = Math.round(part.state.ma * 0.1 / 0.01), bus = Math.round(part.state.v / 0.004) << 3, cal = reg[0x05] || 0;
    const cur = Math.trunc(shunt * cal / 4096);
    if (r === 1) return s16(shunt); if (r === 2) return bus & 0xffff; if (r === 4) return s16(cur);
    if (r === 3) return Math.trunc(cur * (bus >> 3) / 5000) & 0xffff; return reg[r] ?? 0;
  };
  let pend = [];
  const dev = { start() { first = true; hi = true; pend = []; }, stop() {}, write(b) {
      if (first) { ptr = b; first = false; return true; }
      pend.push(b); if (pend.length === 2) { reg[ptr] = pend[0] << 8 | pend[1]; if (ptr === 0 && reg[0] & 0x8000) { reg[0] = 0x399f; } pend = []; } return true; },
    read() { const v = val(ptr); const b = hi ? v >> 8 : v & 255; if (!hi) { /* pointer stays: the library re-selects the register */ } hi = !hi; return b; } };
  const bus = ctx.i2cBus(['SDA'], ['SCL']); if (bus) bus.devs.set(0x40, dev);
  part.controls.push({ id: 'v', label: 'Bus voltage', min: 0, max: 26, step: 0.1, unit: 'V', value: 5, set: v => { part.state.v = v; } });
  part.controls.push({ id: 'ma', label: 'Load current', min: -400, max: 3200, step: 5, unit: 'mA', value: 120, set: v => { part.state.ma = v; } });
  return {};
}

// ---- registry: component id -> behaviour ----
export const PERIPHERALS = {
  'led-5mm': led('red'),
  'rgb-led': rgbLed,
  'push-button': pushButton,
  'potentiometer': pot,
  '74hc595': shift595,
  'seven-segment-5161as': sevenSeg,
  'servo-sg90': servo,
  'seeed-grove-buzzer': buzzer,
  'speaker-40mm-8ohm': (ctx, part) => buzzer(ctx, part, 'T1'),   // a bare speaker driven by tone(): T1 on the pin, T2 on GND
  'hc-sr501': digitalToggle('OUT', 'Motion seen (OUT goes HIGH)', true),
  'hc-sr04': hcsr04,
  'lcd-1602': lcd1602,
  'dht22': dht22,
  'ina219': ina219,
  'vl53l0x': vl53l0x,
  'sparkfun-qwiic-joystick': qwiicJoystick,
  'sparkfun-qwiic-keypad': qwiicKeypad,
  'rotary-encoder': rotaryEncoder,
  'uln2003a': uln2003,
  'stepper-28byj48': stepper28byj,
  'ws2812b': ws2812,
  'tsop38238': tsop,
  'ds18b20': ds18b20,
  'adafruit-oled-128x32-i2c': oled,
  'mpu6050': mpu6050,
  'ds3231': ds3231,
  'pcf8574': pcf8574,
  'bme280': bme280,
  'dc10ewa-bar-graph': barGraph,
  'tmp36': analogSensor('VOUT', 'Temperature', -40, 125, 1, '°C', 25, (t) => 0.5 + t / 100, 'TMP36: 10 mV per °C, 500 mV at 0 °C (datasheet)'),
  'seeed-grove-light-sensor': analogSensor('SIG', 'Light', 0, 100, 1, '%', 50, (x, vcc) => vcc * (0.04 + 0.9 * x / 100), 'relative scale: the real output depends on the LDR and divider'),
  'dfrobot-sound-sensor': analogSensor('A', 'Sound level', 0, 100, 1, '%', 20, (x, vcc) => vcc * (0.1 + 0.8 * x / 100), 'relative scale'),
  'dfrobot-gravity-digital-relay': (ctx, part) => { part.state = { on: false }; ctx.watch('D', lv => { part.state.on = lv; }); part.state.on = ctx.high('D'); },
  'dfrobot-capacitive-soil-sen0193': analogSensor('SIG', 'Soil moisture', 0, 100, 1, '%', 40, (x, vcc) => vcc * (0.88 - 0.52 * x / 100), 'relative scale: a capacitive probe reads lower when wetter'),
  'sparkfun-soil-moisture': analogSensor('SIG', 'Soil moisture', 0, 100, 1, '%', 40, (x, vcc) => vcc * (0.05 + 0.85 * x / 100), 'relative scale'),
  'dfrobot-pir-motion-sen0018': digitalToggle('OUT', 'Motion seen (output goes LOW, SEN0018 wiki)', false),
  'seeed-grove-touch': digitalToggle('SIG', 'Touched', true, true),
};
// the second table of models: sim-parts.js builds on these helpers, passed in so the two files do not import each other
Object.assign(PERIPHERALS, makeParts({ dht22, analogSensor, digitalToggle, buzzer, led, ledDrive, LED_VF, servo, tsop, bme280, simpleI2c, HD44780, SSD1306, crc8, ohms: OHM }));
