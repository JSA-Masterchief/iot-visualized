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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chipfacts  # noqa: E402  (chip-level pin knowledge, data/chips)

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
    chipfacts.attach(comps)                      # per-pin traps from data/chips (strapping, flash, ADC2 + Wi-Fi ...)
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


def _n(v):
    """A number as the browser prints it (9.0 -> 9), so check_link and checkLink word a message alike."""
    return str(int(v)) if isinstance(v, float) and v == int(v) else str(v)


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
                out.append(f"{src['name']} gives {_n(drives)} V for a high, but {dst['name']} needs {_n(need)} V")
        if src["kind"] == "power" and "volts" in src and dst["kind"] == "power" and "accepts" in dst:
            lo, hi = dst["accepts"]
            if not (lo <= src["volts"] <= hi):
                out.append(f"{src['name']} supplies {_n(src['volts'])} V but {dst['name']} accepts {_n(lo)}-{_n(hi)} V")
    return out


def check_project(pid, pj, comps, errs):
    E = lambda m: errs.append(f"project {pid}: {m}")
    for k in ("id", "title", "summary", "level", "board", "parts", "wiring", "steps", "code"):
        if k not in pj:
            E(f"missing '{k}'")
    if pj.get("id") != pid:
        E("id does not match folder name")
    for m in contributor_problems(pj):
        E(m)
    if pj.get("level") not in ("beginner", "intermediate", "advanced"):
        E(f"level must be beginner, intermediate or advanced, not {pj.get('level')!r}")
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


GH_HANDLE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def contributor_problems(obj):
    """Optional 'contributor': a GitHub handle (or a list of them) credited on the part/project page. Handles only, no emails."""
    v = obj.get("contributor")
    if v is None:
        return []
    hs = [v] if isinstance(v, str) else v
    if not isinstance(hs, list) or not hs:
        return ["'contributor' must be a GitHub handle or a non-empty list of handles"]
    return [f"contributor '{h}' is not a GitHub handle (letters, digits, hyphens; no @, no email)" for h in hs
            if not (isinstance(h, str) and GH_HANDLE.match(h))]


def check_component(cid, c, errs):
    E = lambda m: errs.append(f"{cid}: {m}")
    for k in REQUIRED:
        if k not in c:
            E(f"missing field '{k}'")
    if c.get("id") != cid:
        E(f"id '{c.get('id')}' does not match folder name")
    if c.get("category") not in CATEGORIES:
        E(f"category '{c.get('category')}' not one of {sorted(CATEGORIES)}")
    for s in c.get("specs", []):
        if not (isinstance(s, (list, tuple)) and len(s) == 2 and all(isinstance(x, str) and x.strip() for x in s)):
            E(f"spec {s!r} must be a [name, value] pair of non-empty strings")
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
    for m in contributor_problems(c):
        E(m)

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


SIGNAL_KINDS = ("sig_in", "sig_out", "io", "anode", "cathode", "lead")


def pin_advice(spin, board, bpin, w=None):
    """Advice (not errors) from the chip-level facts on the board pin (bpin['traps'], see tools/chipfacts.py).
    Kept equal to pinAdvice() in site/assets/rules.js (tests/test_rules_js.py compares them)."""
    out = []
    sk = spin["kind"]
    if (w or {}).get("tie") or sk not in SIGNAL_KINDS:
        return out
    bname = f"{board['name']} {bpin['name']}"
    analog = "analog" in str(spin.get("text", "")).lower()
    for t in bpin.get("traps") or []:
        k = t["kind"]
        if k == "strap" and sk in SIGNAL_KINDS:
            out.append(f"{bname} is a boot-strapping pin ({t['title']}): what {spin['name']} does to it at reset can change how the board boots")
        elif k == "flash":
            out.append(f"{bname} is wired to the flash ({t['title']}); do not connect {spin['name']} to it")
        elif k == "usb" and sk in SIGNAL_KINDS:
            out.append(f"{bname} is a USB data pin; using it for {spin['name']} takes it away from USB")
        elif k in ("input_only", "analog_only") and sk in ("sig_in", "io", "anode", "cathode") and bpin["kind"] != "input":
            out.append(f"{bname} is input-only ({t['title']}); it cannot drive {spin['name']}")
        elif k == "adc_wifi" and analog and "Wi-Fi" in (board.get("interfaces") or []):
            out.append(f"{bname} is on ADC2, which Wi-Fi also uses: reading {spin['name']} with analogRead can fail while Wi-Fi is on")
        elif k == "adc_unstable" and analog:
            out.append(f"{bname} is on ADC2, whose results are not stable on this chip: use an ADC1 pin for {spin['name']}")
    return out


