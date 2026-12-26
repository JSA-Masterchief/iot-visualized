# MicroPython firmware for the Raspberry Pi Pico (third-party, not covered by this site's licences)

`RPI_PICO-20260824-v1.29.0.uf2` is the unmodified official MicroPython release build for the Raspberry Pi Pico (RP2040),
version **v1.29.0 (2026-08-24)**, downloaded from the MicroPython download page https://micropython.org/download/RPI_PICO/
(file URL https://micropython.org/resources/firmware/RPI_PICO-20260824-v1.29.0.uf2, fetched by `tools/vendor_micropython.py`).

- size: 680960 bytes
- sha256: `e1160e602e277d85920adb5fe741435edccba9ba6ecadc85fdab75252eeff4e9`
- licence: MIT, Copyright (c) 2013-2026 Damien P. George and contributors. The full text, including the list of third-party
  components in the RP2 port (pico-sdk BSD-3-clause, TinyUSB MIT, littlefs BSD-3-clause), is in `LICENSE` here
  (copied from https://github.com/micropython/micropython/blob/v1.29.0/LICENSE).
- corresponding source: https://github.com/micropython/micropython/tree/v1.29.0 (release notes: https://github.com/micropython/micropython/releases/tag/v1.29.0)

The browser runs this firmware on the RP2040 emulator (rp2040js, MIT, `assets/vendor/`). Nothing is uploaded; the visitor's script
is typed into the emulated board's own REPL over its emulated USB serial port.

`examples/*.py` are this project's own MicroPython versions of the Pico example projects (same licence as the site's code).
