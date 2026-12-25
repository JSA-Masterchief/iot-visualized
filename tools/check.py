"""The "can't lie" checker. Exits non-zero if anything is wrong.

    python tools/check.py            # data, models, wiring
    python tools/check.py --online   # also make sure every source link answers
    python tools/check.py --compile  # also compile every sketch with arduino-cli
    python tools/check.py --no-models  # data and wiring only (skip the model anchor check)
    ONLY=id1,id2 python tools/check.py   # limit --compile to these parts

What it enforces:
  * every component.json has the required fields, valid pin kinds and at least one source
  * every pin and part in the data has an anchor in model.glb, and the model has no extras
  * every wiring example is electrically sane (see check_wire)
  * every sketch exists (and, with --compile, compiles for its board)
"""
import json, os, re, shutil, struct, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMP = ROOT / "components"
SITE = ROOT / "site" / "components"

CATEGORIES = {"board", "sensor", "module", "output", "display", "wireless", "power", "ic", "basic"}
KINDS = {
    # boards
    "power", "gnd", "gpio", "input", "strap", "flash", "uart", "ctl", "analog", "nc",
    # modules
    "sig_in", "sig_out", "io",
    # discrete parts
    "lead", "anode", "cathode",
}
REQUIRED = ["id", "name", "category", "summary", "pins", "parts", "specs", "gotchas", "sources", "code", "model_notes"]
ID = re.compile(r"^[A-Za-z0-9_]+$")


def glb_names(path):
    """Node names straight from a .glb's JSON chunk (no three.js renaming)."""
    data = path.read_bytes()
    magic, _, _ = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF", "not a glb"
    n, kind = struct.unpack_from("<I4s", data, 12)
    assert kind == b"JSON"
    gltf = json.loads(data[20:20 + n])
    return {nd.get("name", "") for nd in gltf.get("nodes", [])}


def load_all():
    comps = {}
    for d in sorted(COMP.iterdir()):
        f = d / "component.json"
        if f.exists():
            comps[d.name] = json.loads(f.read_text(encoding="utf-8"))
            caps = d / "pincaps.json"
            if caps.exists():
                comps[d.name]["_caps"] = json.loads(caps.read_text(encoding="utf-8"))
    return comps


# Pin capabilities live in an optional components/<id>/pincaps.json next to component.json:
#   {"sources": [{label, url, used_for}], "pins": {"<pin id>": {"caps": [...], "note": "...", "src": [0]}}}
CAPS = {
    "adc", "adc1", "adc2", "dac", "pwm", "touch", "interrupt", "wake", "rtc",
    "i2c_sda", "i2c_scl", "spi_sck", "spi_mosi", "spi_miso", "spi_cs",
    "uart_tx", "uart_rx", "i2s", "can_tx", "can_rx", "usb_dp", "usb_dm",
    "jtag", "swd", "led", "rgb_led", "button", "strap", "flash", "psram", "input_only", "output_only",
}


PROJ = ROOT / "projects"


def load_projects():
    """projects/<id>/project.json: a guided build that wires several parts to one board."""
    out = {}
    if PROJ.exists():
        for d in sorted(PROJ.iterdir()):
            f = d / "project.json"
            if f.exists():
                out[d.name] = json.loads(f.read_text(encoding="utf-8"))
    return out