ADVICE = []                                      # chip-fact advice found while checking wires (printed, never fatal)


# ---------- net-level rules (same answers as netRules() in site/assets/rules.js; tests/test_rules_js.py compares them) ----------
_HEX = re.compile(r"0x[0-9a-f]{2}", re.I)
_CURRENT_LABELS = ["operating current", "working current", "active current", "supply current", "current draw", "current"]
_PULLUP_ON_BOARD = re.compile(r"(?:pull-?\s?ups?[^.]{0,40}\bon\s+the\s+(?:board|module|breakout)|\bon-?board[^.]{0,30}pull-?\s?ups?|with an? [^.]{0,12}pull-?\s?up on the board|built-?in[^.]{0,20}pull-?\s?ups?|internal pull-?\s?ups?[^.]{0,40}\b(?:enabled|wire)|pull-?\s?ups? (?:are )?(?:included|fitted))", re.I)
_PULLUP_NONE = re.compile(r"\b(?:no|without|has no|not have an?)\s+(?:on-?board\s+|external\s+)?pull-?\s?ups?", re.I)
_LEVEL_SHIFTER = re.compile(r"level[-_ ]?shift|txs01|bss138|pca9306|tca9517|logic-level-conv", re.I)
_OPEN_DRAIN = re.compile(r"open[- ]?drain|open[- ]?collector|wired-or", re.I)
_FLEX = re.compile(r"\bto\b|jumper|solder|addr\b|sdo|a0|a1|selectable|set by|up to|\bor\b|;", re.I)


def _fmt_v(v):
    r = int(v * 100 + 0.5) / 100 if v >= 0 else -int(-v * 100 + 0.5) / 100
    return str(int(r)) if r == int(r) else str(r)


def _ma_text(v):
    return f"{_fmt_v(v / 1000)} A" if v >= 1000 else f"{_fmt_v(v * 1000)} uA" if v < 1 else f"{_fmt_v(v)} mA"


def i2c_address(specs):
    """{'addr': [ints], 'fixed': bool} from a part's specs, or None when the data has no I2C address."""
    row = next((r for r in (specs or []) if re.search("address", r[0], re.I) and not re.search("(mac|ip|bluetooth|ble|memory|register)", r[0], re.I)), None)
    if not row:
        return None
    toks = _HEX.findall(str(row[1]))
    if not toks:
        return None
    addr = list(dict.fromkeys(int(t, 16) for t in toks))
    return {"addr": addr, "fixed": not (_FLEX.search(str(row[1])) or len(addr) > 1)}


def part_current(specs):
    """{'ma': float, 'max': bool} from the part's own current figure, or None."""
    for lab in _CURRENT_LABELS:
        row = next((r for r in (specs or []) if r[0].lower() == lab), None)
        if not row:
            continue
        m = re.search(r"(\d+(?:\.\d+)?)\s*(ua|µa|microamp\w*|ma|a)\b", str(row[1]), re.I)
        if not m:
            continue
        u = m.group(2).lower()
        ma = float(m.group(1)) * (1000 if u == "a" else 1 if u == "ma" else 0.001)
        return {"ma": int(ma * 1000 + 0.5) / 1000, "max": bool(re.search(r"max|up to|peak|below|less than|or less", str(row[1]), re.I))}
    return None


def supply_limit(text):
    """mA a supply pin says it can give, from its text, or None."""
    m = re.search(r"(?:up to|about|only about|only|under|max(?:imum)?|can supply|supplies|gives?|provides?)\s+(?:of\s+)?~?(\d+(?:\.\d+)?)\s*(mA|A)\b|(\d+(?:\.\d+)?)\s*(mA|A)\s+(?:peak|max|maximum)\b", str(text or ""), re.I)
    if not m:
        return None
    v = float(m.group(1) if m.group(1) is not None else m.group(3))
    u = (m.group(2) if m.group(2) is not None else m.group(4)).lower()
    return v * 1000 if u == "a" else v


