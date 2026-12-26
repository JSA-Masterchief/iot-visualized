// Compile an Arduino sketch from the browser. AVR boards (Uno, Nano, Mega) compile fully client-side with a WebAssembly avr-gcc
// (no server, nothing is uploaded). Other boards need the optional compile server (compile-config.js COMPILE_SERVER).
//   const r = await compileSketch({ fqbn: 'arduino:avr:uno', code, name: 'sketch.ino' });
//   r = { ok, hex?, bin?, errors: [{ line, col, severity, message }], log, ms }   (throws CompileUnavailable when no compiler can be reached)
import { AVR_WASM_BASE, COMPILE_SERVER } from './compile-config.js';

export class CompileUnavailable extends Error {}
const cfg = () => Object.assign({ AVR_WASM_BASE, COMPILE_SERVER }, window.IOT_COMPILE || {});   // window.IOT_COMPILE: console/test override
const BOARDS = { 'arduino:avr:uno': 'uno', 'arduino:avr:nano': 'nano', 'arduino:avr:mega': 'mega', 'arduino:avr:megaADK': 'mega' };
export const MAX_CODE = 64 * 1024;

export function canCompile(fqbn) {
  const c = cfg();
  if (BOARDS[fqbn.replace(/:cpu=.*/, '')] && c.AVR_WASM_BASE) return 'browser';
  if (c.COMPILE_SERVER) return 'server';
  return null;
}
export function unavailableReason(fqbn) {
  const c = cfg();
  if (BOARDS[fqbn.replace(/:cpu=.*/, '')]) return 'The in-browser AVR compiler is switched off in this build (AVR_WASM_BASE is empty).';
  return `Compiling for ${fqbn} needs a compile server, and none is configured for this site (COMPILE_SERVER in assets/compile-config.js). Boards the browser can compile: Uno, Nano, Mega.`;
}

// "name.ino:12:5: error: message" (gcc/arduino-cli) -> { line, col, severity, message }
export function parseErrors(log) {
  const out = [], re = /^(?:.*[\\/])?([\w.\- ]+\.(?:ino|cpp|c|h|hpp)):(\d+):(?:(\d+):)?\s*(fatal error|error|warning):\s*(.+)$/;
  for (const l of String(log || '').split(/\r?\n/)) { const m = re.exec(l); if (m) out.push({ file: m[1], line: +m[2], col: m[3] ? +m[3] : 0, severity: m[4] === 'warning' ? 'warning' : 'error', message: m[5].trim() }); }
  return out;
}

let worker = null, seq = 0; const pending = new Map();
function getWorker() {
  if (worker) return worker;
  worker = new Worker(new URL('./avr-compile-worker.js', import.meta.url), { type: 'module' });
  worker.onmessage = e => { const p = pending.get(e.data.id); if (p) { pending.delete(e.data.id); p(e.data); } };
  worker.onerror = e => { for (const [k, p] of pending) { pending.delete(k); p({ ok: false, message: 'worker failed: ' + (e.message || 'could not load the compiler worker') }); } worker = null; };
  return worker;
}
export function preload() { const c = cfg(); if (!c.AVR_WASM_BASE) return Promise.resolve(); return import(/* webpackIgnore: true */ c.AVR_WASM_BASE + 'compiler.js').then(m => m.preload()).catch(() => {}); }

async function viaBrowser(fqbn, code, name) {
  const c = cfg(), board = BOARDS[fqbn.replace(/:cpu=.*/, '')];
  const id = ++seq;
  const res = await new Promise((resolve, reject) => {
    const t = setTimeout(() => { pending.delete(id); if (worker) { worker.terminate(); worker = null; } reject(new CompileUnavailable('The compiler did not answer within 90 s (is the toolchain reachable?).')); }, 90000);
    pending.set(id, d => { clearTimeout(t); resolve(d); });
    try { getWorker().postMessage({ id, base: c.AVR_WASM_BASE, board, files: [{ name, content: code }], main: name }); } catch (e) { clearTimeout(t); pending.delete(id); reject(new CompileUnavailable(e.message)); }
  });
  if (!res.ok && !res.log) throw new CompileUnavailable('Could not load the in-browser compiler: ' + res.message);
  const errors = parseErrors(res.log);
  return res.ok ? { ok: true, hex: res.hex, elf: res.elf || null, errors, log: res.log, via: 'browser' } : { ok: false, errors: errors.length ? errors : [{ line: 0, col: 0, severity: 'error', message: res.log.trim().split('\n').slice(-3).join(' ') || res.message }], log: res.log, via: 'browser' };
}

async function viaServer(fqbn, code, name, libraries) {
  const c = cfg(); let r;
  try {
    r = await fetch(c.COMPILE_SERVER.replace(/\/$/, '') + '/compile', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ fqbn, code, libraries: libraries || [], name }), signal: AbortSignal.timeout(60000) });
  } catch (e) { throw new CompileUnavailable('The compile server is not reachable (' + (e.name === 'TimeoutError' ? 'timed out' : 'network error') + ').'); }
  let j; try { j = await r.json(); } catch { throw new CompileUnavailable('The compile server sent an unreadable answer (HTTP ' + r.status + ').'); }
  if (r.status === 429) throw new CompileUnavailable('The compile server is rate limiting you; try again in a minute.');
  const out = { ok: !!j.ok, errors: j.errors || [], log: j.log || '', via: 'server' };
  if (j.ok) { if (j.hex) out.hex = j.hex; if (j.bin_base64) out.bin = Uint8Array.from(atob(j.bin_base64), ch => ch.charCodeAt(0)); }
  else if (!out.errors.length) out.errors = [{ line: 0, col: 0, severity: 'error', message: j.error || 'compile failed' }];
  return out;
}

export async function compileSketch({ fqbn, code, name = 'sketch.ino', libraries = [] }) {
  if (typeof code !== 'string' || !code.trim()) return { ok: false, errors: [{ line: 0, col: 0, severity: 'error', message: 'The sketch is empty.' }], log: '' };
  if (code.length > MAX_CODE) return { ok: false, errors: [{ line: 0, col: 0, severity: 'error', message: `The sketch is ${code.length} characters; the limit is ${MAX_CODE}.` }], log: '' };
  const how = canCompile(fqbn);
  if (!how) throw new CompileUnavailable(unavailableReason(fqbn));
  const t0 = performance.now();
  const r = how === 'browser' ? await viaBrowser(fqbn, code, name) : await viaServer(fqbn, code, name, libraries);
  r.ms = Math.round(performance.now() - t0); return r;
}