def check_link(a, b, w, va=None, vb=None):
    """Problems with joining pin a of one part to pin b of another (va/vb: each part's supply voltage)."""
    out = []
    ka, kb = a["kind"], b["kind"]
    if "nc" in (ka, kb):
        out.append("a not-connected pin is wired")
    if (ka == "gnd") != (kb == "gnd"):
        out.append(f"{a['name']} and {b['name']}: ground may only join ground")
    outs = ("sig_out",)
    if ka in outs and kb in outs:
        out.append(f"two outputs ({a['name']}, {b['name']}) are tied together")
    for src, dst, vs in ((a, b, va), (b, a, vb)):
        if src["kind"] == "anode" or dst["kind"] == "anode":
            other = dst if src["kind"] == "anode" else src
            if other["kind"] in ("sig_out", "power") and not w.get("via"):
                out.append(f"an LED anode driven from {other['name']} needs a series resistor ('via')")
            break
    for src, dst, vs in ((a, b, va), (b, a, vb)):
        if src["kind"] in ("sig_out", "io") and dst["kind"] in ("sig_in", "io"):
            drives = src.get("drives_v", 0)
            if drives == "vcc":
                drives = vs or 0
            need = dst.get("min_high_v", 0)
            if need and drives and drives < need and not w.get("via"):
                out.append(f"{src['name']} gives {drives} V for a high, but {dst['name']} needs {need} V")
        if src["kind"] == "power" and "volts" in src and dst["kind"] == "power" and "accepts" in dst:
            lo, hi = dst["accepts"]
            if not (lo <= src["volts"] <= hi):
                out.append(f"{src['name']} supplies {src['volts']} V but {dst['name']} accepts {lo}-{hi} V")
    return out


def check_project(pid, pj, comps, errs):
    E = lambda m: errs.append(f"project {pid}: {m}")
    for k in ("id", "title", "summary", "level", "board", "parts", "wiring", "steps", "code"):
        if k not in pj:
            E(f"missing '{k}'")
    if pj.get("id") != pid:
        E("id does not match folder name")
    board = comps.get(pj.get("board"))
    if not board or board["category"] != "board":
        E(f"board '{pj.get('board')}' is not a board on the site"); return
    refs = {}
    for p in pj.get("parts", []):
        if p.get("id") not in comps:
            E(f"part '{p.get('id')}' does not exist"); continue
        refs[p["ref"]] = comps[p["id"]]
    bpins = {q["id"]: q for q in board["pins"]}
    # A part's supply: the board rail its power pin is wired to, or (like supply_of) the highest rail one of its
    # plain leads is wired to, e.g. a potentiometer's end on 5V.
    supply, lead_v = {}, {}
    for w in pj.get("wiring", []):
        ref, _, pin = w.get("from", "").partition(":")
        if ref in refs and w.get("to") in bpins:
            sp = next((q for q in refs[ref]["pins"] if q["id"] == pin), None)
            bq = bpins[w["to"]]
            if sp and bq["kind"] == "power":
                if sp["kind"] == "power":
                    supply[ref] = bq.get("volts")
                else:
                    lead_v[ref] = max(lead_v.get(ref, 0), bq.get("volts") or 0)
    for ref, v in lead_v.items():
        supply.setdefault(ref, v)
    for w in pj.get("wiring", []):
        ref, _, pin = w.get("from", "").partition(":")
        if ref not in refs:
            E(f"wire from unknown part ref '{ref}'"); continue
        sp = next((q for q in refs[ref]["pins"] if q["id"] == pin), None)
        if ":" in w.get("to", ""):                       # part-to-part wire, e.g. a 74HC595 output to an LED
            ref2, _, pin2 = w["to"].partition(":")
            tp = next((q for q in refs.get(ref2, {}).get("pins", []) if q["id"] == pin2), None)
            if not sp or not tp:
                E(f"wire {w['from']} -> {w['to']}: unknown part or pin"); continue
            for m in check_link(sp, tp, w, supply.get(ref), supply.get(ref2)):
                E(f"{w['from']} -> {w['to']}: {m}")
            continue
        bp = bpins.get(w.get("to"))
        if not sp:
            E(f"{ref} has no pin '{pin}'"); continue
        if not bp:
            E(f"{board['id']} has no pin '{w.get('to')}'"); continue
        for m in check_wire(refs[ref], sp, board, bp, dict(w, supply_v=supply.get(ref))):
            E(f"{w['from']} -> {w['to']}: {m}")
    if not (PROJ / pid / pj.get("code", {}).get("file", "_")).exists():
        E("code file missing")
    if len(pj.get("steps", [])) < 3:
        E("needs at least 3 steps")


