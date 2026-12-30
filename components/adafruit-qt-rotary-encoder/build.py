"""I2C STEMMA QT rotary encoder breakout with NeoPixel (Adafruit, seesaw). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-I2C-QT-Rotary-Encoder-PCB/Adafruit I2C QT Rotary Encoder.brd. Components are simplified boxes. The PEC11 encoder footprint's pads are not drawn as pins (the encoder is not included)."""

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
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 2.5}, {'x': 10.16, 'y': 10.16, 'drill': 2.5}, {'x': -10.16, 'y': -10.16, 'drill': 2.5}, {'x': 10.16, 'y': -10.16, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 6.35, 'y': -10.16, 'id': 'VIN', 'label': 'VIN'}, {'x': 3.81, 'y': -10.16, 'id': '3Vo', 'label': '3Vo'}, {'x': 1.27, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': -3.81, 'y': -10.16, 'id': 'SDA', 'label': 'SDA'}, {'x': -6.35, 'y': -10.16, 'id': 'INT', 'label': 'INT'}]}], 'other_th': [(5.388, 5.388), (3.592, 7.184), (7.184, 3.592), (-4.49, 4.49), (4.49, -4.49), (-7.184, -3.592), (-3.592, -7.184)], 'smd': [{'name': 'IC1', 'value': 'ATSAMD09D14A-MU', 'package': 'QFN24_4MM', 'pads': [{'x': 1.739, 'y': 2.283, 'dx': 0.28, 'dy': 0.8}, {'x': 1.386, 'y': 2.636, 'dx': 0.28, 'dy': 0.8}, {'x': 1.032, 'y': 2.99, 'dx': 0.28, 'dy': 0.8}, {'x': 0.679, 'y': 3.344, 'dx': 0.28, 'dy': 0.8}, {'x': 0.325, 'y': 3.697, 'dx': 0.28, 'dy': 0.8}, {'x': -0.028, 'y': 4.051, 'dx': 0.28, 'dy': 0.8}, {'x': -1.089, 'y': 4.051, 'dx': 0.28, 'dy': 0.8}, {'x': -1.443, 'y': 3.697, 'dx': 0.28, 'dy': 0.8}, {'x': -1.796, 'y': 3.344, 'dx': 0.28, 'dy': 0.8}, {'x': -2.15, 'y': 2.99, 'dx': 0.28, 'dy': 0.8}, {'x': -2.503, 'y': 2.636, 'dx': 0.28, 'dy': 0.8}, {'x': -2.857, 'y': 2.283, 'dx': 0.28, 'dy': 0.8}, {'x': -2.857, 'y': 1.222, 'dx': 0.28, 'dy': 0.8}, {'x': -2.503, 'y': 0.869, 'dx': 0.28, 'dy': 0.8}, {'x': -2.15, 'y': 0.515, 'dx': 0.28, 'dy': 0.8}, {'x': -1.796, 'y': 0.162, 'dx': 0.28, 'dy': 0.8}, {'x': -1.443, 'y': -0.192, 'dx': 0.28, 'dy': 0.8}, {'x': -1.089, 'y': -0.545, 'dx': 0.28, 'dy': 0.8}, {'x': -0.028, 'y': -0.545, 'dx': 0.28, 'dy': 0.8}, {'x': 0.325, 'y': -0.192, 'dx': 0.28, 'dy': 0.8}, {'x': 0.679, 'y': 0.162, 'dx': 0.28, 'dy': 0.8}, {'x': 1.032, 'y': 0.515, 'dx': 0.28, 'dy': 0.8}, {'x': 1.386, 'y': 0.869, 'dx': 0.28, 'dy': 0.8}, {'x': 1.739, 'y': 1.222, 'dx': 0.28, 'dy': 0.8}, {'x': -0.559, 'y': 1.753, 'dx': 1.778, 'dy': 1.778}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -0.164, 'y': -4.267, 'dx': 1.075, 'dy': 1.0}, {'x': 1.536, 'y': -4.267, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'SJ8', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 6.731, 'y': 9.144, 'dx': 1.524, 'dy': 0.762}, {'x': 6.731, 'y': 11.176, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'SJ9', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 4.445, 'y': 9.144, 'dx': 1.524, 'dy': 0.762}, {'x': 4.445, 'y': 11.176, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'TP1', 'value': 'TPTP15R', 'package': 'TP15R', 'pads': [{'x': -0.406, 'y': -2.489, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'TP2', 'value': 'TPTP15R', 'package': 'TP15R', 'pads': [{'x': 1.676, 'y': -2.489, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'TP3', 'value': 'TPTP15R', 'package': 'TP15R', 'pads': [{'x': -2.235, 'y': -1.778, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -4.826, 'y': -0.061, 'dx': 1.5, 'dy': 1.24}, {'x': -4.826, 'y': 1.839, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U1', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.21, 'y': -4.415, 'dx': 0.55, 'dy': 1.2}, {'x': -10.16, 'y': -4.415, 'dx': 0.55, 'dy': 1.2}, {'x': -11.11, 'y': -4.415, 'dx': 0.55, 'dy': 1.2}, {'x': -11.11, 'y': -7.015, 'dx': 0.55, 'dy': 1.2}, {'x': -9.21, 'y': -7.015, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.077, 'y': -6.477, 'dx': 1.24, 'dy': 1.5}, {'x': -0.823, 'y': -6.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.96, 'y': -4.318, 'dx': 1.075, 'dy': 1.0}, {'x': 4.66, 'y': -4.318, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 11.46, 'y': 4.865, 'dx': 0.45, 'dy': 0.9}, {'x': 11.46, 'y': 6.565, 'dx': 0.45, 'dy': 0.9}, {'x': 10.56, 'y': 4.865, 'dx': 0.45, 'dy': 0.9}, {'x': 9.76, 'y': 4.865, 'dx': 0.45, 'dy': 0.9}, {'x': 8.86, 'y': 4.865, 'dx': 0.45, 'dy': 0.9}, {'x': 8.86, 'y': 6.565, 'dx': 0.45, 'dy': 0.9}, {'x': 10.56, 'y': 6.565, 'dx': 0.45, 'dy': 0.9}, {'x': 9.76, 'y': 6.565, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 3.799, 'y': 0.242, 'dx': 0.5, 'dy': 0.5}, {'x': 3.799, 'y': -0.508, 'dx': 0.5, 'dy': 0.4}, {'x': 3.799, 'y': -1.258, 'dx': 0.5, 'dy': 0.5}, {'x': 5.599, 'y': -1.258, 'dx': 0.5, 'dy': 0.5}, {'x': 5.599, 'y': -0.508, 'dx': 0.5, 'dy': 0.4}, {'x': 5.599, 'y': 0.242, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 6.731, 'y': -5.524, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -0.254, 'y': 7.404, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 9.918, 'y': -4.191, 'dx': 0.8, 'dy': 0.8}, {'x': 11.418, 'y': -4.191, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 9.691, 'y': -6.477, 'dx': 1.075, 'dy': 1.0}, {'x': 11.391, 'y': -6.477, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -6.604, 'y': 9.144, 'dx': 1.524, 'dy': 0.762}, {'x': -6.604, 'y': 11.176, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'D2', 'value': 'red', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -10.045, 'y': 4.064, 'dx': 0.8, 'dy': 0.8}, {'x': -11.545, 'y': 4.064, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -9.945, 'y': 6.223, 'dx': 1.075, 'dy': 1.0}, {'x': -11.645, 'y': 6.223, 'dx': 1.075, 'dy': 1.0}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1', 'regulator': 'U1'}, anchored=['3Vo', 'GND', 'INT', 'SCL', 'SDA', 'VIN'])
kit.export()
