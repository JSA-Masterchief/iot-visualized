// Where the editable-code feature compiles. Both values are plain constants; change them here (nothing else in the site knows them).
//
// AVR_WASM_BASE: folder that holds compiler.js, preprocess.js, sysroot.bin.gz, cc1plus.* , as.*, ld.*, objcopy.*, ctags.* and libs/
//   of the in-browser AVR toolchain (Arduino's avr-gcc 7.3.0 built to WebAssembly by edrys-labs/avr-gcc-wasm, GPL-3.0).
//   Default is the project's own GitHub Pages copy (stable /v1/ interface, CORS open). To serve it from this site instead, run
//   `python tools/vendor_avr_wasm.py` and set this to the site-relative path it prints (e.g. 'avrc/'). Set '' to switch it off.
// COMPILE_SERVER: optional URL of backend/ compile server (arduino-cli) for boards the browser cannot compile (Raspberry Pi Pico).
//   Empty = not configured; the UI then says so and everything else keeps working.
export const AVR_WASM_BASE = new URL('../avrc/', import.meta.url).href;   // vendored copy, see site/avrc/NOTICE.md
export const COMPILE_SERVER = '';
