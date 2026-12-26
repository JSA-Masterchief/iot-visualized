# In-browser AVR toolchain (third-party, not covered by this site's licences)

The files in this folder are an unmodified copy (except one added word in `compiler.js`: `compile()` also returns the linked `elf`, which the step debugger reads; `tools/vendor_avr_wasm.py` re-applies it) of the published `/v1/` build of
[edrys-labs/avr-gcc-wasm](https://github.com/edrys-labs/avr-gcc-wasm) (commit `8b3c08ab4cffdf85782027c8d545841fbd39e847`),
fetched by `tools/vendor_avr_wasm.py` with every file's size and sha256 listed in `MANIFEST.txt`.
They let visitors compile Arduino sketches in their own browser; nothing they write is uploaded.

They are distributed alongside the site, not as part of it, under their own licences (from the upstream README):

| Part | Licence |
|------|---------|
| avr-gcc 7.3.0 (`cc1plus`), GNU Binutils 2.26 (`as`, `ld`, `objcopy`) | GPL-3.0 |
| GMP, MPFR, MPC (inside `cc1plus`) | LGPL-3.0 |
| ctags 5.8-arduino11 (`ctags`) | GPL-2.0 |
| avr-libc, libgcc (in `sysroot.bin.gz`) | BSD-style (avr-libc); GPL-3.0 with the GCC Runtime Library Exception (libgcc) |
| Arduino AVR core 1.8.6, Arduino megaAVR core 1.8.8 (in `sysroot.bin.gz`) | LGPL-2.1 |
| the libraries in `libs/` | each library's own licence, as in its repository |
| the upstream scripts and `preprocess.js` (ported from arduino-cli) | GPL-3.0 |

**Corresponding source:** the build scripts are in the upstream repository at the commit above, and its
[`fetch.sh`](https://github.com/edrys-labs/avr-gcc-wasm/blob/8b3c08ab4cffdf85782027c8d545841fbd39e847/fetch.sh)
lists the exact upstream source archives they are built from. The GPL-3.0 text is at
https://www.gnu.org/licenses/gpl-3.0.txt.

Programs you compile with it are yours: the GCC Runtime Library Exception lets compiled sketches be used under any terms.
