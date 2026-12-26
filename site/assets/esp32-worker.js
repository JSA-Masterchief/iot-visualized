// Web Worker that owns one esp32sim WebAssembly instance (a classic ESP32) for sim_esp32.js.
// It is a trimmed, re-written copy of the run loop in esp32sim's own web/wasm/worker.js (MIT, see vendor/esp32sim/NOTICE.md):
// same exported C ABI (esp32sim_new / load / boot / run / out_take / in_text), but with pause / resume and a speed factor,
// which the upstream worker does not have. Protocol (page -> worker):
//   {op:'init', wasm: ArrayBuffer}                  -> {ready}
//   {op:'create', board, flash_mb, psram_mb}                  -> {created: bool}
//   {op:'load', kind, data}                         -> {loaded: kind, ok}      kinds: 0 rom, 1 bootloader, 2 partition table, 3 app, 6 script
//   {op:'start'}                                    -> {started: bool}
//   {op:'run', on: bool, speed}                     pause / resume / slow motion (speed 1 = real time)
//   {op:'text', data: string}                       one JSON message of esp32sim's UI protocol (gpio_trace, btn, key, ...)
// worker -> page: {text: string} (its JSON messages: serial, stat, gpio_trace), {pace: {speed, mips}}, {log}, {stopped: rc}.
import { createJitHost } from './vendor/esp32sim/jit.mjs';
import { createPacing } from './vendor/esp32sim/pacing.mjs';

let wasm = null, emu = 0, running = false, CPU_HZ = 240e6, speed = 1, t0 = 0, base = 0, lastStat = { wall: 0, insns: 0, cycles: 0 };
let pacing = createPacing(), timer = 0;
const enc = new TextEncoder(), dec = new TextDecoder();
const mem = () => new Uint8Array(wasm.memory.buffer);
const withBytes = (bytes, f) => { const p = wasm.esp32sim_alloc(bytes.length); mem().set(bytes, p); try { return f(p, bytes.length); } finally { wasm.esp32sim_free(p, bytes.length); } };
const jit = createJitHost(() => wasm);
const imports = { env: { ...jit.imports, host_log: (p, n) => postMessage({ log: dec.decode(mem().subarray(p, p + n)) }) } };

function drain() {
  const n = wasm.esp32sim_out_take(emu);
  for (let i = 0; i < n; i++) {
    if (wasm.esp32sim_out_kind(emu, i) !== 1) continue;          // binary frames (display, audio, camera) are not used here
    const p = wasm.esp32sim_out_ptr(emu, i), len = wasm.esp32sim_out_len(emu, i);
    postMessage({ text: dec.decode(mem().subarray(p, p + len)) });
  }
}

// Emulated time follows the wall clock times `speed`; when the guest cannot keep up the target is pulled back (never a burst).
function resync() { base = wasm.esp32sim_cycles(emu); t0 = performance.now(); lastStat = { wall: t0, insns: wasm.esp32sim_insns(emu), cycles: base }; }
function loop() {
  timer = 0;
  if (!running || !emu) return;
  const now = performance.now();
  let cur = wasm.esp32sim_cycles(emu);
  let target = base + (now - t0) / 1000 * CPU_HZ * speed;
  if (target - cur > CPU_HZ * 0.5 * speed) { base = cur; t0 = now; target = cur + CPU_HZ * 0.02 * speed; }
  const turnMs = pacing.turnMs(now);
  while (cur < target) {
    const before = performance.now(), previous = cur;
    const rc = wasm.esp32sim_run(emu, pacing.sliceCycles(target - cur, turnMs - (before - now), now), Date.now());
    cur = wasm.esp32sim_cycles(emu);
    pacing.observe(cur - previous, performance.now() - before);
    drain();
    if (rc !== 0) { running = false; postMessage({ stopped: rc }); return; }
    if (performance.now() - now >= turnMs) break;
  }
  const wall = performance.now();
  if (wall - lastStat.wall > 500) {
    const insns = wasm.esp32sim_insns(emu);
    postMessage({ pace: { speed: Math.max(0, cur - lastStat.cycles) / CPU_HZ / ((wall - lastStat.wall) / 1000), mips: Math.max(0, insns - lastStat.insns) / (wall - lastStat.wall) / 1000 } });
    lastStat = { wall, insns, cycles: cur };
  }
  const aheadMs = (cur - base) / CPU_HZ / speed * 1000 - (wall - t0);
  timer = setTimeout(loop, cur < target ? 0 : Math.max(1, Math.min(20, aheadMs)));
}

onmessage = async ev => {
  const m = ev.data;
  try {
    if (m.op === 'init') { wasm = (await WebAssembly.instantiate(m.wasm, imports)).instance.exports; postMessage({ ready: true }); }
    else if (m.op === 'create') {
      running = false; clearTimeout(timer); pacing = createPacing();
      if (emu) { wasm.esp32sim_delete(emu); emu = 0; }
      emu = withBytes(enc.encode(m.board), (p, n) => wasm.esp32sim_new(p, n, m.flash_mb | 0, m.psram_mb | 0));
      if (emu) { wasm.esp32sim_set_jit(emu, 1); if (wasm.esp32sim_cpu_hz) CPU_HZ = wasm.esp32sim_cpu_hz(emu); }
      postMessage({ created: emu !== 0 });
    }
    else if (m.op === 'load') { const rc = withBytes(new Uint8Array(m.data), (p, n) => wasm.esp32sim_load(emu, m.kind, p, n)); postMessage({ loaded: m.kind, ok: rc === 0 }); }
    else if (m.op === 'start') {
      const rc = wasm.esp32sim_boot(emu, 0);
      if (rc === 0) { running = true; speed = m.speed || 1; resync(); loop(); }
      postMessage({ started: rc === 0 });
    }
    else if (m.op === 'run') {
      speed = m.speed || speed;
      if (m.on && !running && emu) { running = true; resync(); loop(); }
      else if (m.on && running) resync();
      else if (!m.on) { running = false; clearTimeout(timer); }
    }
    else if (m.op === 'text') { pacing.input(performance.now()); withBytes(enc.encode(m.data), (p, n) => wasm.esp32sim_in_text(emu, p, n)); }
    else if (m.op === 'dispose') { running = false; clearTimeout(timer); if (emu) { wasm.esp32sim_delete(emu); emu = 0; } }
  } catch (err) { postMessage({ log: '[esp32-worker] ' + (err && err.stack || err) }); running = false; postMessage({ stopped: 1 }); }
};
