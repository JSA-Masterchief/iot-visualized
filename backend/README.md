# Compiling your own code (W14)

The site is static (GitHub Pages) and everything here costs nothing to run.

## What compiles where

| Board | How | Needs a server | Cost |
|---|---|---|---|
| Arduino Uno, Nano, Mega | **In the visitor's browser**: Arduino's avr-gcc 7.3.0 built to WebAssembly ([edrys-labs/avr-gcc-wasm](https://github.com/edrys-labs/avr-gcc-wasm), `/v1/` interface), run in a Web Worker. Code never leaves the browser. 0.1-2 s per build once the ~6 MB toolchain is cached. | no | free forever |
| Raspberry Pi Pico (RP2040) | `compile_server.py` (this folder), arduino-cli + arduino-pico 6.5.0 | yes, run by you | free if you run it yourself |
| ESP32 / STM32 | not compilable in the simulator (no open emulator yet) | - | - |

The site works fully without any server. `site/assets/compile-config.js` holds the two constants:

* `AVR_WASM_BASE` - where the WASM toolchain is loaded from. Default: the upstream GitHub Pages copy. To serve it from this site
  (no third-party dependency), run `python tools/vendor_avr_wasm.py` (about 48 MB into `site/avrc/`, GPL-3.0 with the GCC runtime exception;
  keep `avrc/MANIFEST.txt`, it lists sha256 per file) and set `AVR_WASM_BASE = new URL('../avrc/', import.meta.url).href`.
* `COMPILE_SERVER` - empty by default. When empty, the UI says "needs a compile server, none is configured" for non-AVR boards.

Libraries available to in-browser builds: the 40 pinned libraries in upstream's
[`arduino/libraries.txt`](https://github.com/edrys-labs/avr-gcc-wasm/blob/main/arduino/libraries.txt) (Adafruit GFX/SSD1306/BME280/NeoPixel, DallasTemperature, DHT, Servo,
LiquidCrystal(+I2C), IRremote, Keypad, NewPing, FastLED, U8g2, ...) plus the core's Wire, SPI, EEPROM, SoftwareSerial. Anything else gives
the compiler's own "no such file" error with a line number.

## Why not Cloudflare Containers or Hugging Face Spaces (checked 2026-12-26)

* Cloudflare Containers bill on top of the $5/month Workers Paid plan ([pricing](https://developers.cloudflare.com/containers/pricing/)): not free.
* Hugging Face: "Gradio and Docker Spaces run on compute and require a paid plan to create: PRO for personal accounts" ([Spaces overview](https://huggingface.co/docs/hub/spaces-overview)). Only Static Spaces are free. Not viable.
* Workers Free is only a proxy (100,000 requests/day, 10 ms CPU per request, [limits](https://developers.cloudflare.com/workers/platform/limits/)); it has no place to run arduino-cli.
* Fly.io, Cloud Run and Oracle need billing details: excluded by the free/no-card rule.

## Running the optional compile server (Pico builds)

```
python backend/compile_server.py            # http://127.0.0.1:8787, needs arduino-cli on PATH with the cores below installed
```
Environment: `ARDUINO_CLI`, `PORT`, `HOST`, `ALLOWED_ORIGINS` (comma list; default `https://jsa-masterchief.github.io`; add `http://localhost:8000` for local site testing),
`COMPILE_TIMEOUT` (seconds, default 30; Pico gets 3x), `COMPILE_JOBS` (default 2), `RATE_PER_MIN` (default 10 per IP), `BUILD_CACHE`.
Then set `COMPILE_SERVER = 'http://127.0.0.1:8787'` in `compile-config.js` (for you only; do not ship a localhost URL).

Docker (any host you choose; not deployed by us):
```
docker build -t iot-compile backend && docker run --rm --read-only --tmpfs /tmp -p 8787:8787 iot-compile
```
The `Dockerfile` pins arduino-cli 1.2.0, `arduino:avr` 1.8.6, `rp2040:rp2040` 6.5.0 and installs the libraries at exact versions
(from `libraries.txt`), then warms the core cache. (Not built here: Docker is not installed on the dev machine.)

API: `POST /compile {"fqbn": "...", "code": "..."}` -> `{ok, hex | bin_base64, errors:[{line,col,severity,message}], log, ms, cached}`; `GET /health`.

## Security measures (compile_server.py; every item has a test in tests/test_backend.py)

* No shell. arduino-cli is started with an argument list; the sketch is only a file in a private temp dir that is deleted afterwards.
* Board from a fixed list; unknown/typed `fqbn` values (including lists, shell text) get 400.
* Only pre-installed libraries are reachable (header allow-list; no `lib install` ever runs). Includes must be plain `<x.h>`/`"x.h"`: no absolute paths, no `..`, no drive letters, no macros or continued lines, no `.incbin`/`.include`/`__has_include`/`/etc/` strings (these could read host files into the firmware).
* Limits: 64 KB sketch, 96 KB request, 1 MB firmware, 16 KB log, 30 s timeout (process tree killed), one compile at a time, 10 requests/min/IP, 256-entry sha256 result cache.
* CORS allow-list (exact origin match; other origins get 403 on POST). Error output has temp paths removed; internal errors return a generic message.
* Isolation of user code at run time is the container's job: run with a read-only root, no network, a non-root user and a memory cap. (A sketch is only compiled, never executed on the host.)

## Phase B (ESP32 / STM32 emulation) on free hosting

Espressif's QEMU needs a long-running process per visitor session and a WebSocket for GPIO/serial. No free no-card host provides that
(Hugging Face Docker Spaces need PRO; Cloudflare containers need a paid plan). Realistic options: visitors run the container
locally (`docker run`, the site talks to `ws://localhost`), or the owner pays later. A browser-only ESP32 emulator does not exist as open source today.
