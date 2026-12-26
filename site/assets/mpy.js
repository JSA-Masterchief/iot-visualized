// MicroPython on the simulated Raspberry Pi Pico. The official MicroPython RP2040 firmware (site/mpy/, MIT) boots on rp2040js; the
// visitor's script is typed into its own REPL over the emulated USB serial port using MicroPython's "raw REPL" protocol
// (the one mpremote and Thonny use): Ctrl-A, the code, Ctrl-D -> "OK", the program's output, 0x04, the error text, 0x04.
// Output goes to the serial monitor as it arrives; a traceback is parsed so the editor can mark the line.
//
//   const run = new MpyRunner(sim)          // sim: a Sim built with firmware { url: <.uf2>, fmt: 'uf2', mcu: 'rp2040' }
//   const r = await run.run(code)           // resolves when the script ends or fails: { ok, error: { line, type, message, text } | null, stopped }
//   run.stop()  (Ctrl-C)     run.state: 'boot' | 'idle' | 'running' | 'closing'
// sim.reset() reboots the board (the runner notices) and the next run() waits for the REPL prompt again.

export const MPY_VERSION = 'v1.29.0';
export const MPY_UF2 = 'RPI_PICO-20260824-v1.29.0.uf2';

// UF2 (Microsoft's USB flashing format): 512-byte blocks, magic words, target address at +12, payload size at +16, payload at +32.
export function uf2ToFlash(bytes, flashBase = 0x10000000, max = 16 * 1024 * 1024) {
  const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength), blocks = [];
  let top = 0;
  for (let o = 0; o + 512 <= bytes.length; o += 512) {
    if (dv.getUint32(o, true) !== 0x0a324655 || dv.getUint32(o + 4, true) !== 0x9e5d5157 || dv.getUint32(o + 508, true) !== 0x0ab16f30) continue;
    const addr = dv.getUint32(o + 12, true) - flashBase, n = dv.getUint32(o + 16, true);
    if (addr < 0 || addr + n > max || n > 476) continue;                         // not flash (or malformed): skip
    blocks.push([addr, o + 32, n]); top = Math.max(top, addr + n);
  }
  if (!blocks.length) throw new Error('not a UF2 file for the RP2040');
  const out = new Uint8Array(top).fill(0xff);
  for (const [a, o, n] of blocks) out.set(bytes.subarray(o, o + n), a);
  return out;
}

// "File "<stdin>", line 5, in <module>\nNameError: ..." -> { line, type, message }. The last <stdin> frame is the innermost line of the visitor's script.
export function parseTraceback(text) {
  const t = String(text || '').replace(/\r/g, '').trim(); if (!t) return null;
  let line = 0, m; const re = /File "<stdin>", line (\d+)/g;
  while ((m = re.exec(t))) line = +m[1];
  const last = t.split('\n').filter(Boolean).pop() || t, kv = /^([A-Za-z_][\w.]*)(?::\s*(.*))?$/.exec(last);
  return { line, type: kv ? kv[1] : 'Error', message: kv ? (kv[2] || kv[1]) : last, text: t };
}

const CTRL_A = 1, CTRL_B = 2, CTRL_C = 3, CTRL_D = 4;

