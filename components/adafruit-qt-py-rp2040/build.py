"""QT Py RP2040 (Adafruit). Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit QT Py RP2040.brd in Adafruit-QT-Py-RP2040-PCB. Header pad names come from Adafruit's pin diagram or photo (see sources).  Chip and connectors are simplified boxes sized to their pads."""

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
g = {'width': 17.78, 'height': 20.701, 'holes': [{'x': 0.0, 'y': 7.569, 'drill': 0.65}, {'x': 0.0, 'y': 7.569, 'drill': 0.65}], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -7.62, 'y': 7.62, 'id': 'A0', 'label': 'A0'}, {'x': -7.62, 'y': 5.08, 'id': 'A1', 'label': 'A1'}, {'x': -7.62, 'y': 2.54, 'id': 'A2', 'label': 'A2'}, {'x': -7.62, 'y': 0.0, 'id': 'A3', 'label': 'A3'}, {'x': -7.62, 'y': -2.54, 'id': 'SDA', 'label': 'SDA'}, {'x': -7.62, 'y': -5.08, 'id': 'SCL', 'label': 'SCL'}, {'x': -7.62, 'y': -7.62, 'id': 'TX', 'label': 'TX'}]}, {'horiz': False, 'out': 1, 'pins': [{'x': 7.62, 'y': 7.62, 'id': '5V', 'label': '5V'}, {'x': 7.62, 'y': 5.08, 'id': 'GND', 'label': 'GND'}, {'x': 7.62, 'y': 2.54, 'id': '3V', 'label': '3V'}, {'x': 7.62, 'y': 0.0, 'id': 'MO', 'label': 'MO'}, {'x': 7.62, 'y': -2.54, 'id': 'MI', 'label': 'MI'}, {'x': 7.62, 'y': -5.08, 'id': 'SCK', 'label': 'SCK'}, {'x': 7.62, 'y': -7.62, 'id': 'RX', 'label': 'RX'}]}], 'other_th': [(4.32, 8.779), (-4.32, 8.779), (-4.32, 4.599), (4.32, 4.599)], 'smd': [{'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -1.128, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}, {'x': 0.772, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 4.394, 'y': 0.65, 'dx': 1.5, 'dy': 1.24}, {'x': 4.394, 'y': 2.55, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QTSKINNY', 'package': 'JST_SH4_SKINNY', 'pads': [{'x': -2.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -1.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -3.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -0.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -4.68, 'y': -9.349, 'dx': 1.2, 'dy': 1.8}, {'x': 0.92, 'y': -9.349, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'U1', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 1.249, 'y': -1.623, 'dx': 1.2, 'dy': 0.55}, {'x': 1.249, 'y': -0.673, 'dx': 1.2, 'dy': 0.55}, {'x': 1.249, 'y': 0.277, 'dx': 1.2, 'dy': 0.55}, {'x': -1.351, 'y': 0.277, 'dx': 1.2, 'dy': 0.55}, {'x': -1.351, 'y': -1.623, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'LED1', 'value': 'WS2812B_SK6805_1515', 'package': 'SK6805_1515', 'pads': [{'x': 4.908, 'y': -3.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.008, 'y': -3.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.008, 'y': -4.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.908, 'y': -4.45, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'D1', 'value': '  NSR0320', 'package': 'SOD-323_MINI', 'pads': [{'x': 2.832, 'y': 0.467, 'dx': 0.8, 'dy': 0.9}, {'x': 2.832, 'y': 2.607, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'U$8', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 0.0, 'y': 7.43, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'X2', 'value': 'USB Type C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': 3.2, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': 2.4, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': 1.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 1.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 0.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 0.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -0.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -0.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -1.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -1.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -2.4, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': -3.2, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}]}, {'name': 'R12', 'value': '5.1K', 'package': '_0402NO', 'pads': [{'x': -3.848, 'y': 2.565, 'dx': 0.6, 'dy': 0.6}, {'x': -2.832, 'y': 2.565, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R13', 'value': '5.1K', 'package': '_0402NO', 'pads': [{'x': 1.537, 'y': 1.753, 'dx': 0.6, 'dy': 0.6}, {'x': 1.537, 'y': 2.769, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R9', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 2.603, 'y': -3.137, 'dx': 0.6, 'dy': 0.6}, {'x': 2.603, 'y': -4.153, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C16', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 2.603, 'y': -2.032, 'dx': 0.6, 'dy': 0.6}, {'x': 2.603, 'y': -1.016, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R14', 'value': '27', 'package': '_0402NO', 'pads': [{'x': 0.419, 'y': 2.769, 'dx': 0.6, 'dy': 0.6}, {'x': 0.419, 'y': 1.753, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R15', 'value': '27', 'package': '_0402NO', 'pads': [{'x': -1.613, 'y': 2.642, 'dx': 0.6, 'dy': 0.6}, {'x': -1.613, 'y': 1.626, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -4.534, 'y': 1.097, 'dx': 0.9, 'dy': 0.9}, {'x': -2.934, 'y': 1.097, 'dx': 0.9, 'dy': 0.9}, {'x': -2.934, 'y': -3.003, 'dx': 0.9, 'dy': 0.9}, {'x': -4.534, 'y': -3.003, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': 2.819, 'y': -5.506, 'dx': 0.9, 'dy': 0.9}, {'x': 4.419, 'y': -5.506, 'dx': 0.9, 'dy': 0.9}, {'x': 4.419, 'y': -9.607, 'dx': 0.9, 'dy': 0.9}, {'x': 2.819, 'y': -9.607, 'dx': 0.9, 'dy': 0.9}]}], 'big': [{'name': 'X2', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB Type C', 'x': 0.0, 'y': 7.702, 'w': 8.94, 'h': 7.355, 'd': 3.2, 'bottom': False}], 'main': 'IC2'}
eagle_multi(g, colour=(0.25, 0.03, 0.38), parts_at={'chip': 'IC2', 'usb': 'X2'}, anchored=['3V', '5V', 'A0', 'A1', 'A2', 'A3', 'GND', 'MI', 'MO', 'RX', 'SCK', 'SCL', 'SDA', 'TX'])
# W9 review additions
_pcb = kit.bpy.data.objects["pcb"]
for _h in g["headers"]:
    for _p in _h["pins"]:
        _ex = 8.89 if _p["x"] > 0 else -8.89
        kit.drill(_pcb, 0.5, _ex, _p["y"])
        kit.torus("castellation", 0.5, 0.12, _ex, _p["y"], 1.6, kit.palette()["gold"])
kit.export()
