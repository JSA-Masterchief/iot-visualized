"""Copy the in-browser AVR toolchain (edrys-labs/avr-gcc-wasm, /v1/ interface, GPL-3.0 with the GCC runtime exception) into site/avrc/
so the site does not depend on a third-party host at run time.

    python tools/vendor_avr_wasm.py [outdir]      # default site/avrc ; about 48 MB on disk (library bundles are pre-gzipped), a first build downloads ~6 MB plus the libraries it uses
    then set AVR_WASM_BASE = '../avrc/' style path in site/assets/compile-config.js (the script prints the line)

Every file is fetched over HTTPS and its size and sha256 are listed in avrc/MANIFEST.txt so a later run shows what changed.
Licences/sources of the bundled tools: https://github.com/edrys-labs/avr-gcc-wasm (see its README, section Licences).
"""
import hashlib, json, sys, urllib.request
from pathlib import Path

BASE = "https://edrys-labs.github.io/avr-gcc-wasm/v1/"
FIXED = ["compiler.js", "preprocess.js", "sysroot.bin.gz", "libs/libs.json"] + [f"{t}.{e}" for t in ("cc1plus", "as", "ld", "objcopy", "ctags") for e in ("mjs", "wasm")]
BOARDS = ("uno", "nano", "mega")


def get(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "iot-visualized-vendor"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "site" / "avrc"
    files = {}
    for n in FIXED:
        files[n] = get(n)
    # one local patch: compile() also returns the linked ELF (it already builds with -g) for the step debugger (assets/debugger.js)
    old = b"return { hex: dec(oc.out['/s/sketch.hex']), log, times,"
    if old in files["compiler.js"]:
        files["compiler.js"] = files["compiler.js"].replace(old, b"return { hex: dec(oc.out['/s/sketch.hex']), elf: ld.out['/s/sketch.elf'], log, times,")
    else:
        print("WARNING: compiler.js changed upstream, the ELF patch did not apply")
    libs = json.loads(files["libs/libs.json"])["libs"]
    for key in libs:
        for b in BOARDS:
            try:
                files[f"libs/{key}.{b}.bin.gz"] = get(f"libs/{key}.{b}.bin.gz")
            except Exception as e:            # a library with a build error for that board has no bundle
                print("  skip", key, b, e)
    lines = []
    for n, data in sorted(files.items()):
        p = out / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {len(data):>9}  {n}")
    (out / "MANIFEST.txt").write_text(f"source: {BASE}\n" + "\n".join(lines) + "\n")
    print(f"{len(files)} files, {sum(map(len, files.values())) / 1e6:.1f} MB -> {out}")
    print("set in site/assets/compile-config.js:  export const AVR_WASM_BASE = new URL('../avrc/', import.meta.url).href;")


if __name__ == "__main__":
    main()