def check_caps(cid, c, errs):
    pc = c.get("_caps")
    if not pc:
        return
    E = lambda m: errs.append(f"{cid}: pincaps: {m}")
    srcs = pc.get("sources", [])
    if not srcs:
        E("needs at least one source")
    for s in srcs:
        if not (s.get("label") and s.get("url", "").startswith(("http://", "https://")) and s.get("used_for")):
            E(f"source needs label, url and used_for: {s}")
    pins = {p["id"] for p in c.get("pins", [])}
    for pid, info in pc.get("pins", {}).items():
        if pid not in pins:
            E(f"unknown pin '{pid}'")
        for cap in info.get("caps", []):
            if cap not in CAPS:
                E(f"pin {pid}: unknown capability '{cap}' (allowed: {', '.join(sorted(CAPS))})")
        if not info.get("caps") and not info.get("note"):
            E(f"pin {pid}: needs caps or a note")
        for i in info.get("src", []):
            if not (isinstance(i, int) and 0 <= i < len(srcs)):
                E(f"pin {pid}: src index {i} is not a source")
        if not info.get("src"):
            E(f"pin {pid}: say which source (src) backs it")


def check_component(cid, c, errs):
    E = lambda m: errs.append(f"{cid}: {m}")
    for k in REQUIRED:
        if k not in c:
            E(f"missing field '{k}'")
    if c.get("id") != cid:
        E(f"id '{c.get('id')}' does not match folder name")
    if c.get("category") not in CATEGORIES:
        E(f"category '{c.get('category')}' not one of {sorted(CATEGORIES)}")
    seen = set()
    for p in c.get("pins", []):
        pid = p.get("id", "")
        if not ID.match(pid):
            E(f"pin id '{pid}' must be letters, digits or _")
        if pid in seen:
            E(f"duplicate pin id '{pid}'")
        seen.add(pid)
        if p.get("kind") not in KINDS:
            E(f"pin {pid}: kind '{p.get('kind')}' not one of {sorted(KINDS)}")
        if not p.get("text"):
            E(f"pin {pid}: no explanation text")
        if p.get("kind") == "power" and "volts" not in p and "accepts" not in p:
            E(f"pin {pid}: power pins need 'volts' (supplies) or 'accepts' (consumes)")
    for lib in (c.get("code") or {}).get("libraries", []):
        if lib in ("SoftwareSerial", "Wire", "SPI", "EEPROM", "HID", "Keyboard", "Mouse"):
            E(f"library '{lib}' ships with the board core; it is not a Library Manager package, leave it out of 'libraries'")
    if c.get("category") == "board" and "max_input_v" not in c:
        E("boards need 'max_input_v' (highest safe voltage on a GPIO)")
    for s in c.get("sources", []):
        if not str(s.get("url", "")).startswith(("https://", "http://")):
            E(f"source '{s.get('label')}' needs a web url")
        if not s.get("used_for"):
            E(f"source '{s.get('label')}' must say what it was used for")
    if not c.get("sources"):
        E("no sources: every fact needs one")

    glb = SITE / cid / "model.glb"
    if "--no-models" in sys.argv:
        pass
    elif not glb.exists():
        E("no model.glb (run tools/build_models.py)")
    else:
        names = glb_names(glb)
        pa = {n[3:] for n in names if n.startswith("P__")}
        ca = {n[3:] for n in names if n.startswith("C__")}
        pins = {p["id"] for p in c.get("pins", [])}
        parts = {p["id"] for p in c.get("parts", [])}
        for x in sorted(pins - pa):
            E(f"pin '{x}' has no anchor P__{x} in the model")
        for x in sorted(pa - pins):
            E(f"model has anchor P__{x} but no such pin in component.json")
        for x in sorted(parts - ca):
            E(f"part '{x}' has no anchor C__{x} in the model")
        for x in sorted(ca - parts):
            E(f"model has anchor C__{x} but no such part in component.json")

    code = c.get("code", {})
    if not (COMP / cid / code.get("file", "-")).exists():
        E(f"sketch {code.get('file')} not found")
    if not code.get("fqbn"):
        E("code needs an 'fqbn' (board to compile for)")