def i2c_role(pin):
    nm = str(pin.get("name") or "").strip()
    if re.match(r"^sda\d*$", nm, re.I):
        return "sda"
    if re.match(r"^scl\d*$", nm, re.I):
        return "scl"
    t = f"{pin.get('text') or ''} {' '.join(pin.get('tags') or [])}"
    d, c = bool(re.search(r"\bSDA\b", t)), bool(re.search(r"\bSCL\b", t))
    return "sda" if d and not c else "scl" if c and not d else None


def net_rules(net):
    """Problems that need the whole net. net = {name, volts, members: [{label, part, pin}], pullupV: [volts]}; returns [{sev, msg}]."""
    out, mem = [], net.get("members") or []
    who = lambda m: f"{m['label']} {m['pin']['name']}"
    ptxt = lambda m: f"{m['pin'].get('text') or ''} {' '.join(m['pin'].get('tags') or [])}"
    outs = [m for m in mem if m["pin"]["kind"] == "sig_out" and not _OPEN_DRAIN.search(ptxt(m))]
    if len({m["label"] for m in outs}) > 1:
        out.append({"sev": "error", "msg": f"output contention on {net['name']}: {', '.join(who(m) for m in outs)} all drive the same net"})
    roles = [(m, i2c_role(m["pin"])) for m in mem]
    roles = [(m, r) for m, r in roles if r]
    pullup_v = net.get("pullupV") or []
    for role in ("sda", "scl"):
        on = [m for m, r in roles if r == role]
        if len({m["label"] for m in on}) < 2:
            continue
        NAME = role.upper()
        has = bool(pullup_v) or any(_PULLUP_ON_BOARD.search(m["pin"].get("text") or "") for m in on)
        if not has:
            none = [m for m in on if _PULLUP_NONE.search(m["pin"].get("text") or "")]
            if none:
                out.append({"sev": "warn", "msg": f"I2C {NAME} ({net['name']}) has no pull-up resistor: {', '.join(m['label'] for m in none)} say they have none on the board; add 2.2 to 10 kOhm to the supply"})
            else:
                labels = ", ".join(sorted(set(m["label"] for m in on)))
                out.append({"sev": "info", "msg": f"I2C {NAME} ({net['name']}): no pull-up resistor is wired and the data does not say that any of {labels} has one on the board (most breakout boards do; bare chips and some boards do not)"})
        board = next((m for m in on if m["part"]["category"] == "board"), None)
        bus_v = max(pullup_v) if pullup_v else (board["part"].get("logic_v") if board else None)
        if bus_v is not None and not any(_LEVEL_SHIFTER.search(m["part"]["id"]) for m in mem):
            for m in on:
                if m["part"]["category"] == "board":
                    continue
                if re.search(r"5\s?v[- ]tolerant|5\s?v tolerant", ptxt(m), re.I):
                    continue
                part = m["part"]
                if part.get("max_input_v") is not None and part["max_input_v"] < bus_v:
                    out.append({"sev": "error", "msg": f"{who(m)} accepts at most {_fmt_v(part['max_input_v'])} V but the I2C bus {net['name']} sits at {_fmt_v(bus_v)} V: add a level shifter"})
                elif part.get("max_input_v") is None and part.get("logic_v") is not None and part["logic_v"] < bus_v:
                    out.append({"sev": "warn", "msg": f"{who(m)}: {part['name']} is a {_fmt_v(part['logic_v'])} V logic part (its data gives no 5 V tolerance) on an I2C bus at {_fmt_v(bus_v)} V: use a level shifter unless its page says it is tolerant"})
        if role == "sda":
            by_addr, unknown = {}, []
            for label, part in {m["label"]: m["part"] for m in on}.items():
                if part["category"] == "board":
                    continue
                a = i2c_address(part.get("specs"))
                if not a:
                    unknown.append(label)
                    continue
                for ad in a["addr"][:1]:
                    by_addr.setdefault(ad, []).append({"label": label, "fixed": a["fixed"]})
            for ad, lst in by_addr.items():
                if len(lst) > 1:
                    hx = "0x" + format(ad, "X").rjust(2, "0")
                    names = " and ".join(x["label"] for x in lst)
                    if all(x["fixed"] for x in lst):
                        out.append({"sev": "error", "msg": f"{names} both answer at I2C address {hx} on {net['name']} and it cannot be changed: they cannot share a bus (use a second bus or an I2C multiplexer)"})
                    else:
                        out.append({"sev": "warn", "msg": f"{names} both default to I2C address {hx} on {net['name']}: change one with its address jumpers or pin before they share a bus"})
            if unknown and len(on) > 1:
                out.append({"sev": "info", "msg": f"I2C {net['name']}: the data has no I2C address for {', '.join(unknown)}, so address clashes are not checked for it"})
    if net.get("volts") is not None:
        src = [m for m in mem if m["pin"]["kind"] == "power" and not m["pin"].get("accepts") and m["pin"].get("volts") is not None]
        loads = list({m["label"]: m for m in mem if m["pin"]["kind"] == "power" and m["pin"].get("accepts") and m["part"]["category"] != "board"}.values())
        if src and loads:
            known, missing = [], []
            for l in loads:
                c = part_current(l["part"].get("specs"))
                if c:
                    known.append({"label": l["label"], **c})
                else:
                    missing.append(l["label"])
            total = sum(k["ma"] for k in known)
            lim = [{"m": s, "ma": supply_limit(s["pin"].get("text"))} for s in src]
            lim = [x for x in lim if x["ma"] is not None]
            lst = ", ".join(f"{k['label']} {'up to ' if k['max'] else ''}{_ma_text(k['ma'])}" for k in known)
            if known:
                if not lim:
                    out.append({"sev": "info", "msg": f"current on {net['name']}: {lst} add up to {_ma_text(total)}; the data gives no current limit for {' / '.join(dict.fromkeys(who(s) for s in src))}, so it is not checked" + (f"; no current figure for {', '.join(missing)}" if missing else "")})
                else:
                    cap = min(x["ma"] for x in lim)
                    frm = next(x for x in lim if x["ma"] == cap)["m"]
                    tail = f" (and no figure for {', '.join(missing)})" if missing else ""
                    if total > cap:
                        out.append({"sev": "error", "msg": f"current on {net['name']}: {lst} add up to {_ma_text(total)}, more than the {_ma_text(cap)} that {who(frm)} can give{tail}"})
                    elif total > cap * 0.8:
                        out.append({"sev": "warn", "msg": f"current on {net['name']}: {lst} add up to {_ma_text(total)}, close to the {_ma_text(cap)} that {who(frm)} can give{tail}"})
                    elif missing:
                        out.append({"sev": "info", "msg": f"current on {net['name']}: known loads {_ma_text(total)} of {_ma_text(cap)} ({who(frm)}); no current figure for {', '.join(missing)}, so they are left out"})
            elif missing:
                out.append({"sev": "info", "msg": f"current on {net['name']}: the data has no current figure for {', '.join(missing)}, so the budget of {' / '.join(dict.fromkeys(who(s) for s in src))} is not checked"})
    return out


