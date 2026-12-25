"""Batch: SparkFun breakout boards (part 1, plus the shared reader used by batch_sparkfun_2/3).

Geometry comes from SparkFun's own published Eagle PCB files (the .brd inside the "Eagle Files" zip
linked from each product page). Facts come from the SparkFun product page, its hookup guide and the
chip datasheet.

    python batch_sparkfun_1.py <folder with <product id>.brd files>
    python batch_sparkfun_1.py --dump <file.brd>      # print headers and the labels found next to them

SparkFun's silkscreen differs from Adafruit's: header labels are often not text at all but small
bitmap "label" parts (libraries Labels-*, buzzard_labels, SparkFun-Aesthetics), whose only readable
record is the package name (e.g. "SCL9", "3#3V2", "#INT14": a trailing number keeps names unique).
So this reader collects both plain silkscreen text and label parts, finds the one sitting next to
each header pad, and every board below lists the labels it expects, which must agree with what the
file says (the board is refused otherwise). The expected labels were also checked against the
hookup guide's pinout.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from common import S, pin, part, emit, UNO

LABEL_LIBS = re.compile(r"label|aesthetic", re.I)
TEXT_LAYERS = ("21", "22", "25", "26", "51", "52")


def _rot(rot):
    if not rot:
        return 0.0, False
    mirror = "M" in rot
    ang = float(rot.replace("M", "").replace("S", "").replace("R", "") or 0)
    return ang, mirror


def _xf(px, py, ex, ey, ang, mirror):
    """Package -> board coordinates. Eagle rotates first, then mirrors (about the vertical axis) for "M" rotations."""
    a = math.radians(ang)
    rx, ry = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
    if mirror:
        rx = -rx
    return ex + rx, ey + ry


def _text_centre(t, s):
    """Rough centre of a vector-font text: its anchor moved by half its width/height per align + rotation."""
    x, y, size = float(t.get("x")), float(t.get("y")), float(t.get("size", 1.0))
    ang, mirror = _rot(t.get("rot"))
    w, h = len(s) * size * 0.85, size
    al = t.get("align", "bottom-left")
    dx = {"left": w / 2, "center": 0, "right": -w / 2}[al.split("-")[-1]] if "-" in al else (0 if al == "center" else w / 2)
    dy = h / 2 if al.startswith("bottom") else (-h / 2 if al.startswith("top") else 0)
    if al == "center":
        dx, dy = 0, 0
    return _xf(dx, dy, x, y, ang, mirror)


def norm(s):
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def read(path):
    root = ET.parse(path).getroot()
    board = root.find(".//board")
    plain = board.find("plain")
    pkgs = {}
    for lib in board.iter("library"):
        for p in lib.iter("package"):
            pkgs[(lib.get("name"), p.get("name"))] = p
    xs, ys = [], []
    for w in plain.iter("wire"):
        if w.get("layer") == "20":
            xs += [float(w.get("x1")), float(w.get("x2"))]
            ys += [float(w.get("y1")), float(w.get("y2"))]
    for c in plain.iter("circle"):
        if c.get("layer") == "20":
            x, y, r = float(c.get("x")), float(c.get("y")), float(c.get("radius"))
            xs += [x - r, x + r]; ys += [y - r, y + r]
    if not xs:   # outline drawn inside a package (some SparkFun boards)
        for e in board.find("elements"):
            pkg = pkgs.get((e.get("library"), e.get("package")))
            if pkg is None:
                continue
            ang, mir = _rot(e.get("rot"))
            for w in pkg.iter("wire"):
                if w.get("layer") == "20":
                    for k in ("1", "2"):
                        X, Y = _xf(float(w.get("x" + k)), float(w.get("y" + k)), float(e.get("x")), float(e.get("y")), ang, mir)
                        xs.append(X); ys.append(Y)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    W, H = max(xs) - min(xs), max(ys) - min(ys)
    labels = []
    for t in plain.iter("text"):
        s = (t.text or "").strip()
        if t.get("layer") in TEXT_LAYERS and s and "\n" not in s and len(s) <= 10:
            X, Y = _text_centre(t, s)
            labels.append(dict(x=X - cx, y=Y - cy, text=s, kind="text"))
    holes = [dict(x=round(float(h.get("x")) - cx, 3), y=round(float(h.get("y")) - cy, 3), drill=float(h.get("drill"))) for h in plain.iter("hole")]
    elements = []
    for e in board.find("elements"):
        pkg = pkgs.get((e.get("library"), e.get("package")))
        ex, ey = float(e.get("x")) - cx, float(e.get("y")) - cy
        ang, mirror = _rot(e.get("rot"))
        a = math.radians(ang)
        pads = []
        if pkg is None:
            continue
        for pd in pkg.iter("pad"):
            X, Y = _xf(float(pd.get("x")), float(pd.get("y")), ex, ey, ang, mirror)
            pads.append(dict(name=pd.get("name"), x=round(X, 3), y=round(Y, 3), drill=float(pd.get("drill", 0))))
        for sm in pkg.iter("smd"):
            X, Y = _xf(float(sm.get("x")), float(sm.get("y")), ex, ey, ang, mirror)
            dx, dy = float(sm.get("dx")), float(sm.get("dy"))
            srot = math.radians(_rot(sm.get("rot"))[0])
            turn = abs(math.sin(a + srot)) > 0.5
            pads.append(dict(name=sm.get("name"), x=round(X, 3), y=round(Y, 3), drill=0.0,
                             dx=round(dy if turn else dx, 3), dy=round(dx if turn else dy, 3)))
        for hl in pkg.iter("hole"):
            X, Y = _xf(float(hl.get("x")), float(hl.get("y")), ex, ey, ang, mirror)
            holes.append(dict(x=round(X, 3), y=round(Y, 3), drill=float(hl.get("drill"))))
        if not pads and not re.search(r"FIDUCIAL|STAND-OFF|FRAME|CREATIVE|LOGO|ORDERING|REVISION", e.get("package") or "", re.I):
            # a bitmap label: centre of its artwork, text = package name (trailing digits are a uniqueness suffix)
            px, py = [], []
            for r in pkg.iter("rectangle"):
                px += [float(r.get("x1")), float(r.get("x2"))]; py += [float(r.get("y1")), float(r.get("y2"))]
            for w in pkg.iter("wire"):
                px += [float(w.get("x1")), float(w.get("x2"))]; py += [float(w.get("y1")), float(w.get("y2"))]
            for v in pkg.iter("vertex"):
                px.append(float(v.get("x"))); py.append(float(v.get("y")))
            if px:
                X, Y = _xf((min(px) + max(px)) / 2, (min(py) + max(py)) / 2, ex, ey, ang, mirror)
                labels.append(dict(x=X, y=Y, text=e.get("package"), kind="part"))
            continue
        for t in pkg.iter("text"):   # some header packages carry their pin names as text
            s = (t.text or "").strip()
            if t.get("layer") in ("21", "22") and s and not s.startswith(">") and len(s) <= 10:
                X, Y = _text_centre(t, s)
                X, Y = _xf(X, Y, ex, ey, ang, mirror)
                labels.append(dict(x=X, y=Y, text=s, kind="pkgtext"))
        elements.append(dict(name=e.get("name"), value=e.get("value") or "", package=e.get("package") or "",
                             library=e.get("library") or "", x=round(ex, 3), y=round(ey, 3), bottom=mirror, pads=pads))
    # remove duplicate labels (the same label printed on both sides)
    uniq = []
    for L in labels:
        if not any(norm(L["text"]) == norm(u["text"]) and math.hypot(L["x"] - u["x"], L["y"] - u["y"]) < 1.0 for u in uniq):
            uniq.append(L)
    return dict(width=round(W, 3), height=round(H, 3), holes=holes, elements=elements, labels=uniq)


def label_for(pad, labels, horiz, used, along_tol=1.0, perp_max=7.5, want=None):
    """The label next to a header pad: lined up with it along the row, nearest across it
    (with `want`, the nearest such label that reads `want`)."""
    best = None
    for i, L in enumerate(labels):
        if i in used or (want is not None and not matches(L["text"], want)):
            continue
        al = abs(L["x"] - pad["x"]) if horiz else abs(L["y"] - pad["y"])
        pe = abs(L["y"] - pad["y"]) if horiz else abs(L["x"] - pad["x"])
        if al <= along_tol and 0.3 < pe <= perp_max and (best is None or pe < best[0]):
            best = (pe, i)
    return best[1] if best else None


def matches(raw, want):
    a, b = norm(raw), norm(want)
    return a == b or (a.startswith(b) and re.fullmatch(r"(TEXT)?\d*", a[len(b):]) is not None)


def dump(path):
    d = read(path)
    print(f"board {d['width']} x {d['height']} mm; holes {[(h['x'], h['y'], h['drill']) for h in d['holes']]}")
    for el in d["elements"]:
        th = [p for p in el["pads"] if p["drill"] > 0]
        if len(th) < 1 or el["package"].upper().startswith(("STAND", "MOUNT")):
            continue
        horiz = (max(p["x"] for p in th) - min(p["x"] for p in th)) >= (max(p["y"] for p in th) - min(p["y"] for p in th))
        used, out = set(), []
        for p in sorted(th, key=lambda p: (int(p["name"]) if p["name"].isdigit() else 999, p["name"])):
            i = label_for(p, d["labels"], horiz, used)
            if i is not None:
                used.add(i)
            out.append((p["name"], p["x"], p["y"], d["labels"][i]["text"] if i is not None else None))
        print(el["name"], el["package"], el["value"], out)
    print("smd:", [(e["name"], e["value"], e["package"]) for e in d["elements"] if not e["bottom"] and any(q["drill"] == 0 for q in e["pads"])][:40])


# ---------------------------------------------------------------- building parts

def pid_of(label):
    s = label.strip()
    m = re.match(r"^(\d)\.(\d)V$", s)
    if m:
        return f"{m.group(1)}V{m.group(2)}"
    neg = s.startswith(("!", "~", "/"))
    s = s.replace("+", "P").replace("-", "M").replace(".", "V" if re.match(r"^\d\.\dV?$", s) else "_")
    s = re.sub(r"[^A-Za-z0-9]+", "_", s.lstrip("!~/")).strip("_")
    if s[:1].isdigit():
        s = "V" + s if not s.upper().endswith("V") else s
    return (s + "_N") if neg else s


def geometry(path, rows, main_key, jst=()):
    """rows: list of (element name, [expected label per pad, in pad-number order]). Returns g, header pins, the
    element names of interest. Raises if a label in the file disagrees with what is expected."""
    d = read(path)
    els = {e["name"]: e for e in d["elements"]}
    header_rows, seen, used = [], set(), set()
    for ename, want in rows:
        e = els[ename]
        th = sorted([p for p in e["pads"] if p["drill"] > 0], key=lambda p: (int(p["name"]) if p["name"].isdigit() else 999, p["name"]))
        assert len(th) == len(want), f"{path.name}: {ename} has {len(th)} pads, expected {len(want)}"
        horiz = (max(p["x"] for p in th) - min(p["x"] for p in th)) >= (max(p["y"] for p in th) - min(p["y"] for p in th)) if len(th) > 1 else True
        row = []
        for p, w in zip(th, want):
            w, _, force_id = w.partition("@")
            if w.startswith("="):           # label taken from the hookup guide; the pad has no silkscreen label
                w = w[1:]
            else:
                i = label_for(p, d["labels"], horiz, used, want=w)
                if i is None:
                    i = label_for(p, d["labels"], not horiz, used, want=w)
                if i is None:
                    near = label_for(p, d["labels"], horiz, set())
                    raise AssertionError(f"{path.name}: no label {w!r} next to {ename} pad {p['name']} (nearest: {d['labels'][near]['text'] if near is not None else None!r})")
                raw = d["labels"][i]["text"]
                assert matches(raw, w), f"{path.name}: {ename} pad {p['name']} is labelled {raw!r}, expected {w!r}"
                used.add(i)
            pid = force_id or pid_of(w)
            while pid in seen:
                pid += "_2"
            seen.add(pid)
            row.append(dict(x=p["x"], y=p["y"], id=pid, label=w))
        header_rows.append(row)
    # rows lying on one line (e.g. a 4-pin I2C header next to a 1-pin INT pad) are drawn as one row
    groups = []
    for row in header_rows:
        hz = len(row) == 1 or (max(h["x"] for h in row) - min(h["x"] for h in row)) >= (max(h["y"] for h in row) - min(h["y"] for h in row))
        perp = sum(h["y"] if hz else h["x"] for h in row) / len(row)
        for gr in groups:
            if gr[0] == hz and abs(gr[1] - perp) < 0.5:
                gr[2].extend(row); break
        else:
            groups.append([hz, perp, list(row)])
    drawn = sorted([sorted(gr[2], key=lambda h: h["x"] if gr[0] else -h["y"]) for gr in groups], key=len, reverse=True)
    hdr_names = {r[0] for r in rows}
    hole_xy = {(round(h["x"], 1), round(h["y"], 1)) for h in d["holes"]}
    other = []
    for e in d["elements"]:
        if e["name"] in hdr_names:
            continue
        for q in e["pads"]:
            if q["drill"] > 0 and (round(q["x"], 1), round(q["y"], 1)) not in hole_xy and q["drill"] < 2.0:
                other.append((q["x"], q["y"]))
    smd = []
    for e in d["elements"]:
        if e["bottom"] or "FIDUCIAL" in e["package"].upper() or not any(q["drill"] == 0 for q in e["pads"]):
            continue
        pk = e["package"]
        if e["name"] in jst or re.search(r"1MM_RA|QWIIC|JST", pk, re.I):
            pk = pk + " JST"
        smd.append(dict(name=e["name"], value=e["value"], package=pk,
                        pads=[dict(x=q["x"], y=q["y"], dx=q.get("dx", 0.6), dy=q.get("dy", 0.6)) for q in e["pads"] if q["drill"] == 0]))
    main = next((e["name"] for e in smd if main_key and main_key.upper() in e["value"].upper()), None)
    if main is None and main_key:
        main = next((e["name"] for e in smd if main_key.upper() in e["package"].upper()), None)
    if main is None:
        main = max(smd, key=lambda e: len(e["pads"]))["name"]
    holes = [h for h in d["holes"] if h["drill"] >= 2.0] or d["holes"]
    g = dict(width=d["width"], height=d["height"], holes=holes, header=drawn[0], other_th=other, smd=smd)
    return g, header_rows, drawn, main, d


BUILD = '''
"""{name}. Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file ({brd}); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {g!r}
fam.eagle_board(g, colour={colour!r}, main={main!r}, parts_at={at!r})
extra = {extra!r}
P = fam._p()
for r, row in enumerate(extra):
    horiz = (max(h["x"] for h in row) - min(h["x"] for h in row)) >= (max(h["y"] for h in row) - min(h["y"] for h in row))
    edge = sum(h["y"] if horiz else h["x"] for h in row) / len(row)
    out = -1 if edge < 0 else 1
    for i, h in enumerate(row):
        kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], 1.6, P["gold"], 20)
        kit.male_pin(f"r{{r}}h{{i}}", h["x"], h["y"], 1.6, P["gold"], P["plastic"])
        st = 3.0 if i % 2 == 0 else 6.2
        if horiz:
            kit.pin_anchor(h["id"], h["x"], h["y"] + out * st, 2.4)
        else:
            kit.pin_anchor(h["id"], h["x"] + out * st, h["y"], 2.4)
{tail}kit.export()
'''

SCAN = """
// Find the {name} on the I2C bus and print its address.
// Wiring: {wiring_text}
// {expect}

#include <Wire.h>

void setup() {{
  Serial.begin(9600);
  Wire.begin();
}}

void loop() {{
  int found = 0;
  for (byte a = 1; a < 127; a++) {{
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {{
      Serial.print("device at 0x");
      if (a < 16) Serial.print('0');
      Serial.println(a, HEX);
      found++;
    }}
  }}
  if (!found) Serial.println("nothing found: check power, SDA and SCL");
  Serial.println();
  delay(3000);
}}
"""

# Common pin meanings on SparkFun boards (keyed by normalised label). Boards override as needed.
STD = {
    "GND": ("gnd", "Ground, shared with your board."),
    "3V3": ("power", "3.3 V supply in. This board has no regulator: give it 3.3 V, not 5 V."),
    "33V": ("power", "3.3 V supply in. This board has no regulator: give it 3.3 V, not 5 V."),
    "SDA": ("io", "I2C data, pulled up to 3.3 V on the board. Also on both Qwiic connectors."),
    "SCL": ("sig_in", "I2C clock, pulled up to 3.3 V on the board. Also on both Qwiic connectors."),
    "INT": ("sig_out", "Interrupt output, active low and open drain: goes low when the chip has news, so your code need not poll."),
}

QWIIC_TEXT = "A 4-pin JST SH (1 mm) socket carrying 3.3 V, ground and I2C: plug a Qwiic cable in, no soldering. The two sockets are wired together so you can chain boards."
Q33 = ("This is a 3.3 V board with no regulator or level shifting. On a 5 V Arduino power it from the 3.3 V pin; "
       "the I2C lines are pulled up to 3.3 V on the board, but for a 5 V board's signals a level shifter is the safe choice.")


def board(cid, pid_num, repo, brd, name, chip_key, summary, specs, gotchas, rows, pins_text=None, *, src_dir,
          eagle_zip, guide, datasheet=None, category="sensor", colour=(0.55, 0.0, 0.0), interfaces=("I2C",),
          accepts=(3.0, 3.6), logic_v=3.3, drives=3.3, expect="", wiring="i2c3", sketch=None, sketch_name="find_it",
          code_title="Find it on the I2C bus", libs=(), chip_text="", parts_extra=(), qwiic=None, reg=None,
          note="", extra_sources=(), fqbn="arduino:avr:uno", camera=None, max_input_v=None, tail="",
          guide_used_for=None):
    """rows: [(element, [labels in pad order])]; pins_text: {label: (kind, text[, extra dict])}."""
    g, header_rows, drawn, main, d = geometry(Path(src_dir) / f"{pid_num}.brd", rows, chip_key, ())
    if camera is None:
        k = max(1.0, max(g["width"], g["height"]) / 25.4)
        camera = (round(18 * k), round(36 * k), round(34 * k))
    pins_text = pins_text or {}
    pins = []
    for row in header_rows:
        for h in row:
            lab = h["label"]
            spec = pins_text.get(lab) or STD.get(norm(lab))
            assert spec, f"{cid}: no description for pin {lab}"
            kind, text = spec[0], spec[1]
            extra = dict(spec[2]) if len(spec) > 2 else {}
            if kind == "power" and "accepts" not in extra and "volts" not in extra:
                extra["accepts"] = list(accepts)
            if kind == "sig_out" and "drives_v" not in extra:
                extra["drives_v"] = drives
            if kind == "io" and "drives_v" not in extra:
                extra["drives_v"] = 0
            pins.append(pin(h["id"], lab, kind, text, list(extra.pop("tags", [])), **extra))
    parts = [part("chip", chip_key, chip_text or f"The {chip_key} itself; everything else on the board supports it.")]
    at = {"chip": main}
    qts = [e["name"] for e in g["smd"] if e["package"].endswith(" JST")]
    if qwiic is None:
        qwiic = bool(qts)
    if qwiic and qts:
        parts.append(part("qwiic", "Qwiic connectors", QWIIC_TEXT))
        at["qwiic"] = qts[0]
    if reg:
        parts.append(part("regulator", reg[1], reg[2]))
        at["regulator"] = reg[0]
    for (ppid, pname, ptext, ename) in parts_extra:
        parts.append(part(ppid, pname, ptext))
        at[ppid] = ename
    for k, v in at.items():
        assert v in {e["name"] for e in g["smd"]}, f"{cid}: part {k} -> element {v} is not a top-side SMD element"
    ids = {p["id"]: p for p in pins}
    if wiring == "i2c3":
        vcc = next((p["id"] for p in pins if p["kind"] == "power" and "accepts" in p), None)
        gnd = next((p["id"] for p in pins if p["kind"] == "gnd"), None)
        sup = "3V3" if accepts[1] < 5 else "5V"
        wiring = [dict(pin=vcc, to=f"{UNO}:{sup}"), dict(pin=gnd, to=f"{UNO}:GND_1"),
                  dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")]
        wiring = [w for w in wiring if w["pin"] in ids]
    for w in wiring or []:
        assert w["pin"] in ids, f"{cid}: wiring pin {w['pin']} not in {list(ids)}"
    wt = ", ".join(f"{w['pin']} -> {w['to'].split(':')[1]}" for w in (wiring or []))
    build = BUILD.format(name=name, brd=brd, g=g, colour=colour, main=main, at=at, extra=drawn[1:], tail=tail)
    srcs = [S(f"SparkFun product {pid_num}: {name}", f"https://www.sparkfun.com/products/{pid_num}", "features, specifications, supply voltage, documentation links"),
            S(f"SparkFun Eagle files ({brd})", eagle_zip, "board outline, holes, header positions and silkscreen labels, component placement")]
    if guide and "sparkfun.com/products/" not in guide:   # a product-page link is not a hookup guide
        srcs.insert(1, S(f"SparkFun hookup guide", guide, guide_used_for or "pinout and what each pin does, I2C address, jumpers"))
    if repo:
        srcs.append(S(f"SparkFun GitHub: {repo}", f"https://github.com/sparkfun/{repo}", "design files and example code"))
    if datasheet:
        srcs.append(S(datasheet[0], datasheet[1], datasheet[2]))
    srcs += [S(*s) for s in extra_sources]
    data = dict(name=name, category=category, summary=summary, interfaces=list(interfaces), logic_v=logic_v,
                camera=list(camera), specs=specs, pins=pins, parts=parts, gotchas=gotchas,
                model_notes=("Board outline, mounting holes, header pads (with their silkscreen labels) and component positions are exact, "
                             f"from SparkFun's Eagle file {brd} (the revision published on the product page; other revisions may differ slightly). "
                             "Component bodies are simplified boxes sized to their pads; header pins are drawn fitted although the board ships without them." + (" " + note if note else "")),
                sources=srcs, code=dict(title=code_title, fqbn=fqbn, libraries=list(libs)))
    if max_input_v is not None:
        data["max_input_v"] = max_input_v
    if wiring:
        data["wiring"] = wiring
    emit(cid, build, data, sketch_name, sketch or SCAN.format(name=name, wiring_text=wt, expect=expect or "It prints whatever address the board answers on."))
    print("wrote", cid)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "--dump":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for f in sys.argv[2:]:
        print("###", f)
        try:
            dump(f)
        except Exception as e:
            print("ERROR", type(e).__name__, e)
    sys.exit()


# ================================================================ part 1 boards
if __name__ == "__main__":
    SRC = sys.argv[1]
    CDN = "https://cdn.sparkfun.com/"
    LEARN = "https://learn.sparkfun.com/tutorials/"

    HX711_SKETCH = """
// SparkFun HX711: read the raw 24-bit load cell value with no library.
// Wiring: VDD -> 5V, VCC -> 5V, GND -> GND, DAT -> D3, CLK -> D2
// The HX711 pulls DAT low when a reading is ready. 24 clock pulses shift it out (MSB first);
// a 25th pulse selects channel A, gain 128 for the next reading (datasheet, table 3).

const int DAT = 3;
const int CLK = 2;

long readHX711() {
  while (digitalRead(DAT) == HIGH) { }      // wait for data ready
  long v = 0;
  noInterrupts();                           // CLK must not stay high > 60 us (that powers it down)
  for (int i = 0; i < 24; i++) {
    digitalWrite(CLK, HIGH);
    delayMicroseconds(1);
    v = (v << 1) | digitalRead(DAT);
    digitalWrite(CLK, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(CLK, HIGH);                  // 25th pulse: channel A, gain 128
  delayMicroseconds(1);
  digitalWrite(CLK, LOW);
  interrupts();
  if (v & 0x800000) v |= 0xFF000000;        // sign-extend the 24-bit two's complement value
  return v;
}

long zero = 0;

void setup() {
  Serial.begin(9600);
  pinMode(DAT, INPUT);
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  zero = readHX711();                       // tare: whatever is on the scale now counts as zero
}

void loop() {
  long raw = readHX711();
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("   minus tare ");
  Serial.println(raw - zero);               // divide by your own calibration factor to get grams
  delay(200);
}
"""
    board("sparkfun-hx711", 13879, "HX711-Load-Cell-Amplifier", "SparkFun_HX711_Load_Cell.brd", "HX711 load cell amplifier (SparkFun)", "HX711",
          "Reads a load cell (the strain-gauge bar inside a kitchen scale) with a 24-bit converter, so you can weigh things with an Arduino.",
          [["Converter", "24-bit, two's complement output"], ["Data rate", "10 or 80 samples per second"], ["Supply", "2.7 to 5 V (SparkFun); chip 2.6 to 5.5 V"],
           ["Current", "under 1.5 mA running, under 1 uA powered down"], ["Inputs", "channel A (gain 128 or 64), channel B (gain 32)"], ["Board", "30.5 x 22.9 mm"]],
          ["It is not I2C, even though it has a clock and a data wire: you clock the bits out yourself (or with the HX711 library) on any two pins.",
           "Raw readings are just numbers. Put a known weight on the scale once to work out the factor that turns them into grams.",
           "If the clock pin stays high for more than 60 microseconds the chip powers down, so do not let an interrupt stretch a clock pulse.",
           "Load cell wire colours are a convention, not a law. If the reading goes the wrong way when you press, swap the green and white wires."],
          [("J1", ["VDD", "VCC", "DAT", "CLK", "GND"]), ("JP4", ["YLW", "GRN", "WHT", "BLK", "RED"])],
          {"VDD": ("power", "Digital supply: sets the logic level of DAT and CLK. Give it the same voltage as your board's logic (5 V on an Uno, 3.3 V on a 3.3 V board)."),
           "VCC": ("power", "Analog supply for the HX711 and the load cell's excitation, 2.7 to 5 V. Often tied to VDD; on a 3.3 V board SparkFun suggests VCC to 5 V and VDD to 3.3 V."),
           "DAT": ("sig_out", "Data out. Goes low when a new reading is ready; then each clock pulse shifts out one bit.", dict(drives_v="vcc")),
           "CLK": ("sig_in", "Clock in (PD_SCK). Pulse it to read the data; holding it high for over 60 us powers the chip down."),
           "GND": ("gnd", "Ground, shared with your board."),
           "YLW": ("lead", "Yellow: an optional shield or ground wire from the load cell, to keep electrical noise out. Not part of the bridge."),
           "GRN": ("lead", "Green: load cell signal + (A+, S+ or O+)."),
           "WHT": ("lead", "White: load cell signal - (A-, S- or O-)."),
           "BLK": ("lead", "Black: load cell excitation - (E-, ground for the bridge)."),
           "RED": ("lead", "Red: load cell excitation + (E+, the bridge's supply).")},
          src_dir=SRC, eagle_zip=CDN + "assets/e/d/3/9/e/SparkFun_HX711_Load_Cell_v11.zip", guide=LEARN + "load-cell-amplifier-hx711-breakout-hookup-guide",
          datasheet=("Avia HX711 datasheet (SparkFun copy)", CDN + "assets/b/f/5/a/e/hx711F_EN.pdf", "supply range, data rate, 25-27 clock pulse read protocol, gain per channel, power-down"),
          interfaces=("2-wire serial (not I2C)",), accepts=(2.7, 5.5), logic_v=5.0, drives="vcc",
          wiring=[dict(pin="VDD", to=f"{UNO}:5V"), dict(pin="VCC", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"),
                  dict(pin="DAT", to=f"{UNO}:D3"), dict(pin="CLK", to=f"{UNO}:D2")],
          sketch=HX711_SKETCH, sketch_name="read_raw", code_title="Read the load cell, no library",
          chip_text="The HX711: a low-noise amplifier and 24-bit converter made for load cell bridges.",
          note="The channel B pads (B+, B-) are drawn as bare pads, not pins.")

    board("sparkfun-tmp102", 13314, "Digital_Temperature_Sensor_Breakout_-_TMP102", "SparkFun_Digital_Temperature_Sensor_Breakout_-_TMP102.brd",
          "TMP102 temperature sensor (SparkFun)", "TMP102",
          "A tiny digital thermometer from Texas Instruments, good to 0.5 C, read over I2C; up to four on one bus.",
          [["Resolution", "12-bit, 0.0625 C"], ["Accuracy", "0.5 C typical"], ["Supply", "1.4 to 3.6 V"], ["I2C address", "0x48 (0x49, 0x4A, 0x4B with ADD0)"], ["Board", "15.2 x 15.2 mm"]],
          ["It is a 3.3 V part: power it from 3.3 V, never 5 V. The I2C lines are open drain, so they still work with an Uno.",
           "To change the address you must first cut the ADD0 jumper on the back, then wire ADD0 to VCC, SDA or SCL.",
           "The 4.7 kOhm pull-ups are on by default; with several boards on one bus, cut the I2C PU jumper on all but one."],
          [("JP1", ["GND", "1.4-3.6V@VCC", "SDA", "SCL", "ALT", "ADD0"])],
          {"1.4-3.6V": ("power", "Power in (VCC), 1.4 to 3.6 V. Connect to 3.3 V, not 5 V."),
           "SDA": ("io", "I2C data, with a 4.7 kOhm pull-up on the board."),
           "SCL": ("sig_in", "I2C clock, with a 4.7 kOhm pull-up on the board."),
           "ALT": ("sig_out", "Alert output: changes state when the temperature passes the limits you set in the chip."),
           "ADD0": ("sig_in", "Address select (after cutting the jumper on the back): GND = 0x48, VCC = 0x49, SDA = 0x4A, SCL = 0x4B.")},
          src_dir=SRC, eagle_zip="http://cdn.sparkfun.com/datasheets/Sensors/Temp/SparkFun_Digital_Temperature_Sensor_Breakout_-_TMP102.zip",
          guide=LEARN + "tmp102-digital-temperature-sensor-hookup-guide", accepts=(1.4, 3.6), expect="Expect 0x48.",
          chip_text="The TMP102 from Texas Instruments: a temperature sensor and 12-bit converter in a chip smaller than a grain of rice.")

    board("sparkfun-vcnl4040", 15177, "Qwiic_Proximity_Sensor", "Qwiic Proximity Sensor - VCNL4040.brd", "VCNL4040 proximity sensor (SparkFun Qwiic)", "VCNL4040",
          "Senses whether something is near (up to about 20 cm) with reflected infrared light, and measures ambient light; the kind of sensor in a touchless soap dispenser.",
          [["Proximity", "about 0 to 20 cm, presence and closer/farther only"], ["Ambient light", "16-bit, down to 0.01 lux per step"], ["IR emitter", "940 nm, 200 mA pulses by default"],
           ["Supply", "3.3 V (chip 2.5 to 3.6 V)"], ["I2C address", "0x60, fixed"], ["Board", "25.4 x 25.4 mm"]],
          ["It tells you that something is there and whether it is getting closer, not how many millimetres away it is. Use a time-of-flight sensor for distance.",
           "The address 0x60 cannot be changed; two of these on one bus need an I2C multiplexer.",
           Q33],
          [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J5", ["INT"])],
          {"INT": ("sig_out", "Interrupt output, open drain and active low: goes low when a proximity or light threshold you set is crossed.")},
          src_dir=SRC, eagle_zip=CDN + "assets/e/3/e/5/7/Qwiic_Proximity_Sensor.zip", guide=LEARN + "qwiic-proximity-sensor-vcnl4040-hookup-guide",
          datasheet=("Vishay VCNL4040 datasheet", "https://www.vishay.com/docs/84274/vcnl4040.pdf", "operating voltage, open-drain interrupt, light and proximity features"),
          accepts=(2.5, 3.6), expect="Expect 0x60.",
          chip_text="The VCNL4040 from Vishay: an infrared LED, a proximity detector and an ambient light sensor in one 4 x 2 mm package.")

    board("sparkfun-sgp40", 18345, "Qwiic_Air_Quality_Sensor_SGP40", "SparkFun_Qwiic_SGP40.brd", "SGP40 air quality sensor (SparkFun Qwiic)", "SGP40",
          "Sniffs the air for volatile organic compounds (solvents, cooking smells, breath) with a heated metal-oxide sensor, and reports a VOC index from 0 to 500.",
          [["Output", "raw signal 0 to 65535, or VOC Index 0 to 500 (100 = this room's 24 h average)"], ["Supply", "3.3 V (chip 1.7 to 3.6 V)"],
           ["Current", "2.6 mA measuring, 34 uA idle"], ["I2C address", "0x59"], ["Sampling", "once a second for the VOC Index"], ["Board", "25.4 x 25.4 mm"]],
          ["It does not measure a specific gas or give ppm. The VOC Index is relative: 100 means average for this room over the last day.",
           "The VOC Index needs Sensirion's algorithm (in the SparkFun library) running once a second, and takes time after power-up to settle.",
           Q33],
          [("J1", ["GND", "3.3V", "SDA", "SCL"])],
          {"SDA": ("io", "I2C data. Pulled up to 3.3 V through the I2C jumper (closed by default)."),
           "SCL": ("sig_in", "I2C clock. Pulled up to 3.3 V through the I2C jumper (closed by default).")},
          src_dir=SRC, eagle_zip=CDN + "assets/4/8/0/2/8/SparkFun_Qwiic_SGP40.zip", guide=LEARN + "air-quality-sensor---sgp40-qwiic-hookup-guide",
          accepts=(1.7, 3.6), expect="Expect 0x59.",
          chip_text="The SGP40 from Sensirion: a metal-oxide gas sensor on a tiny heated plate, with its own converter.")
    print("sparkfun batch 1 written")