def check_wire(src, spin, board, bpin, w=None):
    """Return a list of problems with wiring module pin `spin` to board pin `bpin`."""
    out = []
    sk, bk = spin["kind"], bpin["kind"]
    bname = f"{board['name']} {bpin['name']}"
    via = (w or {}).get("via")
    if (w or {}).get("tie"):                     # an input deliberately tied to a rail (e.g. LCD RW to GND)
        if sk == "sig_in" and bk in ("gnd", "power"):
            return out
        out.append(f"'tie' is only for tying an input pin to GND or a supply, not {spin['name']} to {bname}")
        return out
    if sk == "anode":
        if bk == "power" and not via:
            out.append(f"{spin['name']} straight onto {bname} has nothing limiting the current; add a series resistor ('via')")
        elif bk in ("gpio", "analog", "strap") and not via:
            out.append(f"an LED on {bname} with no series resistor draws more than the pin can give; add one ('via')")
        elif bk in ("gnd", "flash", "uart", "nc", "input"):
            out.append(f"{spin['name']} (anode) cannot be driven from {bname}")
        return out
    if sk == "power" and "accepts" not in spin:   # a supply (battery, regulator output) wired to the board
        v = spin.get("volts", 0)
        if bk == "power":
            if "accepts" not in bpin:
                out.append(f"{spin['name']} supplies {v} V but {bname} is also a supply; never tie two supplies together")
            elif not (bpin["accepts"][0] <= v <= bpin["accepts"][1]):
                lo, hi = bpin["accepts"]
                out.append(f"{spin['name']} supplies {v} V but {bname} accepts {lo}-{hi} V")
        elif bk in ("analog", "gpio"):
            if v > board["max_input_v"] and not via:
                out.append(f"{spin['name']} is {v} V, above {board['name']}'s {board['max_input_v']} V input limit; use a divider ('via')")
        else:
            out.append(f"{spin['name']} is a supply and cannot go to {bname}")
        return out
    if sk == "power":
        lo, hi = spin["accepts"]
        if bk != "power":
            out.append(f"{spin['name']} is a power input but {bname} is not a power pin")
        elif not (lo <= bpin["volts"] <= hi):
            out.append(f"{spin['name']} accepts {lo}-{hi} V but {bname} supplies {bpin['volts']} V")
    elif sk == "gnd":
        if bk != "gnd":
            out.append(f"{spin['name']} is ground but {bname} is not")
    elif sk == "nc":
        out.append(f"{spin['name']} is not connected on this part; do not wire it")
    elif sk == "cathode":
        if bk not in ("gnd", "gpio", "analog", "strap"):
            out.append(f"{spin['name']} (cathode) goes to ground or a pin that sinks current, not {bname}")
    elif sk == "lead":
        if bk in ("flash", "uart", "nc"):
            out.append(f"{bname} is a {bk} pin; leave it alone")
    else:
        if bk == "power" and via and re.search(r"\d\s*[kKmM]?\s*(ohm|Ω)", str(via), re.I):
            # a pull-up: the line idles at that rail's voltage, so the rail must be safe for the board's inputs
            if bpin.get("volts", 0) > board["max_input_v"]:
                out.append(f"a pull-up to {bname} ({bpin.get('volts')} V) lifts {spin['name']} above "
                           f"{board['name']}'s {board['max_input_v']} V input limit; pull up to the 3.3 V rail instead")
            return out
        if bk in ("power", "gnd", "nc", "flash", "ctl"):
            out.append(f"{spin['name']} is a signal but {bname} is a {bk} pin")
        if sk in ("sig_in", "io") and bk == "input":
            out.append(f"{spin['name']} must be driven, but {bname} is input-only")
        drives = spin.get("drives_v", 0)
        if drives == "vcc":                      # output high = whatever the part is powered from
            if w and "supply_v" in w and w["supply_v"] is None and not via and sk in ("sig_out", "io"):
                out.append(f"{spin['name']} swings to the part's own supply, but no supply pin is wired to "
                           f"{board['name']}, so its level is unknown; wire the supply to the board or add a divider ('via')")
            drives = (w or {}).get("supply_v") or 0
        if sk in ("sig_out", "io") and drives > board["max_input_v"]:
            out.append(f"{spin['name']} outputs {drives} V, above {board['name']}'s {board['max_input_v']} V input limit")
        need = spin.get("min_high_v", 0)
        if sk in ("sig_in", "io") and need > board.get("logic_v", 0):
            out.append(f"{spin['name']} needs at least {need} V for a high, {board['name']} only gives {board['logic_v']} V")
        if bk == "uart":
            out.append(f"{bname} is the USB serial line; wiring a module there breaks uploads")
    return out


