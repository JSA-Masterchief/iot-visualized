"""Chip-level pin knowledge: the traps that burn people, per GPIO, each with a datasheet citation.

Data lives in data/chips/:
  <chip>.json    one MCU family: sources[], valid GPIO range, aliases, facts[] (per-GPIO or chip-wide '*')
  variants.json  pin-name -> GPIO tables copied from official Arduino core variant headers (each with its URL)
  boards.json    which chip a board uses, and how its header pins map to that chip's GPIOs

attach(comps) copies the facts onto each board's pins (pin['traps']) and the chip-wide ones onto the board
(c['_chip']), so the checker, the site build and (through the API JSON) the browser rules all see the same data.
validate(...) is called from tools/check.py.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data" / "chips"

KINDS = {"strap", "flash", "psram", "usb", "jtag", "uart", "input_only", "no_pull", "adc", "adc_wifi", "adc_unstable",
         "analog_only", "voltage", "current", "pull", "spi_ss", "board", "nfc", "lowfreq", "dac"}
SEVS = ("danger", "warn", "info")
SKIP_PIN_KINDS = {"power", "gnd", "ctl", "nc"}
CAPS_OK = {"pwm", "adc", "dac", "touch", "i2c_sda", "i2c_scl", "spi_sck", "spi_mosi", "spi_miso", "spi_cs", "uart_tx", "uart_rx", "i2s", "interrupt"}
SYN = {"MI": "MISO", "MO": "MOSI"}                   # Adafruit silkscreen names for the variant tables
DIRECT = re.compile(r"^(?:IO|GPIO|GP|G|E)?(\d+)$")


def load():
    chips, variants, boards = {}, {}, {}
    if not DIR.exists():
        return chips, variants, boards
    for f in sorted(DIR.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if f.stem == "variants":
            variants = d
        elif f.stem == "boards":
            boards = {k: v for k, v in d.items() if not k.startswith("_")}
        else:
            chips[f.stem] = d
    return chips, variants, boards


def tokens(pin):
    out = [pin["id"], pin["name"]]
    out += [t for t in re.split(r"[/ ()]+", pin["name"]) if t]
    return list(dict.fromkeys(out))


def resolve(pin, spec, chip, variant):
    """The chip GPIO key (a string) this header pin is wired to, or None. Order: explicit map, variant table, chip alias, direct number."""
    if pin["id"] in spec.get("map", {}):
        return str(spec["map"][pin["id"]])
    if pin["id"] in spec.get("skip", []) or pin["kind"] in SKIP_PIN_KINDS:
        return None
    for t in tokens(pin):
        if variant and (t in variant["pins"] or SYN.get(t) in variant["pins"]):
            return str(variant["pins"][t if t in variant["pins"] else SYN[t]])
        if t in chip.get("aliases", {}) and pin["kind"] in ("uart", "gpio", "io", "sig_in", "sig_out", "analog", "input", "strap", "flash"):
            return str(chip["aliases"][t])
        if spec.get("direct"):
            m = DIRECT.match(t)
            if m:
                return str(int(m.group(1)))
        if t in chip.get("also", []):
            return t
    return None


def valid_key(chip, k):
    v = chip.get("valid", {})
    if k in chip.get("also", []):
        return True
    if "re" in v:
        return re.fullmatch(v["re"], k) is not None
    return k.isdigit() and v.get("min", 0) <= int(k) <= v.get("max", 999)


def trap(f):
    return {"kind": f["kind"], "sev": f["sev"], "title": f["title"], "text": f["text"], "ref": f["ref"], "src": f["src"]}


BLOCKS = {"input_only", "analog_only", "flash"}


def add_caps(c, chip, p, key, traps):
    """Chip-level capabilities (e.g. PWM on any GPIO through the GPIO matrix) become entries in the board's pincaps data,
    so the pin table, the comparisons and the guides count them like any other capability. Source: the chip's own document."""
    if not chip.get("caps"):
        return
    pc = c.setdefault("_caps", {"sources": [], "pins": {}})
    kinds = {t["kind"] for t in traps}
    for cp in chip["caps"]:
        ok = (key in [str(g) for g in cp["gpios"]]) if cp["gpios"] != "output" else             (p["kind"] in ("gpio", "analog", "strap", "io", "uart") and not kinds & BLOCKS)
        if not ok:
            continue
        idxs = []
        for i in cp["src"]:
            s = chip["sources"][i]
            row = {"label": s["label"], "url": s["url"], "used_for": f"{cp['cap']} on this chip: {cp['ref']}"}
            if row not in pc["sources"]:
                pc["sources"].append(row)
            idxs.append(pc["sources"].index(row))
        e = pc["pins"].setdefault(p["id"], {"caps": [], "src": []})
        if cp["cap"] not in e.get("caps", []):
            e.setdefault("caps", []).append(cp["cap"])
            e["src"] = sorted(set(e.get("src", [])) | set(idxs))