export class MpyRunner {
  constructor(sim) {
    this.sim = sim; this.q = []; this.job = null; this.onState = null; this.onResult = null; this.onStart = null; this.lastCode = null; this.autorun = true; this.skip = false;
    sim.serialTap = b => { this.rx(b); return true; };
    this.lis = type => { if (type === 'reset') { this.rebooted(); if (!this.skip && this.autorun && this.lastCode != null) this.exec(this.lastCode); } };   // Reset = power-cycle: main.py runs again
    this.lastFrame = performance.now();
    this.frame = () => { this.lastFrame = performance.now(); this.pump(); };
    sim.listeners.push(this.lis); sim.onFrame.push(this.frame);
    // the pages only step the sim while the 3D view is on screen; a script keeps running (and printing) while the visitor reads the editor below it
    this.timer = setInterval(() => { if (sim.running && performance.now() - this.lastFrame > 300) sim.frame(50); }, 50);
    this.rebooted();
  }
  rebooted() {
    this.state = 'boot'; this.tail = ''; this.q = []; this.utf = []; this.stdout = ''; this.stderr = '';
    if (this.job && !this.job.done) this.finish({ ok: false, stopped: true, error: null, rebooted: true });
    // MicroPython prints its banner at boot, before anyone has opened the USB serial port; a terminal sends Enter once connected to get the prompt
    if (this.sim.mcu) this.sim.mcu.cdc.onDeviceConnected = () => this.sendNow([13]);
  }
  set(state) { this.state = state; this.onState && this.onState(state); }
  // bytes the REPL protocol uses are swallowed; program output is decoded as UTF-8 and shown in the serial monitor
  show(b) {
    const u = this.utf;
    if (b < 0x80 && !u.length) return this.sim.serialByte(b);
    if (b >= 0xc0) { u.length = 0; u.push(b); } else if (u.length) u.push(b); else return this.sim.serialByte(b);
    const need = u[0] >= 0xf0 ? 4 : u[0] >= 0xe0 ? 3 : 2;
    if (u.length >= need) { const cp = new TextDecoder().decode(new Uint8Array(u)); u.length = 0; for (const ch of cp) this.sim.serialByte(ch.codePointAt(0)); }
  }
  rx(b) {
    const s = this.state, j = this.job;
    if (s === 'boot' || s === 'idle') {                                        // banner, prompt, whatever the visitor types into the REPL
      this.show(b); this.tail = (this.tail + String.fromCharCode(b)).slice(-4);
      if (this.tail === '>>> ' && s === 'boot') { this.set('idle'); if (j && j.waiting) { j.waiting = false; this.start(); } }
    } else if (s === 'enter') {                                                // after Ctrl-A: "raw REPL; CTRL-B to exit\r\n>"
      this.tail = (this.tail + String.fromCharCode(b)).slice(-40);
      if (/raw REPL; CTRL-B to exit\r\n>$/.test(this.tail)) { this.tail = ''; this.send(this.code + '\x04'); this.set('sent'); }
    } else if (s === 'sent') {                                                 // "OK" acknowledges Ctrl-D
      this.tail = (this.tail + String.fromCharCode(b)).slice(-2);
      if (this.tail === 'OK') { this.tail = ''; this.set('running'); this.stdout = ''; this.stderr = ''; this.show(10); j && j.onStart && j.onStart(); }
    } else if (s === 'running') {                                              // stdout until 0x04, then stderr until 0x04
      if (b === CTRL_D) this.set('error'); else { this.stdout += String.fromCharCode(b); this.show(b); }
    } else if (s === 'error') {
      if (b === CTRL_D) { this.set('closing'); this.tail = ''; this.q.length = 0; this.sendNow([CTRL_B]); } else { this.stderr += String.fromCharCode(b); this.show(b); }
    } else if (s === 'closing') {                                              // Ctrl-B prints the banner again: swallow it, keep the prompt
      this.tail = (this.tail + String.fromCharCode(b)).slice(-4);
      if (this.tail === '>>> ') {
        this.tail = ''; this.set('idle'); for (const ch of '\r\n>>> ') this.sim.serialByte(ch.charCodeAt(0));
        const err = parseTraceback(this.stderr);
        const stopped = !!err && err.type === 'KeyboardInterrupt';
        this.finish({ ok: !err, error: err && !stopped ? err : null, stopped });
      }
    }
  }
  send(text) { for (const ch of new TextEncoder().encode(text)) this.q.push(ch); }
  sendNow(arr) { for (const b of arr) this.sim.mcu.cdc.sendSerialByte(b); }
  pump() {                                                                      // feed the script into the USB FIFO without overflowing it (512 entries)
    const cdc = this.sim.mcu && this.sim.mcu.cdc; if (!cdc) return;
    while (this.q.length && cdc.txFIFO.itemCount < 400) cdc.sendSerialByte(this.q.shift());
  }
  start() { this.sim.mcu.cdc.sendSerialByte(CTRL_A); this.tail = ''; this.set('enter'); }
  finish(r) { const j = this.job; if (!j || j.done) return; j.done = true; this.job = null; j.resolve(r); }
  // run a script: waits for the REPL prompt (the board may still be booting), then Ctrl-A, code, Ctrl-D
  run(code, { onStart } = {}) {
    if (this.job) this.finish({ ok: false, stopped: true, error: null });
    if (this.state !== 'boot' && this.state !== 'idle') this.sim.reset();      // a script is still on the board: reboot it first
    this.code = String(code).replace(/\r\n?/g, '\n').replace(/[\x00-\x08\x0b-\x1f]/g, ' ');
    return new Promise(resolve => {
      const j = this.job = { resolve, onStart, done: false, waiting: false };
      if (this.state === 'idle') this.start(); else j.waiting = true;
    });
  }
  // reboot the board and run this code on the fresh REPL; onResult(r, code) gets the outcome (also when the script is later restarted by a Reset)
  restart(code) {
    this.lastCode = code; this.skip = true;
    try { this.sim.reset(); } finally { this.skip = false; }
    this.sim.start();
    return this.exec(code);
  }
  exec(code) { return this.run(code, { onStart: () => this.onStart && this.onStart(code) }).then(r => { if (!r.rebooted && this.onResult) this.onResult(r, code); return r; }); }
  // give the serial port back to the C++ firmware path
  detach() {
    const s = this.sim; if (s.serialTap) s.serialTap = null;
    s.listeners = s.listeners.filter(f => f !== this.lis); s.onFrame = s.onFrame.filter(f => f !== this.frame);
    clearInterval(this.timer); this.autorun = false; if (this.job) this.finish({ ok: false, stopped: true, error: null, rebooted: true });
  }
  // Ctrl-C twice (the second one stops a script that was inside a blocking call); the traceback ends the job
  stop() { if (this.state === 'running') this.sendNow([CTRL_C, CTRL_C]); }
  get running() { return ['enter', 'sent', 'running', 'error', 'closing'].includes(this.state) || !!this.job; }
}