def supply_of(c, comps):
    """Volts of the board pin this part's power input is wired to (None if not wired)."""
    pins = {p["id"]: p for p in c.get("pins", [])}
    seen = []
    for w in (c.get("wiring") or []):
        p = pins.get(w["pin"])
        bid, _, bp = w["to"].partition(":")
        q = next((q for q in comps.get(bid, {}).get("pins", []) if q["id"] == bp), None)
        if p and q and q["kind"] == "power":
            if p["kind"] == "power":
                return q.get("volts")
            seen.append(q.get("volts") or 0)      # e.g. a pot's end lead on 5V
    return max(seen) if seen else None


def check_wiring(cid, c, comps, errs):
    pins = {p["id"]: p for p in c.get("pins", [])}
    sv = supply_of(c, comps)
    for w in (c.get("wiring") or []):
        w = dict(w, supply_v=sv)
        bid, _, bp = w["to"].partition(":")
        if w["pin"] not in pins:
            errs.append(f"{cid}: wiring uses unknown pin '{w['pin']}'"); continue
        if bid not in comps:
            errs.append(f"{cid}: wiring targets unknown component '{bid}'"); continue
        bpins = {p["id"]: p for p in comps[bid]["pins"]}
        if bp not in bpins:
            errs.append(f"{cid}: wiring targets unknown pin '{bid}:{bp}'"); continue
        for m in check_wire(c, pins[w["pin"]], comps[bid], bpins[bp], w):
            errs.append(f"{cid}: wiring {w['pin']} -> {w['to']}: {m}")


