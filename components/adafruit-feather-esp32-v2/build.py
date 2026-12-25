"""Feather ESP32 V2 (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit ESP32 Feather V2.brd in Adafruit-ESP32-Feather-V2-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted. The BAT and USB pads are drawn but not listed: the guide gives no voltage range for them. The NC pad is drawn only."""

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
g = {'width': 50.8, 'height': 22.86, 'holes': [{'x': 22.86, 'y': -8.89, 'drill': 2.54}, {'x': 22.86, 'y': 8.89, 'drill': 2.54}, {'x': -22.86, 'y': 8.89, 'drill': 2.5}, {'x': -22.86, 'y': -8.89, 'drill': 2.5}, {'x': -22.733, 'y': 0.0, 'drill': 0.65}, {'x': -22.733, 'y': 0.0, 'drill': 0.65}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 19.05, 'y': -10.16, 'id': 'E37', 'label': '37'}, {'x': 16.51, 'y': -10.16, 'id': 'TX', 'label': 'TX'}, {'x': 13.97, 'y': -10.16, 'id': 'RX', 'label': 'RX'}, {'x': 11.43, 'y': -10.16, 'id': 'MI', 'label': 'MI'}, {'x': 8.89, 'y': -10.16, 'id': 'MO', 'label': 'MO'}, {'x': 6.35, 'y': -10.16, 'id': 'SCK', 'label': 'SCK'}, {'x': 3.81, 'y': -10.16, 'id': 'A5', 'label': 'A5'}, {'x': 1.27, 'y': -10.16, 'id': 'A4', 'label': 'A4'}, {'x': -1.27, 'y': -10.16, 'id': 'A3', 'label': 'A3'}, {'x': -3.81, 'y': -10.16, 'id': 'A2', 'label': 'A2'}, {'x': -6.35, 'y': -10.16, 'id': 'A1', 'label': 'A1'}, {'x': -8.89, 'y': -10.16, 'id': 'A0', 'label': 'A0'}, {'x': -11.43, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -16.51, 'y': -10.16, 'id': '3V', 'label': '3V'}, {'x': -19.05, 'y': -10.16, 'id': 'RST', 'label': 'RST'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -6.35, 'y': 10.16, 'id': 'EN', 'label': 'EN'}, {'x': -1.27, 'y': 10.16, 'id': 'E13', 'label': '13'}, {'x': 1.27, 'y': 10.16, 'id': 'E12', 'label': '12'}, {'x': 3.81, 'y': 10.16, 'id': 'E27', 'label': '27'}, {'x': 6.35, 'y': 10.16, 'id': 'E33', 'label': '33'}, {'x': 8.89, 'y': 10.16, 'id': 'E15', 'label': '15'}, {'x': 11.43, 'y': 10.16, 'id': 'E32', 'label': '32'}, {'x': 13.97, 'y': 10.16, 'id': 'E14', 'label': '14'}, {'x': 16.51, 'y': 10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 19.05, 'y': 10.16, 'id': 'SDA', 'label': 'SDA'}]}], 'other_th': [(-13.97, -10.16), (-8.89, 10.16), (-3.81, 10.16), (-23.943, 4.32), (-23.943, -4.32), (-19.763, -4.32), (-19.763, 4.32)], 'smd': [{'name': 'C6', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -3.135, 'y': 3.803, 'dx': 1.5, 'dy': 1.24}, {'x': -3.135, 'y': 1.903, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C8', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -5.128, 'y': 3.811, 'dx': 1.5, 'dy': 1.24}, {'x': -5.128, 'y': 1.911, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U$34', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -13.97, 'y': 9.652, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$35', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 21.002, 'y': -10.191, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U2', 'value': 'AP2112-3.3', 'package': 'SOT23-5', 'pads': [{'x': -3.335, 'y': 5.337, 'dx': 1.2, 'dy': 0.55}, {'x': -3.335, 'y': 6.287, 'dx': 1.2, 'dy': 0.55}, {'x': -3.335, 'y': 7.237, 'dx': 1.2, 'dy': 0.55}, {'x': -5.936, 'y': 7.237, 'dx': 1.2, 'dy': 0.55}, {'x': -5.936, 'y': 5.337, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'D4', 'value': 'MBR540', 'package': 'SOD-123', 'pads': [{'x': -11.231, 'y': 0.699, 'dx': 1.4, 'dy': 1.4}, {'x': -14.931, 'y': 0.699, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'X1', 'value': 'JSTPH', 'package': 'JSTPH2_BATT', 'pads': [{'x': -15.414, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -13.414, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -17.814, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}, {'x': -11.014, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'U3', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': -9.555, 'y': 3.49, 'dx': 1.2, 'dy': 0.55}, {'x': -9.555, 'y': 2.54, 'dx': 1.2, 'dy': 0.55}, {'x': -9.555, 'y': 1.59, 'dx': 1.2, 'dy': 0.55}, {'x': -6.955, 'y': 1.59, 'dx': 1.2, 'dy': 0.55}, {'x': -6.955, 'y': 3.49, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'CHG', 'value': 'ORANGE', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -22.618, 'y': -5.969, 'dx': 0.8, 'dy': 0.8}, {'x': -24.118, 'y': -5.969, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R2', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -20.281, 'y': -7.239, 'dx': 1.075, 'dy': 1.0}, {'x': -18.581, 'y': -7.239, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C3', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -9.395, 'y': 7.175, 'dx': 1.24, 'dy': 1.5}, {'x': -7.495, 'y': 7.175, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -11.602, 'y': -4.28, 'dx': 0.9, 'dy': 0.9}, {'x': -11.602, 'y': -5.88, 'dx': 0.9, 'dy': 0.9}, {'x': -15.702, 'y': -5.88, 'dx': 0.9, 'dy': 0.9}, {'x': -15.702, 'y': -4.28, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'D3', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -23.8, 'y': 5.905, 'dx': 0.8, 'dy': 0.8}, {'x': -22.3, 'y': 5.905, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R10', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -19.812, 'y': 10.502, 'dx': 1.0, 'dy': 1.075}, {'x': -19.812, 'y': 8.802, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 16.576, 'y': 7.366, 'dx': 1.24, 'dy': 1.5}, {'x': 18.476, 'y': 7.366, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R7', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': -1.968, 'y': 7.136, 'dx': 1.0, 'dy': 1.075}, {'x': -1.968, 'y': 5.437, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.361, 'y': -7.302, 'dx': 1.24, 'dy': 1.5}, {'x': -8.461, 'y': -7.302, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'Q3', 'value': 'DMG3415U', 'package': 'SOT23-R', 'pads': [{'x': -13.652, 'y': -0.778, 'dx': 0.635, 'dy': 1.016}, {'x': -12.702, 'y': -2.778, 'dx': 0.635, 'dy': 1.016}, {'x': -14.602, 'y': -2.778, 'dx': 0.635, 'dy': 1.016}]}, {'name': 'R12', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': -9.295, 'y': 0.254, 'dx': 1.075, 'dy': 1.0}, {'x': -7.595, 'y': 0.254, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R13', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -0.919, 'y': -0.928, 'dx': 0.45, 'dy': 0.9}, {'x': -0.919, 'y': -2.628, 'dx': 0.45, 'dy': 0.9}, {'x': -0.019, 'y': -0.928, 'dx': 0.45, 'dy': 0.9}, {'x': 0.781, 'y': -0.928, 'dx': 0.45, 'dy': 0.9}, {'x': 1.681, 'y': -0.928, 'dx': 0.45, 'dy': 0.9}, {'x': 1.681, 'y': -2.628, 'dx': 0.45, 'dy': 0.9}, {'x': -0.019, 'y': -2.628, 'dx': 0.45, 'dy': 0.9}, {'x': 0.781, 'y': -2.628, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'R1', 'value': '200K', 'package': '0603-NO', 'pads': [{'x': -1.27, 'y': 3.326, 'dx': 1.0, 'dy': 1.075}, {'x': -1.27, 'y': 1.626, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '200K', 'package': '0603-NO', 'pads': [{'x': 1.739, 'y': 4.001, 'dx': 1.075, 'dy': 1.0}, {'x': 0.039, 'y': 4.001, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C4', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -17.145, 'y': -7.073, 'dx': 1.0, 'dy': 1.075}, {'x': -17.145, 'y': -5.373, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -9.486, 'y': 5.017, 'dx': 1.075, 'dy': 1.0}, {'x': -7.786, 'y': 5.017, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'X3', 'value': 'ESP32-PICO-MINI-02MINI', 'package': 'ESP32-PICO-MINI', 'pads': [{'x': 17.97, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 17.17, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 16.37, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 15.57, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 14.77, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 13.97, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 13.17, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 12.37, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 11.57, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 10.77, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 9.97, 'y': 5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 18.92, 'y': 5.95, 'dx': 0.7, 'dy': 0.7}, {'x': 9.02, 'y': 5.95, 'dx': 0.7, 'dy': 0.7}, {'x': 18.92, 'y': -5.95, 'dx': 0.7, 'dy': 0.7}, {'x': 9.02, 'y': -5.95, 'dx': 0.7, 'dy': 0.7}, {'x': 17.97, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 17.17, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 16.37, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 15.57, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 14.77, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 13.97, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 13.17, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 12.37, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 11.57, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 10.77, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 9.97, 'y': -5.9, 'dx': 0.4, 'dy': 0.8}, {'x': 9.07, 'y': 4.8, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 4.0, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 3.2, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 2.4, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 1.6, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 0.8, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': 0.0, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -0.8, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -1.6, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -2.4, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -3.2, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -4.0, 'dx': 0.8, 'dy': 0.4}, {'x': 9.07, 'y': -4.8, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -4.8, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -4.0, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -3.2, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -2.4, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -1.6, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -0.8, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': -0.0, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 0.8, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 1.6, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 2.4, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 3.2, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 4.0, 'dx': 0.8, 'dy': 0.4}, {'x': 18.87, 'y': 4.8, 'dx': 0.8, 'dy': 0.4}, {'x': 13.97, 'y': 0.0, 'dx': 1.45, 'dy': 1.45}, {'x': 13.97, 'y': 1.95, 'dx': 1.45, 'dy': 1.45}, {'x': 12.02, 'y': 1.95, 'dx': 1.45, 'dy': 1.45}, {'x': 12.02, 'y': 0.0, 'dx': 1.45, 'dy': 1.45}, {'x': 12.02, 'y': -1.95, 'dx': 1.45, 'dy': 1.45}, {'x': 13.97, 'y': -1.95, 'dx': 1.45, 'dy': 1.45}, {'x': 15.92, 'y': -1.95, 'dx': 1.45, 'dy': 1.45}, {'x': 15.92, 'y': -0.0, 'dx': 1.45, 'dy': 1.45}, {'x': 15.92, 'y': 1.95, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'C5', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 0.039, 'y': 5.398, 'dx': 1.075, 'dy': 1.0}, {'x': 1.739, 'y': 5.398, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'LED1', 'value': 'WS2812B3535', 'package': 'LED3535', 'pads': [{'x': 7.592, 'y': -6.209, 'dx': 1.0, 'dy': 0.85}, {'x': 4.092, 'y': -6.209, 'dx': 1.0, 'dy': 0.85}, {'x': 7.592, 'y': -4.459, 'dx': 1.0, 'dy': 0.85}, {'x': 4.092, 'y': -4.459, 'dx': 1.0, 'dy': 0.85}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QTRA', 'package': 'JST_SH4_RA', 'pads': [{'x': 6.068, 'y': 3.818, 'dx': 1.55, 'dy': 0.6}, {'x': 6.068, 'y': 4.818, 'dx': 1.55, 'dy': 0.6}, {'x': 6.068, 'y': 2.818, 'dx': 1.55, 'dy': 0.6}, {'x': 6.068, 'y': 5.818, 'dx': 1.55, 'dy': 0.6}, {'x': 3.519, 'y': 7.118, 'dx': 1.8, 'dy': 1.2}, {'x': 3.519, 'y': 1.518, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'R5', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -16.764, 'y': -0.738, 'dx': 1.0, 'dy': 1.075}, {'x': -16.764, 'y': -2.438, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R6', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -16.7, 'y': 0.674, 'dx': 1.0, 'dy': 1.075}, {'x': -16.7, 'y': 2.374, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C10', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -9.525, 'y': -2.882, 'dx': 1.0, 'dy': 1.075}, {'x': -9.525, 'y': -1.182, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C11', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -8.23, 'y': -5.651, 'dx': 1.075, 'dy': 1.0}, {'x': -9.93, 'y': -5.651, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'IC3', 'value': 'CP2102N-24', 'package': 'QFN24_4MM_SMSC', 'pads': [{'x': -6.889, 'y': -1.417, 'dx': 0.8, 'dy': 0.28}, {'x': -6.889, 'y': -1.917, 'dx': 0.8, 'dy': 0.28}, {'x': -6.889, 'y': -2.417, 'dx': 0.8, 'dy': 0.28}, {'x': -6.889, 'y': -2.917, 'dx': 0.8, 'dy': 0.28}, {'x': -6.889, 'y': -3.417, 'dx': 0.8, 'dy': 0.28}, {'x': -6.889, 'y': -3.917, 'dx': 0.8, 'dy': 0.28}, {'x': -6.139, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -5.639, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -5.139, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -4.639, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -4.139, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -3.639, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': -2.889, 'y': -3.917, 'dx': 0.8, 'dy': 0.28}, {'x': -2.889, 'y': -3.417, 'dx': 0.8, 'dy': 0.28}, {'x': -2.889, 'y': -2.917, 'dx': 0.8, 'dy': 0.28}, {'x': -2.889, 'y': -2.417, 'dx': 0.8, 'dy': 0.28}, {'x': -2.889, 'y': -1.917, 'dx': 0.8, 'dy': 0.28}, {'x': -2.889, 'y': -1.417, 'dx': 0.8, 'dy': 0.28}, {'x': -3.639, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -4.139, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -4.639, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -5.139, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -5.639, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -6.139, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -4.889, 'y': -2.667, 'dx': 2.5, 'dy': 2.5}]}, {'name': 'C12', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -11.049, 'y': -2.882, 'dx': 1.0, 'dy': 1.075}, {'x': -11.049, 'y': -1.182, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'Q5', 'value': 'DUAL NPN', 'package': 'SOT363', 'pads': [{'x': 1.83, 'y': 2.741, 'dx': 0.5, 'dy': 0.5}, {'x': 1.08, 'y': 2.741, 'dx': 0.4, 'dy': 0.5}, {'x': 0.33, 'y': 2.742, 'dx': 0.5, 'dy': 0.5}, {'x': 0.33, 'y': 0.942, 'dx': 0.5, 'dy': 0.5}, {'x': 1.08, 'y': 0.941, 'dx': 0.4, 'dy': 0.5}, {'x': 1.83, 'y': 0.941, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'C7', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 7.303, 'y': -0.193, 'dx': 1.5, 'dy': 1.24}, {'x': 7.303, 'y': -2.093, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U1', 'value': 'AP2112-3.3', 'package': 'SOT23-5', 'pads': [{'x': 3.081, 'y': -0.574, 'dx': 1.2, 'dy': 0.55}, {'x': 3.081, 'y': -1.524, 'dx': 1.2, 'dy': 0.55}, {'x': 3.081, 'y': -2.474, 'dx': 1.2, 'dy': 0.55}, {'x': 5.682, 'y': -2.474, 'dx': 1.2, 'dy': 0.55}, {'x': 5.682, 'y': -0.574, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -1.224, 'y': -5.88, 'dx': 0.9, 'dy': 0.9}, {'x': -1.224, 'y': -4.28, 'dx': 0.9, 'dy': 0.9}, {'x': 2.876, 'y': -4.28, 'dx': 0.9, 'dy': 0.9}, {'x': 2.876, 'y': -5.88, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'C9', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -2.857, 'y': -5.881, 'dx': 1.0, 'dy': 1.075}, {'x': -2.857, 'y': -7.581, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C13', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -0.124, 'y': 6.922, 'dx': 1.24, 'dy': 1.5}, {'x': 1.776, 'y': 6.922, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R9', 'value': '47K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -6.888, 'y': -5.817, 'dx': 0.45, 'dy': 0.9}, {'x': -6.888, 'y': -7.517, 'dx': 0.45, 'dy': 0.9}, {'x': -5.988, 'y': -5.817, 'dx': 0.45, 'dy': 0.9}, {'x': -5.188, 'y': -5.817, 'dx': 0.45, 'dy': 0.9}, {'x': -4.288, 'y': -5.817, 'dx': 0.45, 'dy': 0.9}, {'x': -4.288, 'y': -7.517, 'dx': 0.45, 'dy': 0.9}, {'x': -5.988, 'y': -7.517, 'dx': 0.45, 'dy': 0.9}, {'x': -5.188, 'y': -7.517, 'dx': 0.45, 'dy': 0.9}]}], 'big': [{'name': 'X1', 'kind': 'jstph', 'package': 'JSTPH2_BATT', 'value': 'JSTPH', 'x': -14.414, 'y': 7.124, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}, {'name': 'X3', 'kind': 'rfmod', 'package': 'ESP32-PICO-MINI', 'value': 'ESP32-PICO-MINI-02MINI', 'x': 16.67, 'y': -0.0, 'w': 16.6, 'h': 13.2, 'd': 2.4, 'bottom': False}, {'name': 'X6', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB Type C', 'x': -22.866, 'y': 0.0, 'w': 7.355, 'h': 8.94, 'd': 3.2, 'bottom': False}], 'main': 'X3'}
g["modinfo"] = dict(label='ESP32-PICO-MINI-02', ant=4.1)
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'X3', 'batt': 'X1'}, anchored=['3V', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'E12', 'E13', 'E14', 'E15', 'E27', 'E32', 'E33', 'E37', 'EN', 'GND', 'MI', 'MO', 'RST', 'RX', 'SCK', 'SCL', 'SDA', 'TX'])
kit.export()