def project_nets(pj, comps):
    """The nets of a project as net_rules wants them (resistors in 'via' wires split a net in two, as on the real board)."""
    board = comps[pj["board"]]
    parts = {"board": board}
    for p in pj["parts"]:
        parts[p["ref"]] = comps[p["id"]]
    count = {}
    for r, c in parts.items():
        count[c["id"]] = count.get(c["id"], 0) + 1
    seen, label = {}, {}
    for r, c in parts.items():
        seen[c["id"]] = seen.get(c["id"], 0) + 1
        label[r] = f"{c['name']} #{seen[c['id']]}" if count[c["id"]] > 1 else c["name"]
    parent = {}

    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def ends(w):
        a = w["from"].partition(":")
        b = w["to"].partition(":") if ":" in w["to"] else ("board", ":", w["to"])
        return (a[0], a[2]), (b[0], b[2])
    splits = []
    for w in pj["wiring"]:
        a, b = ends(w)
        if w.get("via") and not w.get("tie"):
            find(a); find(b); splits.append((a, b))
        else:
            parent[find(a)] = find(b)
    pinof = lambda ref, pid: next((q for q in parts[ref]["pins"] if q["id"] == pid), None) if ref in parts else None
    first = {}
    for k in list(parent):                  # pins of one part that share a name and are ground or the same supply are one net
        q = pinof(*k)
        if q and (q["kind"] == "gnd" or (q["kind"] == "power" and not q.get("accepts"))):
            g = (k[0], q["kind"], q["name"], q.get("volts"))
            if g in first:
                parent[find(k)] = find(first[g])
            else:
                first[g] = k
    groups = {}
    for k in list(parent):
        groups.setdefault(find(k), []).append(k)
    pinof = lambda ref, pid: next((q for q in parts[ref]["pins"] if q["id"] == pid), None) if ref in parts else None
    nets, of = [], {}
    for g in groups.values():
        mem = [{"label": label[r], "part": {k: parts[r].get(k) for k in ("id", "name", "category", "interfaces", "logic_v", "max_input_v", "specs")}, "pin": pinof(r, pid)} for r, pid in g]
        mem = [m for m in mem if m["pin"]]
        sup = [m for m in mem if m["pin"]["kind"] == "power" and not m["pin"].get("accepts") and m["pin"].get("volts") is not None]
        gnd = [m for m in mem if m["pin"]["kind"] == "gnd"]
        bpin = [m for m in mem if m["part"]["category"] == "board" and m["pin"]["kind"] in ("gpio", "analog", "input", "strap", "ctl", "uart", "flash")]
        name = "GND" if gnd and not sup else (f"{sup[0]['pin']['name']} ({_fmt_v(sup[0]['pin']['volts'])} V)" if sup else (bpin[0]["pin"]["name"] if bpin else None))
        net = {"name": name, "volts": sup[0]["pin"]["volts"] if sup else None, "members": mem, "pullupV": []}
        nets.append(net)
        for k in g:
            of[k] = net
    n = 0
    for net in nets:
        if not net["name"]:
            n += 1
            net["name"] = f"N{n}"
    for a, b in splits:
        na, nb = of[a], of[b]
        if nb["volts"] is not None:
            na["pullupV"].append(nb["volts"])
        if na["volts"] is not None:
            nb["pullupV"].append(na["volts"])
    return nets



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
        for m in pin_advice(pins[w["pin"]], comps[bid], bpins[bp], w):
            ADVICE.append(f"{cid}: wiring {w['pin']} -> {w['to']}: {m}")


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
        for s in c.get("sources", []) + (c.get("_caps") or {}).get("sources", []) + (c.get("_chip") or {}).get("sources", []):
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
    n_info = 0
    for pid, pj in projects.items():
        check_project(pid, pj, comps, errs)
        if not any(e.startswith(f"project {pid}:") for e in errs):          # the net rules need a project that wires up
            for net in project_nets(pj, comps):
                for r in net_rules(net):
                    if r["sev"] == "error":
                        errs.append(f"project {pid}: {r['msg']}")
                    elif r["sev"] == "warn":
                        ADVICE.append(f"project {pid}: {r['msg']}")
                    else:
                        n_info += 1
    chipfacts.validate(comps, *chipfacts.load(), errs)
    if "--online" in sys.argv:
        only_links = set(filter(None, os.environ.get("ONLY", "").split(",")))
        print("checking source links" + (f" of {len(only_links)} changed part(s)" if only_links else ""))
        check_links({k: v for k, v in comps.items() if not only_links or k in only_links}, errs)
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
    n_traps = sum(len(p.get("traps", [])) for c in comps.values() for p in c["pins"])
    n_mapped = sum(1 for c in comps.values() for p in c["pins"] if "chipio" in p)
    if ADVICE:
        print(f"{len(ADVICE)} wiring note(s) from chip facts (advice, not errors):")
        for a in ADVICE:
            print("  -", a)
    print(f"net rules: {n_info} note(s) where the data has no figure (pull-ups, I2C addresses, current limits); not errors")
    print(f"chip facts: {n_mapped} board pins mapped to chip GPIOs, {n_traps} pin traps attached")
    print(f"ok: {len(comps)} components, {n_pins} pins, {n_wires} wires checked")


if __name__ == "__main__":
    main()
