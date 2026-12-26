# esp32sim, the in-browser ESP32 emulator (third-party, vendored)

The ESP32 simulator on project pages runs the project's real compiled Arduino firmware on **esp32sim**, an ESP32 emulator
written in Rust and compiled to WebAssembly. Nothing here was written by this project except `../../sim_esp32.js` and
`../../esp32-worker.js` (the adapter and a small worker that drives the module).

| File | What | Licence |
|------|------|---------|
| `esp32sim.wasm` | the emulator, unmodified, as served by the project's GitHub Pages demo | MIT, `LICENSE-esp32sim.txt` |
| `jit.mjs`, `pacing.mjs` | the upstream helper modules its own `web/wasm/worker.js` imports, unmodified | MIT |
| `esp32_rev300_rom.elf`, `esp32s3_rev0_rom.elf`, `esp32c3_rev3_rom.elf`, `esp32c6_rev0_rom.elf` | the mask ROMs of the classic ESP32 (rev v3.0), ESP32-S3, ESP32-C3 and ESP32-C6, from [espressif/esp-rom-elfs](https://github.com/espressif/esp-rom-elfs) release `20260528` | Apache-2.0, `LICENSE-esp-rom-elfs.txt` |

## Source and pinning

- Upstream: <https://github.com/mikroverk/esp32sim> (v0.5.0 line). The release tarballs carry native binaries only, so the WebAssembly
  module is the one its Pages build serves, built from commit `60e94fc398c7435fa393fff00d0f5fc1f31202f5` (main, 2026-12-25; the
  page's own cache-buster is `?v=60e94fc3`). Fetched 2026-12-26 from `https://mikroverk.github.io/esp32sim/wasm/` .
- The mask ROM is byte-identical to the one esp32sim's `tools/fetch-rom-elfs.sh` pins: the release tarball
  `esp-rom-elfs-20260528.tar.gz` has SHA-256 `caa463d3cbef2430a5a35847c1d9f2f152403b17a802050927ff60c8da54fe46`.
- SHA-256 of every file is in `SHA256SUMS.txt`. Rebuild from source: `tools/wasm-build.sh` in the upstream repository.

esp32sim is unofficial and not affiliated with Espressif Systems. It models the chip's CPU, GPIO, UART, ADC, I2C, SPI, LEDC,
timers and more, but not the radio; see the notes on the project page for what a given build can show.

## The firmware images

`site/sim/esp32-*.bin` are builds of the project sketches with the Arduino-ESP32 core (LGPL-2.1) on ESP-IDF (Apache-2.0).
The simulator build of each sketch also links `tools/esp32_shim/sim_ledc_shim.cpp`, which reports PWM changes on the serial port
because the emulator does not show LEDC outputs on the pad; the sketch's own code is unchanged and the images are never offered
for flashing. Corresponding source for the core and IDF: <https://github.com/espressif/arduino-esp32> (tag 3.2.0).
