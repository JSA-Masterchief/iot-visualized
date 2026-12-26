"""Compile the project sketches that the in-browser simulator can run, and write site/sim/<id>.hex (AVR) / <id>.bin (RP2040, ESP32).

    python tools/build_sim.py                  # every simulatable project
    python tools/build_sim.py ID [ID ...]      # only these (one sketch at a time, -j 2: friendly to a hot laptop)
    python tools/build_sim.py --list           # print which projects are simulatable and why not

Boards: arduino:avr:uno / nano / mega (avr8js, ATmega328P), rp2040:rp2040:rpipico (rp2040js) and esp32:esp32:esp32, the classic ESP32
(esp32sim in WebAssembly, site/assets/sim_esp32.js). An ESP32 build also writes the shared site/sim/esp32-bootloader.bin and
esp32-partitions.bin (identical for every sketch on the default partition scheme) and records the sketch's pin directions in index.json.
Libraries come from the project's code.libraries, installed into .cache/arduino like tools/check.py --compile.
The simulator (site/assets/sim.js) loads site/sim/index.json to learn which projects have firmware.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ, OUT = ROOT / "projects", ROOT / "site" / "sim"

ESP32_SHIMS = sorted((ROOT / "tools" / "esp32_shim").glob("sim_*_shim.cpp"))   # LEDC (PWM) and I2C reporting, see the comments in each
ESP32_WRAP = ("ledc_timer_config", "ledc_channel_config", "ledc_set_pin", "ledc_set_duty", "ledc_update_duty", "ledc_set_duty_and_update", "ledc_stop",
              "i2cWrite", "i2cRead", "i2cWriteReadNonStop")

# fqbn -> (mcu family the emulator implements, firmware extension)
SIMULATABLE = {"arduino:avr:uno": ("avr", "hex"), "arduino:avr:nano": ("avr", "hex"), "arduino:avr:mega": ("avr", "hex"),
               "rp2040:rp2040:rpipico": ("rp2040", "bin"), "esp32:esp32:esp32": ("esp32", "bin"),
               "esp32:esp32:esp32s3": ("esp32", "bin"), "esp32:esp32:XIAO_ESP32S3": ("esp32", "bin"),
               "esp32:esp32:adafruit_qtpy_esp32s3_nopsram": ("esp32", "bin"), "esp32:esp32:esp32c3": ("esp32", "bin"), "esp32:esp32:esp32c6": ("esp32", "bin")}
# esp32 fqbn -> chip name sim_esp32.js knows (CHIPS there); the classic ESP32 shares one bootloader / partition table, the others keep their own per project
ESP32_CHIP = {"esp32:esp32:esp32": "esp32", "esp32:esp32:esp32s3": "esp32s3", "esp32:esp32:XIAO_ESP32S3": "esp32s3",
              "esp32:esp32:adafruit_qtpy_esp32s3_nopsram": "esp32s3", "esp32:esp32:esp32c3": "esp32c3", "esp32:esp32:esp32c6": "esp32c6"}


def _consts(src):
    """name -> int for `const int X = 5;`, `constexpr uint8_t X = 5;` and `#define X 5` (simple literals only)."""
    c = {}
    for m in re.finditer(r"(?:^|\n)\s*#\s*define\s+(\w+)\s+(\d+)", src):
        c[m.group(1)] = int(m.group(2))
    for m in re.finditer(r"\b(?:const|constexpr)\s+(?:static\s+)?(?:u?int(?:8|16|32)?_t|int|byte|gpio_num_t|unsigned)?\s*(\w+)\s*=\s*(\d+)\s*;", src):
        c[m.group(1)] = int(m.group(2))
    return c


def modelled_parts():
    """Part ids sim.js has a behaviour model for (the keys of its PERIPHERALS table)."""
    js = (ROOT / "site" / "assets" / "sim.js").read_text(encoding="utf-8")
    return set(re.findall(r"^  '([a-z0-9-]+)':", js[js.index("export const PERIPHERALS"):], re.M))


def esp32_blocker(src, parts=(), modelled=None):
    """Why a classic-ESP32 sketch cannot be simulated usefully yet, or None. These are honest limits of the browser emulator,
    checked from the source so the project page says so instead of running a sketch that only prints 'sensor not found'."""
    if re.search(r"#\s*include\s*<(WiFi|BLE\w*|WebServer|HTTPClient|esp_now|BluetoothSerial)\.h>", src):
        return "It needs Wi-Fi or Bluetooth, and the browser build has no network to give it, so the sketch could only wait to connect."
    if modelled is not None and re.search(r"#\s*include\s*<Wire\.h>|\bWire\.begin\b", src):
        missing = [p for p in parts if p not in modelled and not p.startswith(("esp32", "adafruit-qt", "seeed-xiao"))]
        if missing:
            return f"Its I2C part ({', '.join(missing)}) has no simulator model yet, so the sketch would report it as missing."
    return None


def serial_baud(src):
    """The baud rate of the first Serial.begin(N) in a sketch (N a number or a simple constant), or None."""
    m = re.search(r"\bSerial\.begin\s*\(\s*(\w+)", src)
    if not m:
        return None
    return int(m.group(1)) if m.group(1).isdigit() else _consts(src).get(m.group(1))


def esp32_touch_pins(src):
    """GPIOs the sketch reads with touchRead(): the simulator gives each one a 'touch' toggle on the page."""
    consts, pins = _consts(src), []
    for m in re.finditer(r"\btouchRead\s*\(\s*(\w+)\s*\)", src):
        t = m.group(1)
        g = int(t) if t.isdigit() else consts.get(t)
        if g is not None and g not in pins:
            pins.append(g)
    return pins


def esp32_sources(sk):
    return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in sorted(sk.iterdir()) if f.suffix in (".ino", ".h", ".cpp", ".hpp"))


def esp32_pin_modes(src):
    """The direction of every GPIO the sketch configures, read from its source: {gpio: 'out' | 'in' | 'pullup' | 'pulldown'}.
    esp32sim reports pin levels but not pin directions, so the browser adapter needs this to know which pins the sketch drives."""
    consts = _consts(src)

    def pin(tok):
        tok = tok.strip()
        if re.fullmatch(r"\d+", tok):
            return int(tok)
        m = re.fullmatch(r"(?:GPIO_NUM_|IO)(\d+)", tok)
        return int(m.group(1)) if m else consts.get(tok)
    modes = {}
    kinds = {"OUTPUT": "out", "OUTPUT_OPEN_DRAIN": "out", "INPUT": "in", "INPUT_PULLUP": "pullup", "INPUT_PULLDOWN": "pulldown"}
    for m in re.finditer(r"\bpinMode\s*\(\s*(\w+)\s*,\s*(\w+)\s*\)", src):
        g = pin(m.group(1))
        if g is not None and m.group(2) in kinds:
            modes[g] = kinds[m.group(2)]
    for pat in (r"\bledcAttach(?:Pin)?\s*\(\s*(\w+)\s*,", r"\banalogWrite\s*\(\s*(\w+)\s*,", r"\bdigitalWrite\s*\(\s*(\w+)\s*,",
                r"\btone\s*\(\s*(\w+)\s*,", r"\.attach\s*\(\s*(\w+)\s*[,)]", r"\bneopixelWrite\s*\(\s*(\w+)\s*,"):
        for m in re.finditer(pat, src):
            g = pin(m.group(1))
            if g is not None and modes.get(g) not in ("in", "pullup", "pulldown"):
                modes[g] = "out"
    return {str(k): v for k, v in sorted(modes.items())}


def why_not(fqbn):
    """Honest one-line reason shown on the project page for boards the browser emulators cannot run."""
    if fqbn.startswith("esp32:"):
        return ("The in-browser ESP32 emulator (esp32sim) runs the classic ESP32, ESP32-S3, ESP32-C3 and ESP32-C6; "
                "this build uses a chip or board variant it does not emulate, so it cannot run here.")
    if fqbn.startswith("rp2040:rp2040:rpipico2"):
        return "The Pico 2 uses the RP2350 chip; the open emulator (rp2040js) only implements the RP2040."
    if fqbn.startswith("rp2040:"):
        return "The Pico W's LED and Wi-Fi sit behind the CYW43 radio chip, which the RP2040 emulator does not model."
    if fqbn.startswith("arduino:megaavr"):
        return "The Nano Every's ATmega4809 is a different AVR core from the ATmega328P that avr8js emulates."
    if fqbn.startswith("arduino:renesas"):
        return "The UNO R4 uses a Renesas RA4M1 (Arm Cortex-M4); no open browser emulator exists for it."
    if fqbn.startswith(("adafruit:samd", "adafruit:nrf52")):
        return "SAMD51 / nRF52 (Arm Cortex-M) boards have no open browser emulator."
    if fqbn.startswith("STMicroelectronics:"):
        return "STM32 boards have no open browser emulator."
    return "No browser emulator covers this board."


def avr_debug_info(elf, dst, sk):
    """AVR builds also get <id>.dbg.json (line table, functions, globals, locals, call frame info) for the step debugger (site/assets/debugger.js).
    Made by tools/dwarf_pack.mjs from the build's ELF; skipped with a note when Node.js is missing."""
    node = shutil.which("node")
    if not node or not elf.exists():
        print(f"note: no {dst.name} ({'node not found' if not node else 'no ELF in the build output'})"); return
    names = [f.name for f in sorted(sk.iterdir()) if f.suffix in (".ino", ".h", ".hpp", ".cpp", ".c")]
    r = subprocess.run([node, str(ROOT / "tools" / "dwarf_pack.mjs"), str(elf), str(dst), *names, "--src", str(sk / elf.stem)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0: print(f"note: {dst.name} failed: {r.stderr[-300:]}")


def find_cli():
    for c in (os.environ.get("ARDUINO_CLI"), shutil.which("arduino-cli"),
              r"C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"):
        if c and Path(c).exists():
            return c
    sys.exit("arduino-cli not found (set ARDUINO_CLI)")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    projects = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(PROJ.glob("*/project.json"))}
    if "--list" in sys.argv:
        for pid, pj in projects.items():
            print(f"{pid:<34} {pj['code']['fqbn']:<40} {'simulatable' if pj['code']['fqbn'] in SIMULATABLE else 'no emulator'}")
        return
    cli = find_cli()
    env = dict(os.environ)
    env.setdefault("ARDUINO_DIRECTORIES_USER", str(ROOT / ".cache" / "arduino"))
    run = lambda *a: subprocess.run([cli, *a], capture_output=True, text=True, env=env, encoding="utf-8", errors="replace")
    OUT.mkdir(parents=True, exist_ok=True)
    idx_file = OUT / "index.json"
    index = json.loads(idx_file.read_text(encoding="utf-8")) if idx_file.exists() else {}   # committed entries survive a failed compile
    bad = []
    for pid, pj in projects.items():
        fqbn = pj["code"]["fqbn"]
        if fqbn not in SIMULATABLE:
            index[pid] = {"file": None, "mcu": None, "fqbn": fqbn, "why": why_not(fqbn)}
            continue
        if args and pid not in args:
            continue
        fam, ext = SIMULATABLE[fqbn]
        sk = (PROJ / pid / pj["code"]["file"]).parent
        if fam == "esp32":
            sources = esp32_sources(sk)
            why = esp32_blocker(sources, [x["id"] for x in pj["parts"]], modelled_parts())
            if why:
                index[pid] = {"file": None, "mcu": None, "fqbn": fqbn, "why": why}
                (OUT / f"{pid}.{ext}").unlink(missing_ok=True)
                print(f"skip {pid:<34} {why[:70]}")
                continue
        libs = pj["code"].get("libraries") or []
        if libs and run("lib", "install", *libs).returncode != 0:
            print(f"BAD  {pid}: could not install {libs}"); bad.append(pid); continue
        with tempfile.TemporaryDirectory() as tmp:
            build_sk, extra = sk, []
            if fam == "esp32":   # the sim build also carries a small shim that reports LEDC (PWM) changes, see esp32_shim/sim_ledc_shim.cpp
                build_sk = Path(tmp) / "src" / sk.name
                shutil.copytree(sk, build_sk)
                for shim in ESP32_SHIMS:
                    shutil.copyfile(shim, build_sk / shim.name)
                extra = ["--build-property", "compiler.c.elf.extra_flags=" + " ".join("-Wl,--wrap=" + f for f in ESP32_WRAP)]
            r = run("compile", "--fqbn", fqbn, "-j", "2", *extra, "--output-dir", tmp, str(build_sk))   # one sketch at a time
            if r.returncode != 0:
                print(f"BAD  {pid}\n{r.stderr[-800:]}"); bad.append(pid); continue
            ino = pj["code"]["file"].split("/")[-1]
            if fam == "esp32":
                own = ESP32_CHIP[fqbn] != "esp32"
                for name, dst in ((ino + ".bootloader.bin", f"{pid}.boot.bin" if own else "esp32-bootloader.bin"), (ino + ".partitions.bin", f"{pid}.part.bin" if own else "esp32-partitions.bin")):
                    shared, new = OUT / dst, (Path(tmp) / name).read_bytes()
                    if not own and shared.exists() and shared.read_bytes() != new:
                        print(f"BAD  {pid}: {dst} differs from the one the other ESP32 builds share"); bad.append(pid); break
                    shared.write_bytes(new)
                else:
                    pins = esp32_pin_modes(sources)
                if pid in bad: continue
            src = Path(tmp) / (ino + (".hex" if fam == "avr" else ".bin"))
            if not src.exists():
                print(f"BAD  {pid}: no {src.name} in the build output"); bad.append(pid); continue
            shutil.copyfile(src, OUT / f"{pid}.{ext}")
            if fam == "avr": avr_debug_info(Path(tmp) / (ino + ".elf"), OUT / f"{pid}.dbg.json", sk)
        m = re.search(r"Sketch uses (\d+) bytes", r.stdout)
        index[pid] = {"file": f"{pid}.{ext}", "mcu": fam, "fqbn": fqbn, "bytes": int(m.group(1)) if m else None}
        if fam == "esp32":
            index[pid]["pins"] = pins; index[pid]["chip"] = ESP32_CHIP[fqbn]
            if own: index[pid]["boot"], index[pid]["ptable"] = f"{pid}.boot.bin", f"{pid}.part.bin"
            if esp32_touch_pins(sources): index[pid]["touch"] = esp32_touch_pins(sources)
        print(f"ok   {pid:<34} {fqbn}  {index[pid]['bytes']} bytes")
    for pid, e in index.items():   # the serial monitor header names the sketch's real baud rate
        if e.get("file") and pid in projects:
            baud = serial_baud(esp32_sources((PROJ / pid / projects[pid]["code"]["file"]).parent))
            if baud: e["baud"] = baud
    idx_file.write_text(json.dumps(dict(sorted(index.items())), indent=1), encoding="utf-8")
    if bad:
        sys.exit(f"failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
