"""Compile the project sketches that the in-browser simulator can run, and write site/sim/<id>.hex (AVR) / <id>.bin (RP2040).

    python tools/build_sim.py                  # every simulatable project
    python tools/build_sim.py ID [ID ...]      # only these (one sketch at a time, -j 2: friendly to a hot laptop)
    python tools/build_sim.py --list           # print which projects are simulatable and why not

Boards: arduino:avr:uno / nano / mega (avr8js, ATmega328P) and rp2040:rp2040:rpipico (rp2040js).
Libraries come from the project's code.libraries, installed into .cache/arduino like tools/check.py --compile.
The simulator (site/assets/sim.js) loads site/sim/index.json to learn which projects have firmware.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ, OUT = ROOT / "projects", ROOT / "site" / "sim"

# fqbn -> (mcu family the emulator implements, firmware extension)
SIMULATABLE = {"arduino:avr:uno": ("avr", "hex"), "arduino:avr:nano": ("avr", "hex"), "arduino:avr:mega": ("avr", "hex"),
               "rp2040:rp2040:rpipico": ("rp2040", "bin")}


def why_not(fqbn):
    """Honest one-line reason shown on the project page for boards the browser emulators cannot run."""
    if fqbn.startswith("esp32:"):
        return "ESP32 boards have no open-source browser emulator (Espressif's QEMU fork is not available in the browser), so this build cannot run here."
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
    index = json.loads(idx_file.read_text(encoding="utf-8")) if idx_file.exists() and args else {}
    bad = []
    for pid, pj in projects.items():
        fqbn = pj["code"]["fqbn"]
        if fqbn not in SIMULATABLE:
            index[pid] = {"file": None, "mcu": None, "fqbn": fqbn, "why": why_not(fqbn)}
            continue
        if args and pid not in args:
            continue
        fam, ext = SIMULATABLE[fqbn]
        libs = pj["code"].get("libraries") or []
        if libs and run("lib", "install", *libs).returncode != 0:
            print(f"BAD  {pid}: could not install {libs}"); bad.append(pid); continue
        sk = (PROJ / pid / pj["code"]["file"]).parent
        with tempfile.TemporaryDirectory() as tmp:
            r = run("compile", "--fqbn", fqbn, "-j", "2", "--output-dir", tmp, str(sk))   # one sketch at a time
            if r.returncode != 0:
                print(f"BAD  {pid}\n{r.stderr[-800:]}"); bad.append(pid); continue
            ino = pj["code"]["file"].split("/")[-1]
            src = Path(tmp) / (ino + (".hex" if fam == "avr" else ".bin"))
            if not src.exists():
                print(f"BAD  {pid}: no {src.name} in the build output"); bad.append(pid); continue
            shutil.copyfile(src, OUT / f"{pid}.{ext}")
        m = re.search(r"Sketch uses (\d+) bytes", r.stdout)
        index[pid] = {"file": f"{pid}.{ext}", "mcu": fam, "fqbn": fqbn, "bytes": int(m.group(1)) if m else None}
        print(f"ok   {pid:<34} {fqbn}  {index[pid]['bytes']} bytes")
    idx_file.write_text(json.dumps(dict(sorted(index.items())), indent=1), encoding="utf-8")
    if bad:
        sys.exit(f"failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
