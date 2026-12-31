"""Shared helpers for the round-15 board batches (batch_nrf_2.py, batch_samd_2.py, ...).

Writes the three things a board needs: the part (through common.emit), components/<id>/pincaps.json,
and the data/chips/boards.json entry (re-read right before writing so that parallel agents do not lose entries).
Also builds the Arduino Nano-format model (2 x 15 header rows, 15.24 mm apart) shared by the Nano 33 boards.
"""
import json
import re
from pathlib import Path

from common import COMP, ROOT, S, pin, part, emit

BOARDS_JSON = ROOT / "data" / "chips" / "boards.json"


def write_caps(cid, sources, pins):
    """pins: {pin id: (caps string, note, src indexes)}. Writes components/<cid>/pincaps.json."""
    out = {"sources": sources, "pins": {}}
    for pid, (caps, note, src) in pins.items():
        d = {"caps": caps.split()}
        if note:
            d["note"] = note
        d["src"] = src
        out["pins"][pid] = d
    (COMP / cid / "pincaps.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def add_board_entry(cid, entry):
    """Append (or replace our own) entry in data/chips/boards.json, keeping the file's format (indent=1)."""
    d = json.loads(BOARDS_JSON.read_text(encoding="utf-8"))
    d[cid] = entry
    BOARDS_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- SAMD21 variant parser
ROW = re.compile(r"\{\s*PORT([AB])\s*,\s*(\d+)\s*,\s*[A-Z_]+\s*,\s*\(?[^,]*?\)?\s*,\s*(No_ADC_Channel|ADC_Channel(\d+))\s*,"
                 r"\s*(NOT_ON_PWM|PWM(\d)_CH(\d))\s*,\s*(NOT_ON_TIMER|[A-Z0-9_]+)\s*,\s*(EXTERNAL_INT_NONE|EXTERNAL_INT_(\d+)|[A-Z_]+)")


def parse_samd(cpp_path):
    """g_APinDescription rows of an ArduinoCore-samd variant.cpp, by Arduino pin number."""
    txt = Path(cpp_path).read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    txt = re.sub(r"//.*", "", txt)
    out = []
    for m in ROW.finditer(txt):
        out.append(dict(port=f"P{m.group(1)}{int(m.group(2)):02d}",
                        adc=int(m.group(4)) if m.group(4) else None,
                        pwm=(int(m.group(6)), int(m.group(7))) if m.group(6) else None,
                        ext=int(m.group(10)) if m.group(10) else None))
    return out


# ----------------------------------------------------------------------------- Nano-format model
def nano_build(doc, top, bottom, bw, bh, extras, label, label_xy=(-8.0, 0.0)):
    """Arduino Nano format: board bw x bh mm, four 1.65 mm holes 40.64 x 15.24 mm apart, two rows of 15 pins
    at 2.54 mm pitch, rows 15.24 mm apart, USB end at +X. top[i] is at x = 17.78 - 2.54 i (pin 1 at the USB end),
    bottom[i] at x = -17.78 + 2.54 i (pin 16 at the far end, pin 30 at the USB end).
    extras: python lines (strings) for the other parts, placed by eye from the vendor's pinout drawing."""
    L = [f'"""{doc} Units: mm, Z up. Board outline, holes and header rows: exact (the vendor datasheet mechanical drawing). Other parts: approximate."""',
         "import kit", "kit.start()", "P = kit.palette()", f"BW, BH, BT = {bw}, {bh}, 1.6",
         'board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["pcb_blue"])',
         "for x in (-20.32, 20.32):", "    for y in (-7.62, 7.62):", "        kit.drill(board, 0.825, x, y)",
         '        kit.torus("hole_ring", 1.2, 0.15, x, y, BT, P["tin"])',
         f"bottom = {bottom!r}", f"top = {top!r}",
         "for i, pid in enumerate(bottom):", "    x, y = i * 2.54 - 17.78, -7.62", "    kit.drill(board, 0.5, x, y)",
         "    for zz in (BT, -0.035):", '        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)',
         '    kit.male_pin(f"b{i}", x, y, BT, P["gold"], P["plastic"])',
         "    kit.pin_anchor(pid, x, y - (3.0 if i % 2 == 0 else 6.0), BT + 0.8)",
         '    kit.text(pid.split("_")[0].replace("RESET", "RST"), 0.7, x, y + 2.0, BT + 0.02, P["silk"], 1.5708)',
         "for i, pid in enumerate(top):", "    x, y = 17.78 - i * 2.54, 7.62", "    kit.drill(board, 0.5, x, y)",
         "    for zz in (BT, -0.035):", '        kit.cyl("pad", 0.8, 0.035, x, y, zz, P["gold"], 24)',
         '    kit.male_pin(f"t{i}", x, y, BT, P["gold"], P["plastic"])',
         "    kit.pin_anchor(pid, x, y + (3.0 if i % 2 == 0 else 6.0), BT + 0.8)",
         '    kit.text(pid.split("_")[0], 0.7, x, y - 2.0, BT + 0.02, P["silk"], 1.5708)']
    L += list(extras)
    L.append(f'kit.text({label!r}, 1.6, {label_xy[0]}, {label_xy[1]}, BT + 0.02, P["silk"])')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def box(name, w, h, d, x, y, mat="ic", rad=0.05, pid=None, z="BT"):
    """One kit.box line (and its part anchor when pid is given) for nano_build's extras."""
    lines = [f'kit.box("{name}", {w}, {h}, {d}, {x}, {y}, {z}, P["{mat}"], {rad})']
    if pid:
        lines.append(f'kit.part_anchor("{pid}", {x}, {y}, BT + {d + 0.4})')
    return lines


# ----------------------------------------------------------------------------- generic board with header pins
def board_build(doc, bw, bh, holes, pins, extras, label, label_xy=(0.0, 0.0), axis="x", colour="pcb_blue",
                hole_d=2.2, male=True):
    """A rectangular board bw x bh (mm, centre at the origin, top view), mounting holes [(x, y)], and header pins
    pins = [(pid, x, y)]. axis 'x': header rows run along x (anchors step away from the board centre in y);
    axis 'y': rows run along y (anchors step in x). Pin anchors alternate 3 / 6 mm out so labels do not overlap.
    extras: kit lines for the other parts."""
    L = [f'"""{doc} Units: mm, Z up. Board outline, holes and header pads: exact (see model_notes). Other parts: approximate."""',
         "import kit", "kit.start()", "P = kit.palette()", f"BW, BH, BT = {bw}, {bh}, 1.6",
         f'board = kit.box("pcb", BW, BH, BT, 0, 0, 0, P["{colour}"])']
    for hx, hy in holes:
        L.append(f"kit.drill(board, {hole_d / 2}, {hx}, {hy})")
        L.append(f'kit.torus("hole_ring", {hole_d / 2 + 0.4}, 0.15, {hx}, {hy}, BT, P["tin"])')
    for i, (pid, x, y) in enumerate(pins):
        step = 3.0 if i % 2 == 0 else 6.0
        ax, ay = (x, y + (step if y > 0 else -step)) if axis == "x" else (x + (step if x > 0 else -step), y)
        L.append(f"kit.drill(board, 0.5, {x}, {y})")
        L.append(f'for zz in (BT, -0.035): kit.cyl("pad", 0.8, 0.035, {x}, {y}, zz, P["gold"], 24)')
        if male:
            L.append(f'kit.male_pin("h{i}", {x}, {y}, BT, P["gold"], P["plastic"])')
        L.append(f'kit.pin_anchor({pid!r}, {ax}, {ay}, BT + 0.8)')
        lx, ly = (x, y - (2.0 if y > 0 else -2.0)) if axis == "x" else (x - (2.0 if x > 0 else -2.0), y)
        L.append(f'kit.text({pid.split("_")[0]!r}, 0.7, {lx}, {ly}, BT + 0.02, P["silk"], 1.5708)')
    L += list(extras)
    L.append(f'kit.text({label!r}, 1.6, {label_xy[0]}, {label_xy[1]}, BT + 0.02, P["silk"])')
    L.append("kit.export()")
    return "\n".join(L) + "\n"


def parse_defs(h_path):
    """#define NAME (expr) integer constants of a variant.h / pins_arduino.h, evaluated (A0 = PIN_A0 + n etc.)."""
    raw = {}
    for m in re.finditer(r"^\s*#define\s+(\w+)\s+\(?\s*([^\n/]*?)\s*\)?\s*(?://.*)?$", Path(h_path).read_text(encoding="utf-8", errors="replace"), re.M):
        raw[m.group(1)] = m.group(2)
    out = {}

    def ev(name, depth=0):
        if name in out:
            return out[name]
        if name not in raw or depth > 8:
            return None
        e = re.sub(r"(\d+)[uUlL]+", r"\1", raw[name])
        ok = True
        for tok in set(re.findall(r"[A-Za-z_]\w*", e)):
            v = ev(tok, depth + 1)
            if v is None:
                ok = False
                break
            e = re.sub(rf"\b{tok}\b", str(v), e)
        if not ok:
            return None
        try:
            val = int(eval(e, {"__builtins__": {}}))
        except Exception:
            return None
        out[name] = val
        return val
    for k in list(raw):
        ev(k)
    return out