def attach(comps, chips=None, variants=None, boards=None):
    """comps: {id: component}. Adds pin['chipio'], pin['traps'] and c['_chip'] to every board that has an entry in boards.json."""
    if chips is None:
        chips, variants, boards = load()
    n = 0
    for cid, spec in boards.items():
        c = comps.get(cid)
        chip = chips.get(spec.get("chip"))
        if not c or not chip:
            continue
        var = variants.get(spec.get("variant")) if spec.get("variant") else None
        srcs = list(chip["sources"])
        if var:
            srcs.append({"label": var["label"], "url": var["url"], "used_for": "which chip GPIO each header pin is"})
        by = {}
        drop = set(spec.get("drop", []))
        general = [trap(f) for f in chip["facts"] if f["gpios"] == "*" and f["id"] not in drop]
        for f in chip["facts"]:
            if f["gpios"] != "*" and f["id"] not in drop:
                for g in f["gpios"]:
                    by.setdefault(g, []).append(f)
        mapped = 0
        for p in c["pins"]:
            k = resolve(p, spec, chip, var)
            if k is None:
                continue
            p["chipio"] = k
            mapped += 1
            ts = [trap(f) for f in by.get(k, [])]
            caps = set(p.get("caps", [])) | set(((c.get("_caps") or {}).get("pins", {}).get(p["id"]) or {}).get("caps", []))
            strap = next((t for t in ts if t["kind"] == "strap"), None)
            if strap and caps & {"led", "rgb_led", "button"}:
                what = "LED" if caps & {"led", "rgb_led"} else "button"
                ts.append({"kind": "strap", "sev": "warn", "title": f"On-board {what} on a strapping pin",
                           "text": f"This board connects its {what} to this pin, which the chip also reads at reset ({strap['title']}). "
                                   f"The {what}'s circuit can pull the pin to a level that changes the boot; keep that in mind before adding your own load.",
                           "ref": strap["ref"], "src": strap["src"]})
            ts.sort(key=lambda t: SEVS.index(t["sev"]))
            if ts:
                p["traps"] = ts
            add_caps(c, chip, p, k, ts)
        c["_chip"] = {"id": chip["id"], "name": chip["name"], "sources": srcs, "general": general, "mapped": mapped, "drop_why": spec.get("drop_why", ""),
                      "map_note": (f"Header pins matched to chip GPIOs with the {var['label']} table." if var
                                   else "Header pins matched to chip GPIOs by the pin names printed on the board (IOn / GPIOn / GPn = GPIO n)."
                                   if spec.get("direct") else "Header pins matched to chip pins by the core's pin tables.")}
        n += 1
    return n


