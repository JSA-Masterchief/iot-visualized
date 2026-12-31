"""8-channel I2C solenoid driver (Adafruit, STEMMA QT). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-I2C-to-8-Channel-Solenoid-Driver-PCB/Adafruit I2C to 8 Channel Solenoid Driver.brd. Components are simplified boxes. Header pads are named from the Eagle net names and the guide because the silkscreen is drawn as shapes. Terminal pads: the guide numbers the outputs 0-7 and marks the + pads; only OUT0-OUT7 and one + pad are listed."""

import math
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
g = {'width': 50.8, 'height': 27.94, 'holes': [{'x': -22.86, 'y': 1.27, 'drill': 2.5}, {'x': 22.86, 'y': 1.27, 'drill': 2.5}, {'x': -22.86, 'y': -11.43, 'drill': 2.5}, {'x': 22.86, 'y': -11.43, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -19.05, 'y': -11.43, 'id': 'Vcc', 'label': 'Vcc'}, {'x': -16.51, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -13.97, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': -11.43, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': 11.43, 'y': -11.43, 'id': 'INT', 'label': 'INT'}, {'x': 13.97, 'y': -11.43, 'id': 'A2', 'label': 'A2'}, {'x': 16.51, 'y': -11.43, 'id': 'A1', 'label': 'A1'}, {'x': 19.05, 'y': -11.43, 'id': 'A0', 'label': 'A0'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -11.43, 'id': 'B0', 'label': 'B0'}, {'x': -6.35, 'y': -11.43, 'id': 'B1', 'label': 'B1'}, {'x': -3.81, 'y': -11.43, 'id': 'B2', 'label': 'B2'}, {'x': -1.27, 'y': -11.43, 'id': 'B3', 'label': 'B3'}, {'x': 1.27, 'y': -11.43, 'id': 'B4', 'label': 'B4'}, {'x': 3.81, 'y': -11.43, 'id': 'B5', 'label': 'B5'}, {'x': 6.35, 'y': -11.43, 'id': 'B6', 'label': 'B6'}, {'x': 8.89, 'y': -11.43, 'id': 'B7', 'label': 'B7'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': 23.114, 'y': 9.525, 'id': 'OUT0', 'label': '0'}, {'x': 20.574, 'y': 9.525, 'id': 'VPLUS', 'label': '+'}, {'x': 18.034, 'y': 9.525, 'id': 'OUT1', 'label': '1'}, {'x': 15.494, 'y': 9.525, 'id': 'JP2_4', 'label': 'JP2-4'}, {'x': 12.954, 'y': 9.525, 'id': 'OUT2', 'label': '2'}, {'x': 10.414, 'y': 9.525, 'id': 'JP2_6', 'label': 'JP2-6'}, {'x': 7.874, 'y': 9.525, 'id': 'OUT3', 'label': '3'}, {'x': 5.334, 'y': 9.525, 'id': 'JP2_8', 'label': 'JP2-8'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -5.461, 'y': 9.525, 'id': 'OUT4', 'label': '4'}, {'x': -8.001, 'y': 9.525, 'id': 'JP8_2', 'label': 'JP8-2'}, {'x': -10.541, 'y': 9.525, 'id': 'OUT5', 'label': '5'}, {'x': -13.081, 'y': 9.525, 'id': 'JP8_4', 'label': 'JP8-4'}, {'x': -15.621, 'y': 9.525, 'id': 'OUT6', 'label': '6'}, {'x': -18.161, 'y': 9.525, 'id': 'JP8_6', 'label': 'JP8-6'}, {'x': -20.701, 'y': 9.525, 'id': 'OUT7', 'label': '7'}, {'x': -23.241, 'y': 9.525, 'id': 'JP8_8', 'label': 'JP8-8'}]}], 'other_th': [(-8.89, -8.89), (-6.35, -8.89), (-3.81, -8.89), (-1.27, -8.89), (1.27, -8.89), (3.81, -8.89), (6.35, -8.89), (8.89, -8.89), (-1.8, 9.144), (1.7, 9.144)], 'smd': [{'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 6.096, 'y': -4.316, 'dx': 1.5, 'dy': 1.24}, {'x': 6.096, 'y': -2.416, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -17.97, 'y': -5.337, 'dx': 1.5, 'dy': 1.24}, {'x': -17.97, 'y': -7.237, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 8.636, 'y': -5.549, 'dx': 1.0, 'dy': 1.075}, {'x': 8.636, 'y': -3.849, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '10K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': 18.376, 'y': -4.288, 'dx': 0.9, 'dy': 0.45}, {'x': 16.676, 'y': -4.288, 'dx': 0.9, 'dy': 0.45}, {'x': 18.376, 'y': -5.188, 'dx': 0.9, 'dy': 0.45}, {'x': 18.376, 'y': -5.988, 'dx': 0.9, 'dy': 0.45}, {'x': 18.376, 'y': -6.888, 'dx': 0.9, 'dy': 0.45}, {'x': 16.676, 'y': -6.888, 'dx': 0.9, 'dy': 0.45}, {'x': 16.676, 'y': -5.188, 'dx': 0.9, 'dy': 0.45}, {'x': 16.676, 'y': -5.988, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 20.219, 'y': -5.58, 'dx': 1.55, 'dy': 0.6}, {'x': 20.219, 'y': -4.58, 'dx': 1.55, 'dy': 0.6}, {'x': 20.219, 'y': -6.58, 'dx': 1.55, 'dy': 0.6}, {'x': 20.219, 'y': -3.58, 'dx': 1.55, 'dy': 0.6}, {'x': 24.119, 'y': -7.88, 'dx': 1.8, 'dy': 1.2}, {'x': 24.119, 'y': -2.28, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -20.219, 'y': -4.58, 'dx': 1.55, 'dy': 0.6}, {'x': -20.219, 'y': -5.58, 'dx': 1.55, 'dy': 0.6}, {'x': -20.219, 'y': -3.58, 'dx': 1.55, 'dy': 0.6}, {'x': -20.219, 'y': -6.58, 'dx': 1.55, 'dy': 0.6}, {'x': -24.119, 'y': -2.28, 'dx': 1.8, 'dy': 1.2}, {'x': -24.119, 'y': -7.88, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -0.127, 'y': 7.175, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 19.558, 'y': -8.573, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -21.578, 'y': -1.461, 'dx': 0.8, 'dy': 0.8}, {'x': -20.078, 'y': -1.461, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'IC1', 'value': 'MCP23017ML', 'package': 'QFN28-ML_6X6MM', 'pads': [{'x': 2.7, 'y': -5.125, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -4.475, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -3.825, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -3.175, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -2.525, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -1.875, 'dx': 0.85, 'dy': 0.4}, {'x': 2.7, 'y': -1.225, 'dx': 0.85, 'dy': 0.4}, {'x': 1.95, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': 1.3, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': 0.65, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': 0.0, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': -0.65, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': -1.3, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': -1.95, 'y': -0.475, 'dx': 0.4, 'dy': 0.85}, {'x': -2.7, 'y': -1.225, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -1.875, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -2.525, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -3.175, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -3.825, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -4.475, 'dx': 0.85, 'dy': 0.4}, {'x': -2.7, 'y': -5.125, 'dx': 0.85, 'dy': 0.4}, {'x': -1.95, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': -1.3, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': -0.65, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': -0.0, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': 0.65, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': 1.3, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': 1.95, 'y': -5.875, 'dx': 0.4, 'dy': 0.85}, {'x': 0.0, 'y': -3.175, 'dx': 3.7, 'dy': 3.7}]}, {'name': 'R1', 'value': '10K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': 14.508, 'y': -6.311, 'dx': 0.45, 'dy': 0.9}, {'x': 14.508, 'y': -4.611, 'dx': 0.45, 'dy': 0.9}, {'x': 13.608, 'y': -6.311, 'dx': 0.45, 'dy': 0.9}, {'x': 12.808, 'y': -6.311, 'dx': 0.45, 'dy': 0.9}, {'x': 11.908, 'y': -6.311, 'dx': 0.45, 'dy': 0.9}, {'x': 11.908, 'y': -4.611, 'dx': 0.45, 'dy': 0.9}, {'x': 13.608, 'y': -4.611, 'dx': 0.45, 'dy': 0.9}, {'x': 12.808, 'y': -4.611, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'Q1', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': 7.112, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': 8.062, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': 6.162, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 9.613, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': 7.913, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D3', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 4.953, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': 7.493, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q2', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': 10.922, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': 11.872, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': 9.972, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 12.915, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': 11.215, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D2', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 9.144, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': 11.684, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q3', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': 14.732, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': 15.682, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': 13.782, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 16.09, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': 14.39, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D4', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 13.335, 'y': 2.794, 'dx': 1.35, 'dy': 0.8}, {'x': 15.875, 'y': 2.794, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q4', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': 18.542, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': 19.492, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': 17.592, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 19.265, 'y': -2.286, 'dx': 1.075, 'dy': 1.0}, {'x': 17.565, 'y': -2.286, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D5', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 17.463, 'y': 2.794, 'dx': 1.35, 'dy': 0.8}, {'x': 20.003, 'y': 2.794, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q5', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': -17.907, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': -16.957, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': -18.857, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R8', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -17.057, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': -18.757, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D6', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': -20.193, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': -17.653, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q6', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': -13.589, 'y': 1.127, 'dx': 1.0, 'dy': 1.2}, {'x': -12.639, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}, {'x': -14.539, 'y': -0.873, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R9', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -12.294, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': -13.994, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D7', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': -15.748, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': -13.208, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q7', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': -9.906, 'y': 1.0, 'dx': 1.0, 'dy': 1.2}, {'x': -8.956, 'y': -1.0, 'dx': 1.0, 'dy': 1.2}, {'x': -10.856, 'y': -1.0, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R10', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -9.056, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}, {'x': -10.756, 'y': -2.413, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D8', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': -11.303, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': -8.763, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'Q8', 'value': 'AO3406', 'package': 'SOT23-WIDE', 'pads': [{'x': -6.096, 'y': 0.873, 'dx': 1.0, 'dy': 1.2}, {'x': -5.146, 'y': -1.127, 'dx': 1.0, 'dy': 1.2}, {'x': -7.046, 'y': -1.127, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R11', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -5.309, 'y': -2.604, 'dx': 1.075, 'dy': 1.0}, {'x': -7.009, 'y': -2.604, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D9', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': -7.112, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}, {'x': -4.572, 'y': 2.667, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'C4', 'value': '22uF/35V', 'package': 'PANASONIC_C', 'pads': [{'x': -11.158, 'y': -5.715, 'dx': 2.6, 'dy': 1.4}, {'x': -15.258, 'y': -5.715, 'dx': 2.6, 'dy': 1.4}]}, {'name': 'D10', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 22.594, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': 21.094, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 20.281, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}, {'x': 18.581, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D11', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 17.514, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': 16.014, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R12', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 15.074, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}, {'x': 13.374, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D12', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 12.434, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': 10.934, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R13', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 10.756, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}, {'x': 9.056, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D13', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 7.481, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': 5.981, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R14', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 6.565, 'y': 4.064, 'dx': 1.075, 'dy': 1.0}, {'x': 4.865, 'y': 4.064, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D14', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -5.981, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': -7.481, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R15', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -4.611, 'y': 4.191, 'dx': 1.075, 'dy': 1.0}, {'x': -6.311, 'y': 4.191, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D15', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -11.061, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': -12.561, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R16', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -8.929, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}, {'x': -10.629, 'y': 4.318, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D16', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -16.141, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': -17.641, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R17', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -13.755, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}, {'x': -15.455, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D17', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -21.221, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}, {'x': -22.721, 'y': 5.588, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R18', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -18.581, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}, {'x': -20.281, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}]}], 'big': [{'name': 'X1', 'kind': 'term', 'package': 'TERMBLOCK_1X2-3.5MM', 'value': '2p 3.5mm Terminal', 'x': -0.1, 'y': 9.244, 'w': 7.0, 'h': 7.0, 'd': 8.5, 'bottom': False}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1', 'fet0': 'Q1'}, anchored=['A0', 'A1', 'A2', 'B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'GND', 'INT', 'OUT0', 'OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'SCL', 'SDA', 'VPLUS', 'Vcc'])
kit.export()
