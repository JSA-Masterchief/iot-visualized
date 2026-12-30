"""I2C quad rotary encoder breakout with NeoPixels (Adafruit, seesaw). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-I2C-Quad-Rotary-Encoder-Breakout-PCB/Adafruit I2C Quad Rotary Encoder Breakout.brd. Components are simplified boxes. The board has two identical 6-pin headers; the second repeats the same nets and is drawn but not listed. The four encoder footprints are not drawn as pins."""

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
g = {'width': 76.2, 'height': 21.59, 'holes': [{'x': 19.05, 'y': 8.255, 'drill': 2.5}, {'x': -19.05, 'y': 8.255, 'drill': 2.5}, {'x': 19.05, 'y': -8.255, 'drill': 2.5}, {'x': -19.05, 'y': -8.255, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': 6.35, 'y': 8.89, 'id': 'VIN', 'label': 'VIN'}, {'x': 3.81, 'y': 8.89, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': 8.89, 'id': 'SCL', 'label': 'SCL'}, {'x': -1.27, 'y': 8.89, 'id': 'SDA', 'label': 'SDA'}, {'x': -3.81, 'y': 8.89, 'id': 'INT', 'label': 'INT'}, {'x': -6.35, 'y': 8.89, 'id': 'UPDI', 'label': 'UPDI'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': 6.35, 'y': -8.89, 'id': 'JP5_1', 'label': 'JP5-1'}, {'x': 3.81, 'y': -8.89, 'id': 'JP5_2', 'label': 'JP5-2'}, {'x': 1.27, 'y': -8.89, 'id': 'JP5_3', 'label': 'JP5-3'}, {'x': -1.27, 'y': -8.89, 'id': 'JP5_4', 'label': 'JP5-4'}, {'x': -3.81, 'y': -8.89, 'id': 'JP5_5', 'label': 'JP5-5'}, {'x': -6.35, 'y': -8.89, 'id': 'JP5_6', 'label': 'JP5-6'}]}], 'other_th': [(-20.955, -0.0), (-20.955, 2.54), (-20.955, -2.54), (-28.575, 6.35), (-28.575, -6.35), (-36.195, 2.54), (-36.195, -2.54), (-1.905, -0.0), (-1.905, 2.54), (-1.905, -2.54), (-9.525, 6.35), (-9.525, -6.35), (-17.145, 2.54), (-17.145, -2.54), (17.145, -0.0), (17.145, 2.54), (17.145, -2.54), (9.525, 6.35), (9.525, -6.35), (1.905, 2.54), (1.905, -2.54), (36.195, -0.0), (36.195, 2.54), (36.195, -2.54), (28.575, 6.35), (28.575, -6.35), (20.955, 2.54), (20.955, -2.54)], 'smd': [{'name': 'C1', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 23.812, 'y': -4.294, 'dx': 1.0, 'dy': 1.075}, {'x': 23.812, 'y': -5.994, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 33.843, 'y': 4.572, 'dx': 1.24, 'dy': 1.5}, {'x': 31.943, 'y': 4.572, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 5.776, 'y': 2.857, 'dx': 1.24, 'dy': 1.5}, {'x': 3.876, 'y': 2.857, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 5.612, 'y': -0.381, 'dx': 1.075, 'dy': 1.0}, {'x': 3.913, 'y': -0.381, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QTRA', 'package': 'JST_SH4_RA', 'pads': [{'x': -31.461, 'y': -0.627, 'dx': 1.55, 'dy': 0.6}, {'x': -31.461, 'y': 0.373, 'dx': 1.55, 'dy': 0.6}, {'x': -31.461, 'y': -1.627, 'dx': 1.55, 'dy': 0.6}, {'x': -31.461, 'y': 1.373, 'dx': 1.55, 'dy': 0.6}, {'x': -34.009, 'y': 2.673, 'dx': 1.8, 'dy': 1.2}, {'x': -34.009, 'y': -2.927, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QTRA', 'package': 'JST_SH4_RA', 'pads': [{'x': 31.334, 'y': 0.373, 'dx': 1.55, 'dy': 0.6}, {'x': 31.334, 'y': -0.627, 'dx': 1.55, 'dy': 0.6}, {'x': 31.334, 'y': 1.373, 'dx': 1.55, 'dy': 0.6}, {'x': 31.334, 'y': -1.627, 'dx': 1.55, 'dy': 0.6}, {'x': 33.882, 'y': -2.927, 'dx': 1.8, 'dy': 1.2}, {'x': 33.882, 'y': 2.673, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 25.527, 'y': 9.144, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -36.513, 'y': -6.032, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 35.611, 'y': -5.779, 'dx': 0.8, 'dy': 0.8}, {'x': 34.111, 'y': -5.779, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 35.839, 'y': -7.239, 'dx': 1.075, 'dy': 1.0}, {'x': 34.139, 'y': -7.239, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C5', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 5.612, 'y': 1.206, 'dx': 1.075, 'dy': 1.0}, {'x': 3.913, 'y': 1.206, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C6', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -13.271, 'y': 0.913, 'dx': 1.0, 'dy': 1.075}, {'x': -13.271, 'y': -0.786, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C7', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 12.192, 'y': -2.628, 'dx': 1.0, 'dy': 1.075}, {'x': 12.192, 'y': -0.928, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -8.675, 'y': -9.144, 'dx': 1.075, 'dy': 1.0}, {'x': -10.375, 'y': -9.144, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'A2', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': 1.905, 'y': 4.826, 'dx': 1.6, 'dy': 1.168}, {'x': 1.905, 'y': 6.35, 'dx': 1.6, 'dy': 1.168}, {'x': 1.905, 'y': 5.588, 'dx': 0.203, 'dy': 0.635}]}, {'name': 'A1', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -1.397, 'y': 4.826, 'dx': 1.6, 'dy': 1.168}, {'x': -1.397, 'y': 6.35, 'dx': 1.6, 'dy': 1.168}, {'x': -1.397, 'y': 5.588, 'dx': 0.203, 'dy': 0.635}]}, {'name': 'A0', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -4.699, 'y': 4.889, 'dx': 1.6, 'dy': 1.168}, {'x': -4.699, 'y': 6.414, 'dx': 1.6, 'dy': 1.168}, {'x': -4.699, 'y': 5.652, 'dx': 0.203, 'dy': 0.635}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 23.851, 'y': 3.937, 'dx': 1.075, 'dy': 1.0}, {'x': 25.552, 'y': 3.937, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'IC1', 'value': 'ATTINY8X7-MU', 'package': 'QFN24_4MM', 'pads': [{'x': -2.528, 'y': 0.53, 'dx': 0.28, 'dy': 0.8}, {'x': -2.881, 'y': 0.884, 'dx': 0.28, 'dy': 0.8}, {'x': -3.235, 'y': 1.237, 'dx': 0.28, 'dy': 0.8}, {'x': -3.589, 'y': 1.591, 'dx': 0.28, 'dy': 0.8}, {'x': -3.942, 'y': 1.945, 'dx': 0.28, 'dy': 0.8}, {'x': -4.296, 'y': 2.298, 'dx': 0.28, 'dy': 0.8}, {'x': -5.356, 'y': 2.298, 'dx': 0.28, 'dy': 0.8}, {'x': -5.71, 'y': 1.945, 'dx': 0.28, 'dy': 0.8}, {'x': -6.063, 'y': 1.591, 'dx': 0.28, 'dy': 0.8}, {'x': -6.417, 'y': 1.237, 'dx': 0.28, 'dy': 0.8}, {'x': -6.771, 'y': 0.884, 'dx': 0.28, 'dy': 0.8}, {'x': -7.124, 'y': 0.53, 'dx': 0.28, 'dy': 0.8}, {'x': -7.124, 'y': -0.53, 'dx': 0.28, 'dy': 0.8}, {'x': -6.771, 'y': -0.884, 'dx': 0.28, 'dy': 0.8}, {'x': -6.417, 'y': -1.237, 'dx': 0.28, 'dy': 0.8}, {'x': -6.063, 'y': -1.591, 'dx': 0.28, 'dy': 0.8}, {'x': -5.71, 'y': -1.945, 'dx': 0.28, 'dy': 0.8}, {'x': -5.356, 'y': -2.298, 'dx': 0.28, 'dy': 0.8}, {'x': -4.296, 'y': -2.298, 'dx': 0.28, 'dy': 0.8}, {'x': -3.942, 'y': -1.945, 'dx': 0.28, 'dy': 0.8}, {'x': -3.589, 'y': -1.591, 'dx': 0.28, 'dy': 0.8}, {'x': -3.235, 'y': -1.237, 'dx': 0.28, 'dy': 0.8}, {'x': -2.881, 'y': -0.884, 'dx': 0.28, 'dy': 0.8}, {'x': -2.528, 'y': -0.53, 'dx': 0.28, 'dy': 0.8}, {'x': -4.826, 'y': 0.0, 'dx': 1.778, 'dy': 1.778}]}, {'name': 'R3', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 32.385, 'y': -7.2, 'dx': 1.0, 'dy': 1.075}, {'x': 32.385, 'y': -5.5, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -24.003, 'y': -5.881, 'dx': 1.0, 'dy': 1.075}, {'x': -24.003, 'y': -7.581, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -15.482, 'y': -8.89, 'dx': 0.8, 'dy': 0.8}, {'x': -13.982, 'y': -8.89, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -15.455, 'y': -7.493, 'dx': 1.075, 'dy': 1.0}, {'x': -13.755, 'y': -7.493, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 4.826, 'y': 6.311, 'dx': 1.0, 'dy': 1.075}, {'x': 4.826, 'y': 4.611, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R8', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 0.254, 'y': 4.865, 'dx': 1.0, 'dy': 1.075}, {'x': 0.254, 'y': 6.565, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R9', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -3.048, 'y': 4.865, 'dx': 1.0, 'dy': 1.075}, {'x': -3.048, 'y': 6.565, 'dx': 1.0, 'dy': 1.075}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1'}, anchored=['GND', 'INT', 'SCL', 'SDA', 'UPDI', 'VIN'])
kit.export()