def validate(comps, chips, variants, boards, errs):
    E = lambda m: errs.append(f"chip data: {m}")
    for cid, chip in chips.items():
        srcs = chip.get("sources", [])
        if not srcs:
            E(f"{cid}: needs sources")
        for s in srcs:
            if not (s.get("label") and s.get("url", "").startswith(("http://", "https://")) and s.get("used_for")):
                E(f"{cid}: source needs label, url and used_for: {s}")
        seen = set()
        for cp in chip.get("caps", []):
            w = f"{cid}/cap {cp.get('id')}"
            if cp.get("cap") not in CAPS_OK:
                E(f"{w}: unknown capability '{cp.get('cap')}'")
            if not (cp.get("ref") and cp.get("text") and cp.get("src")):
                E(f"{w}: needs ref, text and src")
            for i in cp.get("src", []):
                if not (isinstance(i, int) and 0 <= i < len(srcs)):
                    E(f"{w}: src index {i} is not a source")
            if cp.get("gpios") != "output":
                for g in cp.get("gpios") or []:
                    if not valid_key(chip, str(g)):
                        E(f"{w}: unknown GPIO '{g}' for {cid}")
        for f in chip.get("facts", []):
            w = f"{cid}/{f.get('id')}"
            if f.get("id") in seen:
                E(f"{w}: duplicate fact id")
            seen.add(f.get("id"))
            if f.get("kind") not in KINDS:
                E(f"{w}: unknown kind '{f.get('kind')}' (allowed: {', '.join(sorted(KINDS))})")
            if f.get("sev") not in SEVS:
                E(f"{w}: sev must be one of {SEVS}")
            for k in ("title", "text", "ref"):
                if not f.get(k):
                    E(f"{w}: missing '{k}' (every fact needs a datasheet section/table reference)")
            if not f.get("src"):
                E(f"{w}: say which source (src) backs it")
            for i in f.get("src", []):
                if not (isinstance(i, int) and 0 <= i < len(srcs)):
                    E(f"{w}: src index {i} is not a source")
            if f.get("gpios") != "*":
                if not f.get("gpios"):
                    E(f"{w}: gpios must be a list or '*'")
                for g in f.get("gpios") or []:
                    if not valid_key(chip, str(g)):
                        E(f"{w}: unknown GPIO '{g}' for {cid}")
        for a, g in chip.get("aliases", {}).items():
            if not valid_key(chip, str(g)):
                E(f"{cid}: alias {a} -> unknown GPIO '{g}'")
    for vid, v in variants.items():
        if not (v.get("label") and str(v.get("url", "")).startswith("http") and v.get("pins")):
            E(f"variant {vid}: needs label, url and pins")
    for bid, spec in boards.items():
        c = comps.get(bid)
        if not c or c["category"] != "board":
            E(f"boards.json: '{bid}' is not a board"); continue
        chip = chips.get(spec.get("chip"))
        if not chip:
            E(f"{bid}: unknown chip '{spec.get('chip')}'"); continue
        if spec.get("variant") and spec["variant"] not in variants:
            E(f"{bid}: unknown variant '{spec['variant']}'")
        if not (spec.get("direct") or spec.get("variant") or spec.get("map")):
            E(f"{bid}: say how pins map to GPIOs (direct, variant or map)")
        var = variants.get(spec.get("variant")) if spec.get("variant") else None
        pins = {p["id"] for p in c["pins"]}
        for fid in spec.get("drop", []):
            if fid not in {f["id"] for f in chip["facts"]}:
                E(f"{bid}: drop names unknown fact '{fid}'")
        if spec.get("drop") and not spec.get("drop_why"):
            E(f"{bid}: 'drop' needs a 'drop_why' explanation")
        for pid in list(spec.get("map", {})) + spec.get("skip", []):
            if pid not in pins:
                E(f"{bid}: map/skip names unknown pin '{pid}'")
        used = {}
        for p in c["pins"]:
            k = resolve(p, spec, chip, var)
            if k is None:
                continue
            if not valid_key(chip, k):
                E(f"{bid}: pin {p['id']} maps to unknown GPIO '{k}' for {chip['id']}")
            if k in used and not spec.get("aliases_ok"):
                E(f"{bid}: pins {used[k]} and {p['id']} both map to GPIO {k} (list one under 'skip' if it is only an alias)")
            used.setdefault(k, p["id"])
        if not c.get("_chip"):
            E(f"{bid}: no chip facts attached")
