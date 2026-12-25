"""MPR121 12-key touch sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the chip and connector positions come from Adafruit's Eagle file Adafruit MPR121Q QT.brd in Adafruit-MPR121-PCB. Chips are simplified boxes. Header pins are drawn fitted. The guide's text does not name the electrode pins: the electrode numbers 0 to 11 come from the board file."""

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
g = {'width': 33.02, 'height': 19.177, 'holes': [{'x': -13.97, 'y': -6.922, 'drill': 2.5}, {'x': 13.97, 'y': -6.922, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -7.62, 'y': -6.922, 'id': 'VIN', 'label': 'VIN'}, {'x': -5.08, 'y': -6.922, 'id': '3Vo', 'label': '3Vo'}, {'x': -2.54, 'y': -6.922, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -6.922, 'id': 'SCL', 'label': 'SCL'}, {'x': 2.54, 'y': -6.922, 'id': 'SDA', 'label': 'SDA'}, {'x': 5.08, 'y': -6.922, 'id': 'INT', 'label': 'INT'}, {'x': 7.62, 'y': -6.922, 'id': 'ADDR', 'label': 'ADDR'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -15.24, 'y': 8.319, 'id': 'E11', 'label': '11'}, {'x': -12.7, 'y': 8.319, 'id': 'E10', 'label': '10'}, {'x': -10.16, 'y': 8.319, 'id': 'E9', 'label': '9'}, {'x': -7.62, 'y': 8.319, 'id': 'E8', 'label': '8'}, {'x': -5.08, 'y': 8.319, 'id': 'E7', 'label': '7'}, {'x': -2.54, 'y': 8.319, 'id': 'E6', 'label': '6'}, {'x': 0.0, 'y': 8.319, 'id': 'E5', 'label': '5'}, {'x': 2.54, 'y': 8.319, 'id': 'E4', 'label': '4'}, {'x': 5.08, 'y': 8.319, 'id': 'E3', 'label': '3'}, {'x': 7.62, 'y': 8.319, 'id': 'E2', 'label': '2'}, {'x': 10.16, 'y': 8.319, 'id': 'E1', 'label': '1'}, {'x': 12.7, 'y': 8.319, 'id': 'E0', 'label': '0'}, {'x': 15.24, 'y': 8.319, 'id': 'GND_2', 'label': 'GND'}]}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MPR121', 'package': 'QFN20_3MM_NOTHERMAL', 'pads': [{'x': 1.4, 'y': -0.064, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': 0.336, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': 0.736, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': -0.464, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': -0.864, 'dx': 0.7, 'dy': 0.2}, {'x': 0.0, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -0.4, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -0.8, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': 0.4, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': 0.8, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -1.4, 'y': -0.064, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': 0.336, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': 0.736, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': -0.464, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': -0.864, 'dx': 0.7, 'dy': 0.2}, {'x': -0.0, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': -0.4, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': -0.8, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': 0.4, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': 0.8, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.769, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}, {'x': 4.469, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R5', 'value': '75K', 'package': '0603-NO', 'pads': [{'x': 4.596, 'y': -0.826, 'dx': 1.075, 'dy': 1.0}, {'x': 2.896, 'y': -0.826, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 4.469, 'y': -4.255, 'dx': 1.075, 'dy': 1.0}, {'x': 2.769, 'y': -4.255, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 6.096, 'y': -3.989, 'dx': 0.8, 'dy': 0.8}, {'x': 6.096, 'y': -2.489, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R7', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 6.096, 'y': -1.168, 'dx': 1.0, 'dy': 1.075}, {'x': 6.096, 'y': 0.532, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -8.829, 'y': -4.382, 'dx': 1.24, 'dy': 1.5}, {'x': -10.729, 'y': -4.382, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.174, 'y': -0.638, 'dx': 1.2, 'dy': 0.55}, {'x': -9.174, 'y': -1.588, 'dx': 1.2, 'dy': 0.55}, {'x': -9.174, 'y': -2.538, 'dx': 1.2, 'dy': 0.55}, {'x': -6.574, 'y': -2.538, 'dx': 1.2, 'dy': 0.55}, {'x': -6.574, 'y': -0.638, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.686, 'y': 0.952, 'dx': 1.24, 'dy': 1.5}, {'x': -9.586, 'y': 0.952, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -3.214, 'y': -1.461, 'dx': 1.075, 'dy': 1.0}, {'x': -4.914, 'y': -1.461, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R8', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 9.486, 'y': 1.871, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 1.871, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': 0.971, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': 0.171, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': -0.729, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': -0.729, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 0.971, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 0.171, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 9.536, 'y': -4.624, 'dx': 0.5, 'dy': 0.5}, {'x': 9.536, 'y': -3.874, 'dx': 0.5, 'dy': 0.4}, {'x': 9.536, 'y': -3.124, 'dx': 0.5, 'dy': 0.5}, {'x': 7.736, 'y': -3.124, 'dx': 0.5, 'dy': 0.5}, {'x': 7.736, 'y': -3.874, 'dx': 0.5, 'dy': 0.4}, {'x': 7.736, 'y': -4.624, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 11.329, 'y': -1.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': -0.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': -2.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': 0.928, 'dx': 1.55, 'dy': 0.6}, {'x': 15.229, 'y': -3.372, 'dx': 1.8, 'dy': 1.2}, {'x': 15.229, 'y': 2.228, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -11.329, 'y': -0.072, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': -1.072, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': 0.928, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': -2.072, 'dx': 1.55, 'dy': 0.6}, {'x': -15.229, 'y': 2.228, 'dx': 1.8, 'dy': 1.2}, {'x': -15.229, 'y': -3.371, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.668, 'y': -7.811, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 13.843, 'y': 3.746, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -15.736, 'y': 3.492, 'dx': 0.8, 'dy': 0.8}, {'x': -14.236, 'y': 3.492, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R9', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -9.183, 'y': 2.476, 'dx': 1.075, 'dy': 1.0}, {'x': -10.883, 'y': 2.476, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -2.135, 'y': -4.001, 'dx': 1.075, 'dy': 1.0}, {'x': -3.835, 'y': -4.001, 'dx': 1.075, 'dy': 1.0}]}], 'big': [], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'reg': 'U2', 'qt': 'CONN3'}, anchored=['3Vo', 'ADDR', 'E0', 'E1', 'E10', 'E11', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9', 'GND', 'GND_2', 'INT', 'SCL', 'SDA', 'VIN'])
kit.export()
