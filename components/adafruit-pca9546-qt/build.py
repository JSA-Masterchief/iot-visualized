"""PCA9546 4-channel STEMMA QT I2C multiplexer (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-PCA9546-PCB/PCA9546 STEMMA QT.brd. Components are simplified boxes. Header pads are named from the Eagle net names because the silkscreen is drawn as shapes. This is the STEMMA QT version; Adafruit's repository also holds a plain breakout variant."""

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
g = {'width': 25.4, 'height': 20.32, 'holes': [{'x': 10.16, 'y': 7.62, 'drill': 2.032}, {'x': 10.16, 'y': -7.62, 'drill': 2.032}, {'x': -10.16, 'y': 7.747, 'drill': 2.5}, {'x': -10.16, 'y': -7.62, 'drill': 2.5}], 'headers': [{'horiz': False, 'out': 1, 'pins': [{'x': 10.16, 'y': -5.08, 'id': 'VIN', 'label': 'V+'}, {'x': 10.16, 'y': -2.54, 'id': 'GND', 'label': 'GND'}, {'x': 10.16, 'y': 0.0, 'id': 'SCL', 'label': 'SCL'}, {'x': 10.16, 'y': 2.54, 'id': 'SDA', 'label': 'SDA'}, {'x': 10.16, 'y': 5.08, 'id': 'RST', 'label': 'RST'}]}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 2.12, 'y': 3.429, 'dx': 1.075, 'dy': 1.0}, {'x': 0.42, 'y': 3.429, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.559, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}, {'x': -9.459, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -5.872, 'y': -1.336, 'dx': 1.2, 'dy': 0.55}, {'x': -5.872, 'y': -2.286, 'dx': 1.2, 'dy': 0.55}, {'x': -5.872, 'y': -3.236, 'dx': 1.2, 'dy': 0.55}, {'x': -3.272, 'y': -3.236, 'dx': 1.2, 'dy': 0.55}, {'x': -3.272, 'y': -1.336, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.08, 'y': 0.193, 'dx': 1.5, 'dy': 1.24}, {'x': -5.08, 'y': 2.093, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -6.12, 'y': 3.556, 'dx': 1.075, 'dy': 1.0}, {'x': -4.42, 'y': 3.556, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R7', 'value': '10K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': -1.436, 'y': 2.951, 'dx': 0.9, 'dy': 0.45}, {'x': -3.136, 'y': 2.951, 'dx': 0.9, 'dy': 0.45}, {'x': -1.436, 'y': 2.051, 'dx': 0.9, 'dy': 0.45}, {'x': -1.436, 'y': 1.251, 'dx': 0.9, 'dy': 0.45}, {'x': -1.436, 'y': 0.351, 'dx': 0.9, 'dy': 0.45}, {'x': -3.136, 'y': 0.351, 'dx': 0.9, 'dy': 0.45}, {'x': -3.136, 'y': 2.051, 'dx': 0.9, 'dy': 0.45}, {'x': -3.136, 'y': 1.251, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 2.297, 'y': 0.266, 'dx': 0.5, 'dy': 0.5}, {'x': 2.297, 'y': 1.016, 'dx': 0.5, 'dy': 0.4}, {'x': 2.297, 'y': 1.766, 'dx': 0.5, 'dy': 0.5}, {'x': 0.497, 'y': 1.766, 'dx': 0.5, 'dy': 0.5}, {'x': 0.497, 'y': 1.016, 'dx': 0.5, 'dy': 0.4}, {'x': 0.497, 'y': 0.266, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.519, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.419, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.419, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -11.43, 'y': -4.572, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 8.255, 'y': -9.017, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -11.926, 'y': 4.064, 'dx': 0.8, 'dy': 0.8}, {'x': -10.426, 'y': 4.064, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R8', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -7.532, 'y': 3.937, 'dx': 1.075, 'dy': 1.0}, {'x': -9.232, 'y': 3.937, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -4.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -3.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -5.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -2.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -6.61, 'y': -9.006, 'dx': 1.2, 'dy': 1.8}, {'x': -1.01, 'y': -9.006, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'CONN2', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 3.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 4.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 2.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 5.31, 'y': -5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 1.01, 'y': -9.006, 'dx': 1.2, 'dy': 1.8}, {'x': 6.61, 'y': -9.006, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'CONN9', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 4.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 3.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 5.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 2.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': 6.61, 'y': 9.006, 'dx': 1.2, 'dy': 1.8}, {'x': 1.01, 'y': 9.006, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'CONN10', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -3.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -4.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -2.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -5.31, 'y': 5.106, 'dx': 0.6, 'dy': 1.55}, {'x': -1.01, 'y': 9.006, 'dx': 1.2, 'dy': 1.8}, {'x': -6.61, 'y': 9.006, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'R1', 'value': '10K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': 0.85, 'y': -1.367, 'dx': 0.9, 'dy': 0.45}, {'x': -0.85, 'y': -1.367, 'dx': 0.9, 'dy': 0.45}, {'x': 0.85, 'y': -2.267, 'dx': 0.9, 'dy': 0.45}, {'x': 0.85, 'y': -3.067, 'dx': 0.9, 'dy': 0.45}, {'x': 0.85, 'y': -3.967, 'dx': 0.9, 'dy': 0.45}, {'x': -0.85, 'y': -3.967, 'dx': 0.9, 'dy': 0.45}, {'x': -0.85, 'y': -2.267, 'dx': 0.9, 'dy': 0.45}, {'x': -0.85, 'y': -3.067, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'U3', 'value': 'PCA9546 TSSOP', 'package': 'TSSOP16', 'pads': [{'x': 3.44, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 4.09, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 4.74, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 5.39, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 6.04, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 6.69, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 7.34, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 7.99, 'y': -2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 7.99, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 7.34, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 6.69, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 6.04, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 5.39, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 4.74, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 4.09, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}, {'x': 3.44, 'y': 2.918, 'dx': 0.305, 'dy': 0.991}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U3', 'regulator': 'U2'}, anchored=['GND', 'RST', 'SCL', 'SDA', 'VIN'])
kit.export()
