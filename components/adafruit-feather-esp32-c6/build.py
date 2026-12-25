"""Feather ESP32-C6 (Adafruit). Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit Feather ESP32-C6.brd in Adafruit-ESP32-C6-Feather-PCB. Header pad names come from Adafruit's pin diagram or photo (see sources).  Chip and connectors are simplified boxes sized to their pads."""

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
g = {'width': 50.8, 'height': 22.86, 'holes': [{'x': 22.86, 'y': -9.588, 'drill': 2.2}, {'x': 22.86, 'y': 9.525, 'drill': 2.2}, {'x': -22.86, 'y': 8.89, 'drill': 2.5}, {'x': -22.86, 'y': -8.89, 'drill': 2.5}, {'x': -21.463, 'y': 0.0, 'drill': 0.65}, {'x': -21.463, 'y': 0.0, 'drill': 0.65}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': -8.89, 'y': 10.16, 'id': 'VBAT', 'label': 'VBAT'}, {'x': -6.35, 'y': 10.16, 'id': 'EN', 'label': 'EN'}, {'x': -3.81, 'y': 10.16, 'id': 'VBUS', 'label': 'VBUS'}, {'x': -1.27, 'y': 10.16, 'id': 'D15', 'label': 'D15'}, {'x': 1.27, 'y': 10.16, 'id': 'D14', 'label': 'D14'}, {'x': 3.81, 'y': 10.16, 'id': 'D0', 'label': 'D0'}, {'x': 6.35, 'y': 10.16, 'id': 'D8', 'label': 'D8'}, {'x': 8.89, 'y': 10.16, 'id': 'D7', 'label': 'D7'}, {'x': 11.43, 'y': 10.16, 'id': 'D6', 'label': 'D6'}, {'x': 13.97, 'y': 10.16, 'id': 'D5', 'label': 'D5'}, {'x': 16.51, 'y': 10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 19.05, 'y': 10.16, 'id': 'SDA', 'label': 'SDA'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': -19.05, 'y': -10.16, 'id': 'RST', 'label': 'RST'}, {'x': -16.51, 'y': -10.16, 'id': '3V', 'label': '3V'}, {'x': -13.97, 'y': -10.16, 'id': '3V_2', 'label': '3V_2'}, {'x': -11.43, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -8.89, 'y': -10.16, 'id': 'A0', 'label': 'A0'}, {'x': -6.35, 'y': -10.16, 'id': 'A1', 'label': 'A1'}, {'x': -3.81, 'y': -10.16, 'id': 'A2', 'label': 'A2'}, {'x': -1.27, 'y': -10.16, 'id': 'A3', 'label': 'A3'}, {'x': 1.27, 'y': -10.16, 'id': 'A4', 'label': 'A4'}, {'x': 3.81, 'y': -10.16, 'id': 'A5', 'label': 'A5'}, {'x': 6.35, 'y': -10.16, 'id': 'SCK', 'label': 'SCK'}, {'x': 8.89, 'y': -10.16, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 11.43, 'y': -10.16, 'id': 'MISO', 'label': 'MISO'}, {'x': 13.97, 'y': -10.16, 'id': 'RX', 'label': 'RX'}, {'x': 16.51, 'y': -10.16, 'id': 'TX', 'label': 'TX'}, {'x': 19.05, 'y': -10.16, 'id': 'D9', 'label': 'D9'}]}], 'other_th': [(-23.943, 4.32), (-23.943, -4.32), (-19.763, -4.32), (-19.763, 4.32)], 'smd': [{'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -12.457, 'y': -1.087, 'dx': 1.5, 'dy': 1.24}, {'x': -12.457, 'y': -2.987, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.776, 'y': -5.282, 'dx': 1.5, 'dy': 1.24}, {'x': -5.776, 'y': -7.182, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U$34', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -13.97, 'y': 9.652, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$35', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 20.977, 'y': -10.432, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U2', 'value': 'AP2112/RT9080-3.3', 'package': 'SOT23-5', 'pads': [{'x': -10.805, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -9.855, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -8.905, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -8.905, 'y': 0.03, 'dx': 0.55, 'dy': 1.2}, {'x': -10.805, 'y': 0.03, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'D4', 'value': 'MBR540', 'package': 'SOD-123', 'pads': [{'x': -12.387, 'y': 0.559, 'dx': 1.4, 'dy': 1.4}, {'x': -16.087, 'y': 0.559, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'X1', 'value': 'JSTPH', 'package': 'JSTPH2_BATT', 'pads': [{'x': -15.478, 'y': 4.238, 'dx': 1.0, 'dy': 4.6}, {'x': -13.478, 'y': 4.238, 'dx': 1.0, 'dy': 4.6}, {'x': -17.878, 'y': 9.438, 'dx': 1.6, 'dy': 3.4}, {'x': -11.078, 'y': 9.438, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'U3', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': -8.24, 'y': 3.526, 'dx': 0.55, 'dy': 1.2}, {'x': -7.29, 'y': 3.526, 'dx': 0.55, 'dy': 1.2}, {'x': -6.34, 'y': 3.526, 'dx': 0.55, 'dy': 1.2}, {'x': -6.34, 'y': 6.126, 'dx': 0.55, 'dy': 1.2}, {'x': -8.24, 'y': 6.126, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'CHG', 'value': 'ORANGE', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -23.189, 'y': -5.969, 'dx': 0.8, 'dy': 0.8}, {'x': -24.689, 'y': -5.969, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R2', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -19.913, 'y': -7.315, 'dx': 1.075, 'dy': 1.0}, {'x': -18.213, 'y': -7.315, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C12', 'value': '10uF', 'package': '_0805MP', 'pads': [{'x': -4.877, 'y': 4.255, 'dx': 1.2, 'dy': 1.3}, {'x': -2.845, 'y': 4.255, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_RKB2_4.6X2.8', 'pads': [{'x': -12.632, 'y': -5.275, 'dx': 1.0, 'dy': 0.7}, {'x': -12.632, 'y': -7.425, 'dx': 1.0, 'dy': 0.7}, {'x': -16.578, 'y': -7.425, 'dx': 1.0, 'dy': 0.7}, {'x': -16.578, 'y': -5.275, 'dx': 1.0, 'dy': 0.7}]}, {'name': 'D3', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -24.689, 'y': 6.096, 'dx': 0.8, 'dy': 0.8}, {'x': -23.189, 'y': 6.096, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R10', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -19.685, 'y': 10.121, 'dx': 1.0, 'dy': 1.075}, {'x': -19.685, 'y': 8.421, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.061, 'y': -0.442, 'dx': 1.5, 'dy': 1.24}, {'x': -7.061, 'y': 1.458, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R7', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': -7.581, 'y': -2.553, 'dx': 1.075, 'dy': 1.0}, {'x': -5.881, 'y': -2.553, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.665, 'y': 1.702, 'dx': 1.24, 'dy': 1.5}, {'x': -8.765, 'y': 1.702, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'Q3', 'value': 'DMG3415U', 'package': 'SOT23-R', 'pads': [{'x': -14.999, 'y': -0.918, 'dx': 0.635, 'dy': 1.016}, {'x': -14.049, 'y': -2.918, 'dx': 0.635, 'dy': 1.016}, {'x': -15.949, 'y': -2.918, 'dx': 0.635, 'dy': 1.016}]}, {'name': 'R12', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': -18.187, 'y': -5.766, 'dx': 1.075, 'dy': 1.0}, {'x': -19.887, 'y': -5.766, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C4', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -2.54, 'y': -7.327, 'dx': 1.0, 'dy': 1.075}, {'x': -2.54, 'y': -5.627, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -9.728, 'y': 3.595, 'dx': 1.0, 'dy': 1.075}, {'x': -9.728, 'y': 5.295, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'X3', 'value': 'USB C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': -19.188, 'y': 3.2, 'dx': 1.15, 'dy': 0.575}, {'x': -19.188, 'y': 2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -19.188, 'y': 1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': 1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': 0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': 0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': -0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': -0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': -1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': -1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -19.188, 'y': -2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -19.188, 'y': -3.2, 'dx': 1.15, 'dy': 0.575}]}, {'name': 'R5', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -17.209, 'y': -4.0, 'dx': 1.0, 'dy': 1.075}, {'x': -17.209, 'y': -2.3, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R8', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -21.17, 'y': 5.842, 'dx': 1.075, 'dy': 1.0}, {'x': -19.47, 'y': 5.842, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_RKB2_4.6X2.8', 'pads': [{'x': -7.298, 'y': -5.275, 'dx': 1.0, 'dy': 0.7}, {'x': -7.298, 'y': -7.425, 'dx': 1.0, 'dy': 0.7}, {'x': -11.244, 'y': -7.425, 'dx': 1.0, 'dy': 0.7}, {'x': -11.244, 'y': -5.275, 'dx': 1.0, 'dy': 0.7}]}, {'name': 'R1', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -4.064, 'y': -7.327, 'dx': 1.0, 'dy': 1.075}, {'x': -4.064, 'y': -5.627, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'CONN1', 'value': 'JST SH', 'package': 'JST_SH4_RA', 'pads': [{'x': -1.362, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -1.362, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -1.362, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -1.362, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -3.91, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -3.91, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'LED1', 'value': 'WS2812B_3535FULL', 'package': 'LED3535_FULLPADS', 'pads': [{'x': 3.394, 'y': -4.713, 'dx': 1.0, 'dy': 0.85}, {'x': 6.394, 'y': -4.713, 'dx': 2.0, 'dy': 0.85}, {'x': 3.794, 'y': -6.463, 'dx': 1.8, 'dy': 0.85}, {'x': 6.794, 'y': -6.463, 'dx': 1.2, 'dy': 0.85}]}, {'name': 'C7', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.844, 'y': 6.223, 'dx': 1.24, 'dy': 1.5}, {'x': 3.744, 'y': 6.223, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C9', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.844, 'y': 4.255, 'dx': 1.24, 'dy': 1.5}, {'x': 3.744, 'y': 4.255, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C10', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 16.676, 'y': 7.366, 'dx': 1.075, 'dy': 1.0}, {'x': 18.376, 'y': 7.366, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C11', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.585, 'y': -3.175, 'dx': 1.24, 'dy': 1.5}, {'x': -0.315, 'y': -3.175, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U5', 'value': 'AP2112/RT9080-3.3', 'package': 'SOT23-5', 'pads': [{'x': -1.046, 'y': -5.146, 'dx': 1.2, 'dy': 0.55}, {'x': -1.046, 'y': -6.096, 'dx': 1.2, 'dy': 0.55}, {'x': -1.046, 'y': -7.046, 'dx': 1.2, 'dy': 0.55}, {'x': 1.554, 'y': -7.046, 'dx': 1.2, 'dy': 0.55}, {'x': 1.554, 'y': -5.146, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 2.374, 'y': 1.808, 'dx': 0.9, 'dy': 0.45}, {'x': 0.674, 'y': 1.808, 'dx': 0.9, 'dy': 0.45}, {'x': 2.374, 'y': 0.908, 'dx': 0.9, 'dy': 0.45}, {'x': 2.374, 'y': 0.108, 'dx': 0.9, 'dy': 0.45}, {'x': 2.374, 'y': -0.792, 'dx': 0.9, 'dy': 0.45}, {'x': 0.674, 'y': -0.792, 'dx': 0.9, 'dy': 0.45}, {'x': 0.674, 'y': 0.908, 'dx': 0.9, 'dy': 0.45}, {'x': 0.674, 'y': 0.108, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'X2', 'value': 'MAX17048/T', 'package': 'TDFN8_2X2MM', 'pads': [{'x': -4.56, 'y': 5.541, 'dx': 0.275, 'dy': 0.7}, {'x': -4.06, 'y': 5.541, 'dx': 0.275, 'dy': 0.7}, {'x': -3.56, 'y': 5.541, 'dx': 0.275, 'dy': 0.7}, {'x': -3.06, 'y': 5.541, 'dx': 0.275, 'dy': 0.7}, {'x': -3.06, 'y': 7.541, 'dx': 0.275, 'dy': 0.7}, {'x': -3.56, 'y': 7.541, 'dx': 0.275, 'dy': 0.7}, {'x': -4.06, 'y': 7.541, 'dx': 0.275, 'dy': 0.7}, {'x': -4.56, 'y': 7.541, 'dx': 0.275, 'dy': 0.7}, {'x': -3.81, 'y': 6.541, 'dx': 1.38, 'dy': 0.8}]}, {'name': 'U1', 'value': 'ESP32-C6-MINI_MINI', 'package': 'ESP32-PICO-MINI', 'pads': [{'x': 18.351, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 17.551, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 16.751, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 15.951, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 15.151, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 14.351, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 13.551, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 12.751, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 11.951, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 11.151, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 10.351, 'y': 6.027, 'dx': 0.4, 'dy': 0.8}, {'x': 19.301, 'y': 6.077, 'dx': 0.7, 'dy': 0.7}, {'x': 9.401, 'y': 6.077, 'dx': 0.7, 'dy': 0.7}, {'x': 19.301, 'y': -5.823, 'dx': 0.7, 'dy': 0.7}, {'x': 9.401, 'y': -5.823, 'dx': 0.7, 'dy': 0.7}, {'x': 18.351, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 17.551, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 16.751, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 15.951, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 15.151, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 14.351, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 13.551, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 12.751, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 11.951, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 11.151, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 10.351, 'y': -5.773, 'dx': 0.4, 'dy': 0.8}, {'x': 9.451, 'y': 4.927, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 4.127, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 3.327, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 2.527, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 1.727, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 0.927, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': 0.127, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -0.673, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -1.473, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -2.273, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -3.073, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -3.873, 'dx': 0.8, 'dy': 0.4}, {'x': 9.451, 'y': -4.673, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -4.673, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -3.873, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -3.073, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -2.273, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -1.473, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': -0.673, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 0.127, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 0.927, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 1.727, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 2.527, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 3.327, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 4.127, 'dx': 0.8, 'dy': 0.4}, {'x': 19.251, 'y': 4.927, 'dx': 0.8, 'dy': 0.4}, {'x': 14.351, 'y': 0.127, 'dx': 1.45, 'dy': 1.45}, {'x': 14.351, 'y': 2.077, 'dx': 1.45, 'dy': 1.45}, {'x': 12.401, 'y': 2.077, 'dx': 1.45, 'dy': 1.45}, {'x': 12.401, 'y': 0.127, 'dx': 1.45, 'dy': 1.45}, {'x': 12.401, 'y': -1.823, 'dx': 1.45, 'dy': 1.45}, {'x': 14.351, 'y': -1.823, 'dx': 1.45, 'dy': 1.45}, {'x': 16.301, 'y': -1.823, 'dx': 1.45, 'dy': 1.45}, {'x': 16.301, 'y': 0.127, 'dx': 1.45, 'dy': 1.45}, {'x': 16.301, 'y': 2.077, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'R6', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': 5.08, 'y': -0.469, 'dx': 1.0, 'dy': 1.075}, {'x': 5.08, 'y': 1.231, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U4', 'value': 'AHT20-F', 'package': 'LONGAN-IC_SNR6-1.0-3X3X1MM', 'pads': [{'x': -1.635, 'y': 4.606, 'dx': 0.5, 'dy': 0.95}, {'x': -0.635, 'y': 4.606, 'dx': 0.5, 'dy': 0.95}, {'x': 0.365, 'y': 4.605, 'dx': 0.5, 'dy': 0.95}, {'x': 0.365, 'y': 7.205, 'dx': 0.5, 'dy': 0.95}, {'x': -0.635, 'y': 7.205, 'dx': 0.5, 'dy': 0.95}, {'x': -1.635, 'y': 7.206, 'dx': 0.5, 'dy': 0.95}]}], 'big': [{'name': 'X1', 'kind': 'jstph', 'package': 'JSTPH2_BATT', 'value': 'JSTPH', 'x': -14.478, 'y': 7.188, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}, {'name': 'X3', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB C', 'x': -22.866, 'y': 0.0, 'w': 7.355, 'h': 8.94, 'd': 3.2, 'bottom': False}, {'name': 'U1', 'kind': 'rfmod', 'package': 'ESP32-PICO-MINI', 'value': 'ESP32-C6-MINI_MINI', 'x': 17.051, 'y': 0.127, 'w': 16.6, 'h': 13.2, 'd': 2.4, 'bottom': False}], 'main': 'U1'}
g["modinfo"] = dict(label='ESP32-C6-MINI-1', ant=4.1)
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'usb': 'X3'}, anchored=['3V', '3V_2', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'D0', 'D14', 'D15', 'D5', 'D6', 'D7', 'D8', 'D9', 'EN', 'GND', 'MISO', 'MOSI', 'RST', 'RX', 'SCK', 'SCL', 'SDA', 'TX', 'VBAT', 'VBUS'])
kit.export()
