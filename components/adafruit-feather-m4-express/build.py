"""Feather M4 Express (Adafruit). Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit Feather M4 Express.brd in Adafruit-Feather-M4-Express-PCB. Header pad names come from Adafruit's pinout drawing (see sources). The ATSAMD51 chip and the other parts are simplified boxes sized to their pads."""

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
g = {'width': 50.8, 'height': 22.86, 'holes': [{'x': 22.86, 'y': 8.89, 'drill': 2.54}, {'x': 22.86, 'y': -8.89, 'drill': 2.54}, {'x': -22.86, 'y': 8.89, 'drill': 2.5}, {'x': -22.86, 'y': -8.89, 'drill': 2.5}, {'x': -20.955, 'y': 0.0, 'drill': 0.7}, {'x': -20.955, 'y': 0.0, 'drill': 0.7}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -19.05, 'y': -10.16, 'id': 'RST', 'label': 'RST'}, {'x': -16.51, 'y': -10.16, 'id': '3V', 'label': '3V'}, {'x': -13.97, 'y': -10.16, 'id': 'AREF', 'label': 'AREF'}, {'x': -11.43, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -8.89, 'y': -10.16, 'id': 'A0', 'label': 'A0'}, {'x': -6.35, 'y': -10.16, 'id': 'A1', 'label': 'A1'}, {'x': -3.81, 'y': -10.16, 'id': 'A2', 'label': 'A2'}, {'x': -1.27, 'y': -10.16, 'id': 'A3', 'label': 'A3'}, {'x': 1.27, 'y': -10.16, 'id': 'A4', 'label': 'A4'}, {'x': 3.81, 'y': -10.16, 'id': 'A5', 'label': 'A5'}, {'x': 6.35, 'y': -10.16, 'id': 'SCK', 'label': 'SCK'}, {'x': 8.89, 'y': -10.16, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 11.43, 'y': -10.16, 'id': 'MISO', 'label': 'MISO'}, {'x': 13.97, 'y': -10.16, 'id': 'D0', 'label': 'D0'}, {'x': 16.51, 'y': -10.16, 'id': 'D1', 'label': 'D1'}, {'x': 19.05, 'y': -10.16, 'id': 'D4', 'label': 'D4'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -8.89, 'y': 10.16, 'id': 'BAT', 'label': 'BAT'}, {'x': -6.35, 'y': 10.16, 'id': 'EN', 'label': 'EN'}, {'x': -3.81, 'y': 10.16, 'id': 'USB', 'label': 'USB'}, {'x': -1.27, 'y': 10.16, 'id': 'D13', 'label': 'D13'}, {'x': 1.27, 'y': 10.16, 'id': 'D12', 'label': 'D12'}, {'x': 3.81, 'y': 10.16, 'id': 'D11', 'label': 'D11'}, {'x': 6.35, 'y': 10.16, 'id': 'D10', 'label': 'D10'}, {'x': 8.89, 'y': 10.16, 'id': 'D9', 'label': 'D9'}, {'x': 11.43, 'y': 10.16, 'id': 'D6', 'label': 'D6'}, {'x': 13.97, 'y': 10.16, 'id': 'D5', 'label': 'D5'}, {'x': 16.51, 'y': 10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 19.05, 'y': 10.16, 'id': 'SDA', 'label': 'SDA'}]}], 'other_th': [(-22.855, -3.6), (-22.855, 3.6), (-20.055, 3.3), (-20.055, -3.3)], 'smd': [{'name': 'C6', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -13.358, 'y': -0.642, 'dx': 1.5, 'dy': 1.24}, {'x': -13.358, 'y': -2.542, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C7', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -0.491, 'y': 5.5, 'dx': 1.0, 'dy': 1.075}, {'x': -0.491, 'y': 7.2, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C8', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -11.621, 'y': 2.428, 'dx': 1.24, 'dy': 1.5}, {'x': -9.721, 'y': 2.428, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'L', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -23.805, 'y': 5.929, 'dx': 1.2, 'dy': 1.2}, {'x': -21.705, 'y': 5.929, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'C14', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -14.261, 'y': -7.212, 'dx': 1.075, 'dy': 1.0}, {'x': -12.561, 'y': -7.212, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R7', 'value': '2.2K', 'package': '0603-NO', 'pads': [{'x': -19.685, 'y': 10.375, 'dx': 1.0, 'dy': 1.075}, {'x': -19.685, 'y': 8.675, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U$34', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -14.605, 'y': 9.017, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$35', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 21.002, 'y': -10.661, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -18.052, 'y': -5.689, 'dx': 0.9, 'dy': 0.9}, {'x': -18.052, 'y': -4.089, 'dx': 0.9, 'dy': 0.9}, {'x': -13.952, 'y': -4.09, 'dx': 0.9, 'dy': 0.9}, {'x': -13.952, 'y': -5.69, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'X3', 'value': 'microUSB', 'package': '4UCONN_20329_V2', 'pads': [{'x': -20.18, 'y': 1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': 0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -0.0, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -20.18, 'y': -1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -22.955, 'y': 0.75, 'dx': 2.0, 'dy': 1.0}, {'x': -22.955, 'y': -0.75, 'dx': 2.0, 'dy': 1.0}]}, {'name': 'U2', 'value': 'AP2112-3.3', 'package': 'SOT23-5', 'pads': [{'x': -11.618, 'y': -1.808, 'dx': 0.55, 'dy': 1.2}, {'x': -10.668, 'y': -1.808, 'dx': 0.55, 'dy': 1.2}, {'x': -9.718, 'y': -1.808, 'dx': 0.55, 'dy': 1.2}, {'x': -9.718, 'y': 0.792, 'dx': 0.55, 'dy': 1.2}, {'x': -11.618, 'y': 0.792, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'X1', 'value': 'JSTPH', 'package': 'JSTPH2', 'pads': [{'x': -15.605, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -13.605, 'y': 4.174, 'dx': 1.0, 'dy': 4.6}, {'x': -18.005, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}, {'x': -11.205, 'y': 9.374, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'U3', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': -7.998, 'y': 2.383, 'dx': 0.55, 'dy': 1.2}, {'x': -7.048, 'y': 2.383, 'dx': 0.55, 'dy': 1.2}, {'x': -6.098, 'y': 2.383, 'dx': 0.55, 'dy': 1.2}, {'x': -6.098, 'y': 4.983, 'dx': 0.55, 'dy': 1.2}, {'x': -7.998, 'y': 4.983, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'CHG', 'value': 'ORANGE', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -21.937, 'y': -5.842, 'dx': 1.2, 'dy': 1.2}, {'x': -24.037, 'y': -5.842, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R2', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -20.421, 'y': -7.175, 'dx': 1.075, 'dy': 1.0}, {'x': -18.721, 'y': -7.175, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C3', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': -9.652, 'y': 6.792, 'dx': 1.5, 'dy': 1.24}, {'x': -9.652, 'y': 4.892, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R8', 'value': '10K\\', 'package': '0603-NO', 'pads': [{'x': -7.835, 'y': 6.541, 'dx': 1.075, 'dy': 1.0}, {'x': -6.135, 'y': 6.541, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C2', 'value': '22pF', 'package': '0603-NO', 'pads': [{'x': -6.198, 'y': -7.213, 'dx': 1.0, 'dy': 1.075}, {'x': -6.198, 'y': -5.513, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C4', 'value': '22pF', 'package': '0603-NO', 'pads': [{'x': -3.023, 'y': -5.08, 'dx': 1.075, 'dy': 1.0}, {'x': -4.723, 'y': -5.08, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'X2', 'value': '32.768', 'package': 'XTAL3215', 'pads': [{'x': -4.794, 'y': -6.934, 'dx': 1.1, 'dy': 1.9}, {'x': -2.394, 'y': -6.934, 'dx': 1.1, 'dy': 1.9}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 8.715, 'y': 7.239, 'dx': 1.24, 'dy': 1.5}, {'x': 10.615, 'y': 7.239, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'LED1', 'value': 'WS2812B3535', 'package': 'LED3535', 'pads': [{'x': -8.04, 'y': -3.571, 'dx': 0.85, 'dy': 1.0}, {'x': -8.04, 'y': -7.071, 'dx': 0.85, 'dy': 1.0}, {'x': -9.79, 'y': -3.571, 'dx': 0.85, 'dy': 1.0}, {'x': -9.79, 'y': -7.071, 'dx': 0.85, 'dy': 1.0}]}, {'name': 'U1', 'value': '2MB Flash', 'package': 'USON8', 'pads': [{'x': 10.363, 'y': -4.197, 'dx': 0.275, 'dy': 0.5}, {'x': 10.863, 'y': -4.197, 'dx': 0.275, 'dy': 0.5}, {'x': 11.363, 'y': -4.197, 'dx': 0.275, 'dy': 0.5}, {'x': 11.863, 'y': -4.197, 'dx': 0.275, 'dy': 0.5}, {'x': 10.363, 'y': -1.797, 'dx': 0.275, 'dy': 0.5}, {'x': 10.863, 'y': -1.797, 'dx': 0.275, 'dy': 0.5}, {'x': 11.363, 'y': -1.797, 'dx': 0.275, 'dy': 0.5}, {'x': 11.863, 'y': -1.797, 'dx': 0.275, 'dy': 0.5}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 11.569, 'y': -6.782, 'dx': 1.075, 'dy': 1.0}, {'x': 9.869, 'y': -6.782, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C11', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -6.274, 'y': -4.215, 'dx': 1.0, 'dy': 1.075}, {'x': -6.274, 'y': -2.515, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C10', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 5.112, 'y': -6.167, 'dx': 1.075, 'dy': 1.0}, {'x': 3.412, 'y': -6.167, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -15.66, 'y': -7.175, 'dx': 1.075, 'dy': 1.0}, {'x': -17.36, 'y': -7.175, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D4', 'value': 'MBR120', 'package': 'SOD-123', 'pads': [{'x': -13.199, 'y': 0.889, 'dx': 1.4, 'dy': 1.4}, {'x': -16.899, 'y': 0.889, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'Q3', 'value': 'DMG341', 'package': 'SOT23-R', 'pads': [{'x': -16.002, 'y': -0.588, 'dx': 0.635, 'dy': 1.016}, {'x': -15.052, 'y': -2.588, 'dx': 0.635, 'dy': 1.016}, {'x': -16.952, 'y': -2.588, 'dx': 0.635, 'dy': 1.016}]}, {'name': 'R9', 'value': '100K', 'package': 'RESPACK_4X0603_NO', 'pads': [{'x': -3.58, 'y': 4.479, 'dx': 0.9, 'dy': 0.45}, {'x': -1.88, 'y': 4.479, 'dx': 0.9, 'dy': 0.45}, {'x': -3.58, 'y': 5.379, 'dx': 0.9, 'dy': 0.45}, {'x': -3.58, 'y': 6.179, 'dx': 0.9, 'dy': 0.45}, {'x': -3.58, 'y': 7.079, 'dx': 0.9, 'dy': 0.45}, {'x': -1.88, 'y': 7.079, 'dx': 0.9, 'dy': 0.45}, {'x': -1.88, 'y': 5.379, 'dx': 0.9, 'dy': 0.45}, {'x': -1.88, 'y': 6.179, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'R3', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -8.255, 'y': -1.358, 'dx': 1.0, 'dy': 1.075}, {'x': -8.255, 'y': 0.342, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C12', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -11.544, 'y': -4.078, 'dx': 1.0, 'dy': 1.075}, {'x': -11.544, 'y': -5.778, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -4.85, 'y': -3.365, 'dx': 1.075, 'dy': 1.0}, {'x': -3.15, 'y': -3.365, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'U$14', 'value': 'ATSAMD51J', 'package': 'PQFN64-1', 'pads': [{'x': 1.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 1.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 2.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 2.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 3.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 3.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 4.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 4.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 5.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 5.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 6.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 6.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 7.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 7.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 8.013, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 8.513, 'y': -4.831, 'dx': 0.22, 'dy': 0.7}, {'x': 9.213, 'y': -4.131, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -3.631, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -3.131, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -2.631, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -2.131, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -1.631, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -1.131, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -0.631, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': -0.131, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 0.369, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 0.869, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 1.369, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 1.869, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 2.369, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 2.869, 'dx': 0.7, 'dy': 0.22}, {'x': 9.213, 'y': 3.369, 'dx': 0.7, 'dy': 0.22}, {'x': 8.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 8.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 7.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 7.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 6.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 6.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 5.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 5.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 4.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 4.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 3.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 3.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 2.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 2.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 1.513, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 1.013, 'y': 4.069, 'dx': 0.22, 'dy': 0.7}, {'x': 0.313, 'y': 3.369, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 2.869, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 2.369, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 1.869, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 1.369, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 0.869, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': 0.369, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -0.131, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -0.631, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -1.131, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -1.631, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -2.131, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -2.631, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -3.131, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -3.631, 'dx': 0.7, 'dy': 0.22}, {'x': 0.313, 'y': -4.131, 'dx': 0.7, 'dy': 0.22}, {'x': 4.763, 'y': -0.381, 'dx': 4.7, 'dy': 4.7}]}, {'name': 'C13', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -6.604, 'y': 0.823, 'dx': 1.5, 'dy': 1.24}, {'x': -6.604, 'y': -1.077, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'L2', 'value': '10uH', 'package': 'INDUCTOR_1007', 'pads': [{'x': -4.318, 'y': 1.508, 'dx': 2.2, 'dy': 1.016}, {'x': -4.318, 'y': -0.746, 'dx': 2.2, 'dy': 1.016}]}, {'name': 'C15', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -2.325, 'y': 2.985, 'dx': 1.075, 'dy': 1.0}, {'x': -4.025, 'y': 2.985, 'dx': 1.075, 'dy': 1.0}]}], 'big': [{'name': 'X3', 'kind': 'usb', 'package': '4UCONN_20329_V2', 'value': 'microUSB', 'x': -22.855, 'y': -0.187, 'w': 6.0, 'h': 8.325, 'd': 2.6, 'bottom': False}, {'name': 'X1', 'kind': 'jstph', 'package': 'JSTPH2', 'value': 'JSTPH', 'x': -14.605, 'y': 7.124, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}], 'main': 'U$14'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U$14'}, anchored=['3V', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'AREF', 'BAT', 'D0', 'D1', 'D10', 'D11', 'D12', 'D13', 'D4', 'D5', 'D6', 'D9', 'EN', 'GND', 'MISO', 'MOSI', 'RST', 'SCK', 'SCL', 'SDA', 'USB'])
kit.export()
