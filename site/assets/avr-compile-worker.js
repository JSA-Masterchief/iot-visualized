// Module worker: runs the WebAssembly avr-gcc off the page's main thread. Same-origin on purpose (browsers require that for workers);
// the toolchain itself is imported from compile-config's AVR_WASM_BASE.
let mod = null, base = null;
self.onmessage = async e => {
  const { id, base: b, board, files, main } = e.data;
  try {
    if (!mod || base !== b) { mod = await import(b + 'compiler.js'); base = b; }
    const r = await mod.compile(board, { files, main });
    self.postMessage({ id, ok: true, hex: r.hex, log: r.log || '', times: r.times || null });
  } catch (err) {
    self.postMessage({ id, ok: false, log: err && err.log ? String(err.log) : '', message: err && err.log ? 'compile failed' : String(err && err.message || err) });
  }
};