def fetch_ok(url):
    """(ok, reason). Slow publisher servers get a long wait and one retry; a timeout is not a dead link."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (iot-visualized link check)"})
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status == 200, r.status
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 3:
                return False, e                  # 404, 403...: a real answer, no retry
            time.sleep(10 * attempt)             # 502/503/504: the publisher's server is struggling; try again
        except Exception as e:
            if attempt == 3:
                return False, e
            time.sleep(5)


def check_links(comps, errs):
    seen = {}                                    # many parts cite the same datasheet: fetch each URL once
    for cid, c in comps.items():
        for s in c.get("sources", []) + (c.get("_caps") or {}).get("sources", []):
            if s["url"] not in seen:
                seen[s["url"]] = fetch_ok(s["url"])
                print(f"  {'ok ' if seen[s['url']][0] else 'BAD'} {s['url']}")
            ok, why = seen[s["url"]]
            if not ok:
                errs.append(f"{cid}: source link failed: {s['url']} ({why})")


def find_cli():
    for c in (os.environ.get("ARDUINO_CLI"), shutil.which("arduino-cli"),
              r"C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe"):
        if c and Path(c).exists():
            return c
    return None


def compile_all(comps, errs):
    cli = find_cli()
    if not cli:
        errs.append("--compile: arduino-cli not found (set ARDUINO_CLI)"); return
    # Libraries go to a project-local folder (git-ignored), so the check never depends on,
    # or writes into, whatever is in the user's own Arduino sketchbook.
    env = dict(os.environ)
    env.setdefault("ARDUINO_DIRECTORIES_USER", str(ROOT / ".cache" / "arduino"))
    run = lambda *a: subprocess.run([cli, *a], capture_output=True, text=True, env=env,
                                    encoding="utf-8", errors="replace")
    only_ids = set(filter(None, os.environ.get("ONLY", "").split(",")))
    libs = sorted({l for cid, c in comps.items() if (not only_ids or cid in only_ids) and c["code"]["fqbn"] not in ("python", "micropython")
                   for l in c["code"].get("libraries", [])})   # python parts list pip packages
    if libs:
        r = run("lib", "install", *libs)
        if r.returncode != 0:
            errs.append(f"could not install libraries {libs}:\n{r.stderr[-800:]}")
    only = set(filter(None, os.environ.get("ONLY", "").split(",")))
    for cid, c in comps.items():
        if only and cid not in only:
            continue
        if c["code"]["fqbn"] in ("python", "micropython"):
            import py_compile
            try:
                py_compile.compile(str(COMP / cid / c["code"]["file"]), doraise=True)
                print(f"  ok  {cid:<18} {c['code']['fqbn']}")
            except py_compile.PyCompileError as e:
                errs.append(f"{cid}: python sketch does not compile: {e}")
            continue
        sk = (COMP / cid / c["code"]["file"]).parent
        r = run("compile", "--fqbn", c["code"]["fqbn"], str(sk))
        size = re.search(r"Sketch uses (\d+) bytes", r.stdout)
        print(f"  {'ok ' if r.returncode == 0 else 'BAD'} {cid:<18} {c['code']['fqbn']:<20} {size.group(1) + ' bytes' if size else ''}")
        if r.returncode != 0:
            errs.append(f"{cid}: sketch does not compile:\n{r.stderr[-1500:]}")
    for pid, pj in load_projects().items():
        if only and pid not in only:
            continue
        plibs = [l for l in pj["code"].get("libraries", []) if l not in libs]
        if plibs and run("lib", "install", *plibs).returncode != 0:
            errs.append(f"project {pid}: could not install libraries {plibs}")
        r = run("compile", "--fqbn", pj["code"]["fqbn"], str((PROJ / pid / pj["code"]["file"]).parent))
        print(f"  {'ok ' if r.returncode == 0 else 'BAD'} project {pid:<22} {pj['code']['fqbn']}")
        if r.returncode != 0:
            errs.append(f"project {pid}: sketch does not compile:\n{r.stderr[-1500:]}")


def main():
    comps = load_all()
    errs = []
    for cid, c in comps.items():
        check_component(cid, c, errs)
        check_caps(cid, c, errs)
    for cid, c in comps.items():
        check_wiring(cid, c, comps, errs)
    projects = load_projects()
    for pid, pj in projects.items():
        check_project(pid, pj, comps, errs)
    if "--online" in sys.argv:
        print("checking source links")
        check_links(comps, errs)
    if "--compile" in sys.argv:
        print("compiling sketches")
        compile_all(comps, errs)
    n_pins = sum(len(c["pins"]) for c in comps.values())
    n_wires = sum(len((c.get("wiring") or [])) for c in comps.values())
    if errs:
        print(f"\n{len(errs)} problem(s):")
        for e in errs:
            print("  x", e)
        sys.exit(1)
    print(f"ok: {len(comps)} components, {n_pins} pins, {n_wires} wires checked")


if __name__ == "__main__":
    main()
