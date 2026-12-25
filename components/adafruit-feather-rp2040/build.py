"""Feather RP2040 (Adafruit). Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit Feather RP2040.brd in Adafruit-Feather-RP2040-PCB. Header pad names come from Adafruit's pin diagram or photo (see sources).  Chip and connectors are simplified boxes sized to their pads."""

import math
import re
import kit, fam


def eagle_big(g, t, p):
    """Major components from the Eagle package outlines (x, y, w, h = footprint box, mm; d = body height).
    The footprint is the Eagle package outline; the height is a standard datasheet body height per kind.
    Parts the Eagle file puts on the bottom layer hang under the board (z from -d to 0)."""
    steel = kit.mat("big_steel", (0.72, 0.73, 0.75), 0.9, 0.3)
    black = kit.mat("big_black", (0.02, 0.02, 0.025), 0.1, 0.35)
    glass = kit.mat("big_glass", (0.03, 0.035, 0.06), 0.3, 0.15)
    active = kit.mat("big_active", (0.20, 0.26, 0.40), 0.2, 0.2)
    paper = kit.mat("big_paper", (0.9, 0.88, 0.82), 0.0, 0.6)
    blue = kit.mat("big_term", (0.1, 0.35, 0.75), 0.0, 0.5)
    for b in g.get("big", []):
        k, x, y, w, h, d = b["kind"], b["x"], b["y"], b["w"], b["h"], b["d"]
        z0 = -d if b.get("bottom") else t
        face = z0 if b.get("bottom") else z0 + d
        if k == "usb":
            kit.box("usb", w, h, d, x, y, z0, steel, 0.3)
        elif k == "microsd":
            kit.box("microsd", w, h, d, x, y, z0, steel, 0.2)
        elif k == "term":
            n = max(1, int(round(max(w, h) / (5.08 if d > 9 else 3.5))))
            kit.box("term", w, h, d, x, y, z0, blue, 0.2)
            for i in range(n):
                off = (i - (n - 1) / 2) * (max(w, h) / n)
                sx, sy = (x + off, y) if w >= h else (x, y + off)
                kit.cyl("screw", min(w, h) * 0.22, 0.5, sx, sy, face - (0.5 if b.get("bottom") else 0), steel, 20)
        elif k == "display":
            kit.box("glass", w, h, d, x, y, z0, glass, 0.15)
            aw, ah = b.get("active") or [w * 0.84, h * 0.72]
            kit.box("active", aw, ah, 0.05, x, y, face - (0.05 if b.get("bottom") else 0), active)
        elif k == "mic":
            if "ELECTRET" in b["package"].upper():
                kit.cyl("mic", min(w, h) / 2, d, x, y, z0, steel, 32)
                kit.cyl("mic_mesh", min(w, h) / 2 * 0.8, 0.1, x, y, face - (0.1 if b.get("bottom") else 0), black, 32)
            else:
                kit.box("mems", w, h, d, x, y, z0, steel, 0.1)
        elif k == "coin":
            kit.box("holder", w, h, d, x, y, z0, steel, 0.4)
        elif k == "jstph":
            kit.box("jstph", w, h, d, x, y, z0, paper, 0.2)
        elif k == "segment":
            kit.box("segdisp", w, h, d, x, y, z0, black, 0.2)
            kit.box("segface", w * 0.9, h * 0.8, 0.05, x, y, face - (0.05 if b.get("bottom") else 0), glass)
        elif k == "rfmod":
            mi = g.get("modinfo") if b["name"] == g.get("main") else None
            if mi:
                # module PCB 0.8 mm, shield over (length - antenna), schematic gold antenna meander in the antenna zone
                horiz = w >= h
                L, Wd, c = (w, h, x) if horiz else (h, w, y)
                sgn = 1 if c > 0 else -1
                kit.box("module_pcb", w, h, 0.8, x, y, z0, kit.mat("big_modpcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
                sl = L - mi["ant"]
                sc = c - sgn * mi["ant"] / 2
                sx, sy = (sc, y) if horiz else (x, sc)
                kit.box("module", sl if horiz else Wd - 0.4, Wd - 0.4 if horiz else sl, d - 0.8, sx, sy, z0 + 0.8, steel, 0.2)
                fam.chip_text(mi["label"], 1.0, sx, sy, face + 0.02, 0 if horiz else 1.5708)
                u0 = c + sgn * (L / 2 - mi["ant"]) + sgn * 0.8
                step = (mi["ant"] - 1.6) / 5
                vv = Wd / 2 - 1.5
                pts = []
                for kk in range(6):
                    u = u0 + sgn * kk * step
                    a, bb = (-vv, vv) if kk % 2 == 0 else (vv, -vv)
                    pts += [(a, u), (bb, u)]
                for (v0, u0_), (v1, u1_) in zip(pts, pts[1:]):
                    p0 = (u0_, y + v0) if horiz else (x + v0, u0_)
                    p1 = (u1_, y + v1) if horiz else (x + v1, u1_)
                    kit.box("antenna", abs(p1[0] - p0[0]) + 0.3, abs(p1[1] - p0[1]) + 0.3, 0.03, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z0 + 0.8, kit.mat("big_gold", (0.9, 0.68, 0.32), 1, .3))
            else:
                kit.box("module", w, h, d, x, y, z0, steel, 0.2)
                if b["name"] == g.get("main") and b.get("value"):
                    fam.chip_text(b["value"][:10], min(w, h) * 0.12 + 0.3, x, y, face + 0.02)
        elif k == "trimpot":
            kit.box("trimpot", w, h, d, x, y, z0, kit.mat("big_trim", (0.1, 0.2, 0.6), 0, .5), 0.2)
        elif k == "electro":
            kit.cyl("electro", min(w, h) / 2, d, x, y, z0, kit.mat("big_electro", (0.55, 0.57, 0.6), 0.6, .4), 24)
        elif k == "crystal":
            kit.cyl("crystal", min(w, h) / 2, max(w, h), x - (max(w, h) / 2 if w >= h else 0), y - (0 if w >= h else max(w, h) / 2), z0 + min(w, h) / 2, steel, 24, axis="X" if w >= h else "Y")
        elif k == "ufl":
            kit.box("ufl", w, h, d, x, y, z0, steel, 0.1)


def flip_board(t):
    """Turn the whole model over (rotate 180 degrees about the Y axis through the board mid-plane). Anchors keep
    their height above the board face so labels stay readable; only their x is mirrored."""
    import bpy
    from mathutils import Matrix
    R = Matrix.Translation((0, 0, t / 2)) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Translation((0, 0, -t / 2))
    for o in list(bpy.data.objects):
        if o.type == "EMPTY":
            o.location = (-o.location.x, o.location.y, o.location.z)
        else:
            o.matrix_world = R @ o.matrix_world


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    flip = any(b.get("bottom") and (b["kind"] in ("display", "segment") or "ELECTRET" in b["package"].upper()) for b in g.get("big", []))
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
    bigs = {b["name"] for b in g.get("big", []) if not b.get("bottom")}
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        cx[e["name"]] = (mx, my)
        pk = (e.get("package") or "").upper()
        for q in pads:
            kit.box("pad", q["dx"], q["dy"], 0.04, q["x"], q["y"], t, p["tin"])
        if e["name"] in bigs:
            continue
        if "JST" in pk or "SH4" in pk or "STEMMA" in pk:
            kit.box("qt_conn", max(x1 - x0, 4.25) + 0.4, max(y1 - y0, 3.0) + 1.2, 2.9, mx, my, t,
                    kit.mat("qt_white", (0.9, 0.88, 0.82), 0, .5), 0.1)
            continue
        if "TERMBLOCK" in pk or "USB" in pk or "MICROSD" in pk:
            continue
        nm_ = e["name"].upper()
        if nm_.startswith("SW") and len(pads) >= 4 and "BTN" in pk:
            mm_ = re.search(r"(\d+\.?\d*)X(\d+\.?\d*)", pk)
            bx_, by_ = (float(mm_.group(1)), float(mm_.group(2))) if mm_ else (x1 - x0 + 0.8, y1 - y0 + 0.8)
            if (x1 - x0 >= y1 - y0) != (bx_ >= by_):
                bx_, by_ = by_, bx_
            kit.box("tact", bx_, by_, 1.8, mx, my, t, kit.mat("tact_steel", (0.72, 0.73, 0.75), 1, .38), 0.15)
            kit.cyl("tact_cap", min(bx_, by_) * 0.32, 0.5, mx, my, t + 1.8, p["ic"], 16)
            continue
        if ("LED" in pk and ("3535" in pk or "1515" in pk)) or "SK6805" in pk or "WS2812" in (e.get("value") or "").upper():
            sz_ = 3.5 if "3535" in pk else 1.5
            kit.box("neopixel", sz_, sz_, 1.0 if sz_ > 2 else 0.8, mx, my, t, kit.mat("neo_white", (0.9, 0.9, 0.85), 0, .4), 0.1)
            kit.cyl("neopixel_lens", sz_ * 0.32, 0.05, mx, my, t + (1.0 if sz_ > 2 else 0.8), kit.mat("neo_lens", (0.95, 0.85, 0.55), 0, .3), 20)
            continue
        if len(pads) == 2:
            L = math.hypot(x1 - x0, y1 - y0)
            w = min(min(q["dx"], q["dy"]) for q in pads)
            horiz = (x1 - x0) >= (y1 - y0)
            name = e["name"].upper()
            m = p["ceramic"] if name.startswith("C") else (
                kit.mat("diode_black", (0.03, 0.03, 0.03), 0, .4) if name.startswith(("D", "R")) else p["ic"])
            if name.startswith("LED") or "LED" in pk:
                m = kit.mat("led_smd", (0.9, 0.9, 0.85), 0, .3)
            kit.box("passive", (L * 0.85 if horiz else w), (w if horiz else L * 0.85), 0.5, mx, my, t, m, 0.04)
        else:
            dpad = min(min(q["dx"], q["dy"]) for q in pads)
            bw, bh = max(x1 - x0 - dpad * 0.6, 0.8), max(y1 - y0 - dpad * 0.6, 0.8)
            kit.box("ic", bw, bh, 0.9 if bw * bh > 4 else 0.7, mx, my, t, p["ic"], 0.05)
            if e["name"] == g.get("main") and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
    eagle_big(g, t, p)
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"], below=not flip)   # flipped boards: drawn on the face that ends up underneath
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx.get(ename, (0.0, 0.0))
        kit.part_anchor(pid, x, y, t + 2.2)
    if flip:
        flip_board(t)


kit.start()
g = {'width': 50.8, 'height': 22.86, 'holes': [{'x': 22.86, 'y': 8.89, 'drill': 2.54}, {'x': 22.86, 'y': -8.89, 'drill': 2.54}, {'x': -22.86, 'y': 8.89, 'drill': 2.5}, {'x': -22.86, 'y': -8.89, 'drill': 2.5}, {'x': -21.526, 'y': 0.0, 'drill': 0.65}, {'x': -21.526, 'y': 0.0, 'drill': 0.65}, {'x': -2.223, 'y': -1.143, 'drill': 1.0}, {'x': -2.223, 'y': -1.143, 'drill': 1.0}, {'x': 23.749, 'y': 3.873, 'drill': 0.7}, {'x': 23.749, 'y': 3.873, 'drill': 0.7}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': -8.89, 'y': 10.224, 'id': 'BAT', 'label': 'BAT'}, {'x': -6.35, 'y': 10.224, 'id': 'EN', 'label': 'EN'}, {'x': -3.81, 'y': 10.224, 'id': 'USB', 'label': 'USB'}, {'x': -1.27, 'y': 10.224, 'id': 'D13', 'label': 'D13'}, {'x': 1.27, 'y': 10.224, 'id': 'D12', 'label': 'D12'}, {'x': 3.81, 'y': 10.224, 'id': 'D11', 'label': 'D11'}, {'x': 6.35, 'y': 10.224, 'id': 'D10', 'label': 'D10'}, {'x': 8.89, 'y': 10.224, 'id': 'D9', 'label': 'D9'}, {'x': 11.43, 'y': 10.224, 'id': 'D6', 'label': 'D6'}, {'x': 13.97, 'y': 10.224, 'id': 'D5', 'label': 'D5'}, {'x': 16.51, 'y': 10.224, 'id': 'SCL', 'label': 'SCL'}, {'x': 19.05, 'y': 10.224, 'id': 'SDA', 'label': 'SDA'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': -19.05, 'y': -10.16, 'id': 'RST', 'label': 'RST'}, {'x': -16.51, 'y': -10.16, 'id': '3V', 'label': '3V'}, {'x': -13.97, 'y': -10.16, 'id': '3V_2', 'label': '3V_2'}, {'x': -11.43, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -8.89, 'y': -10.16, 'id': 'A0', 'label': 'A0'}, {'x': -6.35, 'y': -10.16, 'id': 'A1', 'label': 'A1'}, {'x': -3.81, 'y': -10.16, 'id': 'A2', 'label': 'A2'}, {'x': -1.27, 'y': -10.16, 'id': 'A3', 'label': 'A3'}, {'x': 1.27, 'y': -10.16, 'id': 'D24', 'label': 'D24'}, {'x': 3.81, 'y': -10.16, 'id': 'D25', 'label': 'D25'}, {'x': 6.35, 'y': -10.16, 'id': 'SCK', 'label': 'SCK'}, {'x': 8.89, 'y': -10.16, 'id': 'MO', 'label': 'MO'}, {'x': 11.43, 'y': -10.16, 'id': 'MI', 'label': 'MI'}, {'x': 13.97, 'y': -10.16, 'id': 'RX', 'label': 'RX'}, {'x': 16.51, 'y': -10.16, 'id': 'TX', 'label': 'TX'}, {'x': 19.05, 'y': -10.16, 'id': 'D4', 'label': 'D4'}]}], 'other_th': [(-24.006, 4.32), (-24.006, -4.32), (-19.826, -4.32), (-19.826, 4.32)], 'smd': [{'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.453, 'y': -0.833, 'dx': 1.5, 'dy': 1.24}, {'x': -11.453, 'y': -2.733, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C4', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.397, 'y': 2.462, 'dx': 1.24, 'dy': 1.5}, {'x': -11.297, 'y': 2.462, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'L', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -24.33, 'y': 5.992, 'dx': 0.8, 'dy': 0.8}, {'x': -22.83, 'y': 5.992, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -19.71, 'y': 10.324, 'dx': 1.0, 'dy': 1.075}, {'x': -19.71, 'y': 8.624, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U$34', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -14.605, 'y': 9.017, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$35', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 21.002, 'y': -10.661, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -15.639, 'y': -5.816, 'dx': 0.9, 'dy': 0.9}, {'x': -15.639, 'y': -4.216, 'dx': 0.9, 'dy': 0.9}, {'x': -11.539, 'y': -4.216, 'dx': 0.9, 'dy': 0.9}, {'x': -11.539, 'y': -5.816, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'U2', 'value': 'RT9080/AP2112-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.84, 'y': -1.745, 'dx': 0.55, 'dy': 1.2}, {'x': -8.89, 'y': -1.745, 'dx': 0.55, 'dy': 1.2}, {'x': -7.94, 'y': -1.745, 'dx': 0.55, 'dy': 1.2}, {'x': -7.94, 'y': 0.856, 'dx': 0.55, 'dy': 1.2}, {'x': -9.84, 'y': 0.856, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'X1', 'value': 'JSTPH', 'package': 'JSTPH2_BATT', 'pads': [{'x': -15.478, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -13.478, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -17.878, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}, {'x': -11.078, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'U3', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': -7.808, 'y': 2.802, 'dx': 0.55, 'dy': 1.2}, {'x': -6.858, 'y': 2.802, 'dx': 0.55, 'dy': 1.2}, {'x': -5.908, 'y': 2.802, 'dx': 0.55, 'dy': 1.2}, {'x': -5.908, 'y': 5.402, 'dx': 0.55, 'dy': 1.2}, {'x': -7.808, 'y': 5.402, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'CHG', 'value': 'ORANGE', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -22.872, 'y': -6.032, 'dx': 0.8, 'dy': 0.8}, {'x': -24.372, 'y': -6.032, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -20.484, 'y': -6.921, 'dx': 1.075, 'dy': 1.0}, {'x': -18.784, 'y': -6.921, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C20', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.525, 'y': 6.729, 'dx': 1.5, 'dy': 1.24}, {'x': -9.525, 'y': 4.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R8', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -7.898, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}, {'x': -6.198, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 18.605, 'y': -2.682, 'dx': 1.5, 'dy': 1.24}, {'x': 18.605, 'y': -4.582, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'LED1', 'value': 'WS2812B3535', 'package': 'LED3535', 'pads': [{'x': -6.77, 'y': -3.698, 'dx': 0.85, 'dy': 1.0}, {'x': -6.77, 'y': -7.198, 'dx': 0.85, 'dy': 1.0}, {'x': -8.52, 'y': -3.698, 'dx': 0.85, 'dy': 1.0}, {'x': -8.52, 'y': -7.198, 'dx': 0.85, 'dy': 1.0}]}, {'name': 'U1', 'value': 'W25Q64JVSSIQ', 'package': 'USON8_4X4', 'pads': [{'x': 17.837, 'y': 4.454, 'dx': 0.4, 'dy': 0.6}, {'x': 17.037, 'y': 4.454, 'dx': 0.4, 'dy': 0.6}, {'x': 16.237, 'y': 4.454, 'dx': 0.4, 'dy': 0.6}, {'x': 15.437, 'y': 4.454, 'dx': 0.4, 'dy': 0.6}, {'x': 15.437, 'y': 0.754, 'dx': 0.4, 'dy': 0.6}, {'x': 16.237, 'y': 0.754, 'dx': 0.4, 'dy': 0.6}, {'x': 17.037, 'y': 0.754, 'dx': 0.4, 'dy': 0.6}, {'x': 17.837, 'y': 0.754, 'dx': 0.4, 'dy': 0.6}, {'x': 16.637, 'y': 2.604, 'dx': 3.0, 'dy': 2.0}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 19.609, 'y': 2.425, 'dx': 1.0, 'dy': 1.075}, {'x': 19.609, 'y': 0.725, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C9', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -1.358, 'y': 6.972, 'dx': 1.075, 'dy': 1.0}, {'x': 0.342, 'y': 6.972, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C10', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 12.096, 'y': -6.152, 'dx': 1.075, 'dy': 1.0}, {'x': 13.796, 'y': -6.152, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D4', 'value': 'MBR0540', 'package': 'SOD-123', 'pads': [{'x': -11.548, 'y': 0.762, 'dx': 1.4, 'dy': 1.4}, {'x': -15.248, 'y': 0.762, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'Q3', 'value': 'DMG3415', 'package': 'SOT23-R', 'pads': [{'x': -14.033, 'y': -0.651, 'dx': 0.635, 'dy': 1.016}, {'x': -13.083, 'y': -2.651, 'dx': 0.635, 'dy': 1.016}, {'x': -14.983, 'y': -2.651, 'dx': 0.635, 'dy': 1.016}]}, {'name': 'R3', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -6.439, 'y': -0.913, 'dx': 1.0, 'dy': 1.075}, {'x': -6.439, 'y': 0.787, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'X6', 'value': 'USB Type C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': -19.252, 'y': 3.2, 'dx': 1.15, 'dy': 0.575}, {'x': -19.252, 'y': 2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -19.252, 'y': 1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': 1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': 0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': 0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': -0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': -0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': -1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': -1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.252, 'y': -2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -19.252, 'y': -3.2, 'dx': 1.15, 'dy': 0.575}]}, {'name': 'R12', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -17.335, 'y': -6.184, 'dx': 1.0, 'dy': 1.075}, {'x': -17.335, 'y': -4.484, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R13', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -19.748, 'y': 7.327, 'dx': 1.0, 'dy': 1.075}, {'x': -19.748, 'y': 5.627, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'IC1', 'value': 'RP2040_QFN56', 'package': 'QFN56_7MM_REDUCEDEPAD', 'pads': [{'x': 11.617, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 11.217, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.817, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.417, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.017, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 9.617, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 9.217, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.817, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.417, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.017, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 7.617, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 7.217, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 6.817, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 6.417, 'y': 3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 5.567, 'y': 2.6, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 2.2, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 1.8, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 1.4, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 1.0, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 0.6, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': 0.2, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -0.2, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -0.6, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -1.0, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -1.4, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -1.8, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -2.2, 'dx': 0.875, 'dy': 0.2}, {'x': 5.567, 'y': -2.6, 'dx': 0.875, 'dy': 0.2}, {'x': 6.417, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 6.817, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 7.217, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 7.617, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.017, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.417, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 8.817, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 9.217, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 9.617, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.017, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.417, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 10.817, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 11.217, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 11.617, 'y': -3.45, 'dx': 0.2, 'dy': 0.875}, {'x': 12.467, 'y': -2.6, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -2.2, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -1.8, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -1.4, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -1.0, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -0.6, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': -0.2, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 0.2, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 0.6, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 1.0, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 1.4, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 1.8, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 2.2, 'dx': 0.875, 'dy': 0.2}, {'x': 12.467, 'y': 2.6, 'dx': 0.875, 'dy': 0.2}, {'x': 9.017, 'y': 0.0, 'dx': 3.2, 'dy': 3.2}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -10.199, 'y': -7.302, 'dx': 1.075, 'dy': 1.0}, {'x': -11.899, 'y': -7.302, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 20.346, 'y': -3.675, 'dx': 1.55, 'dy': 0.6}, {'x': 20.346, 'y': -2.675, 'dx': 1.55, 'dy': 0.6}, {'x': 20.346, 'y': -4.675, 'dx': 1.55, 'dy': 0.6}, {'x': 20.346, 'y': -1.675, 'dx': 1.55, 'dy': 0.6}, {'x': 24.246, 'y': -5.975, 'dx': 1.8, 'dy': 1.2}, {'x': 24.246, 'y': -0.375, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'X2', 'value': '2x5 SWD', 'package': '2X05_1.27MM_BOX_NOCREAM', 'pads': [{'x': -0.072, 'y': 1.397, 'dx': 2.6, 'dy': 0.76}, {'x': -0.072, 'y': 0.127, 'dx': 2.6, 'dy': 0.76}, {'x': -0.073, 'y': -1.143, 'dx': 2.6, 'dy': 0.76}, {'x': -0.073, 'y': -2.413, 'dx': 2.6, 'dy': 0.76}, {'x': -0.073, 'y': -3.683, 'dx': 2.6, 'dy': 0.76}, {'x': -4.372, 'y': 1.397, 'dx': 2.6, 'dy': 0.76}, {'x': -4.372, 'y': 0.127, 'dx': 2.6, 'dy': 0.76}, {'x': -4.373, 'y': -1.143, 'dx': 2.6, 'dy': 0.76}, {'x': -4.373, 'y': -2.413, 'dx': 2.6, 'dy': 0.76}, {'x': -4.373, 'y': -3.683, 'dx': 2.6, 'dy': 0.76}]}, {'name': 'Y1', 'value': '12MHz/12pF', 'package': 'CRYSTAL_2.5X2', 'pads': [{'x': 2.296, 'y': 5.587, 'dx': 0.75, 'dy': 0.9}, {'x': 2.296, 'y': 3.937, 'dx': 0.75, 'dy': 0.9}, {'x': 3.546, 'y': 3.937, 'dx': 0.75, 'dy': 0.9}, {'x': 3.546, 'y': 5.587, 'dx': 0.75, 'dy': 0.9}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -2.706, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}, {'x': -4.406, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C6', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.477, 'y': -2.755, 'dx': 1.0, 'dy': 1.075}, {'x': 2.477, 'y': -1.055, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C7', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 13.97, 'y': -4.596, 'dx': 1.0, 'dy': 1.075}, {'x': 13.97, 'y': -2.896, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C8', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 15.494, 'y': -2.896, 'dx': 1.0, 'dy': 1.075}, {'x': 15.494, 'y': -4.596, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C11', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -10.287, 'y': -5.866, 'dx': 1.0, 'dy': 1.075}, {'x': -10.287, 'y': -4.167, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C12', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 1.969, 'y': 0.61, 'dx': 1.0, 'dy': 1.075}, {'x': 1.969, 'y': 2.31, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C13', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 7.899, 'y': -5.715, 'dx': 1.075, 'dy': 1.0}, {'x': 6.199, 'y': -5.715, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C14', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 7.722, 'y': 6.731, 'dx': 1.075, 'dy': 1.0}, {'x': 9.422, 'y': 6.731, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C15', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 13.145, 'y': 5.31, 'dx': 1.0, 'dy': 1.075}, {'x': 13.145, 'y': 7.01, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C16', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 17.018, 'y': -2.896, 'dx': 1.0, 'dy': 1.075}, {'x': 17.018, 'y': -4.596, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '22pF', 'package': '0603-NO', 'pads': [{'x': 1.754, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}, {'x': 3.454, 'y': 6.985, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C3', 'value': '22pF', 'package': '0603-NO', 'pads': [{'x': 1.08, 'y': 5.549, 'dx': 1.0, 'dy': 1.075}, {'x': 1.08, 'y': 3.849, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R6', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 3.239, 'y': 2.31, 'dx': 1.0, 'dy': 1.075}, {'x': 3.239, 'y': 0.61, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R9', 'value': '27', 'package': '0603-NO', 'pads': [{'x': -17.716, 'y': 0.039, 'dx': 1.0, 'dy': 1.075}, {'x': -17.716, 'y': 1.739, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R10', 'value': '27', 'package': '0603-NO', 'pads': [{'x': -17.018, 'y': -3.009, 'dx': 1.0, 'dy': 1.075}, {'x': -17.018, 'y': -1.309, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R11', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 19.558, 'y': 3.849, 'dx': 1.0, 'dy': 1.075}, {'x': 19.558, 'y': 5.549, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'D1', 'value': 'NSR0320', 'package': 'SOD-323_MINI', 'pads': [{'x': 16.837, 'y': 6.985, 'dx': 0.9, 'dy': 0.8}, {'x': 18.977, 'y': 6.985, 'dx': 0.9, 'dy': 0.8}]}, {'name': 'SW3', 'value': 'Mini RA Switch', 'package': 'SPST_TACTILE_RA_2*4*3.5MM', 'pads': [{'x': 22.707, 'y': 2.199, 'dx': 1.3, 'dy': 1.1}, {'x': 22.707, 'y': 5.548, 'dx': 1.3, 'dy': 1.1}, {'x': 24.384, 'y': 1.574, 'dx': 1.2, 'dy': 0.9}, {'x': 24.384, 'y': 6.173, 'dx': 1.2, 'dy': 0.9}]}], 'big': [{'name': 'X1', 'kind': 'jstph', 'package': 'JSTPH2_BATT', 'value': 'JSTPH', 'x': -14.478, 'y': 7.124, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}, {'name': 'X6', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB Type C', 'x': -22.928, 'y': 0.0, 'w': 7.355, 'h': 8.94, 'd': 3.2, 'bottom': False}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1', 'usb': 'X6'}, anchored=['3V', '3V_2', 'A0', 'A1', 'A2', 'A3', 'BAT', 'D10', 'D11', 'D12', 'D13', 'D24', 'D25', 'D4', 'D5', 'D6', 'D9', 'EN', 'GND', 'MI', 'MO', 'RST', 'RX', 'SCK', 'SCL', 'SDA', 'TX', 'USB'])
kit.export()
