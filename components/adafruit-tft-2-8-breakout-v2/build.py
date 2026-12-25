"""2.8 in TFT touch breakout v2 (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 2.8 TFT Breakout v2.brd. Components are simplified boxes. Header pins are drawn fitted. The 20-pin header JP1 is labelled for the 8-bit side; the unlabelled header JP2 (SPI side) is drawn but not listed."""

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
g = {'width': 62.484, 'height': 81.28, 'holes': [{'x': -28.575, 'y': -38.1, 'drill': 3.0}, {'x': 28.575, 'y': -38.1, 'drill': 3.0}, {'x': -28.575, 'y': 38.1, 'drill': 3.0}, {'x': 28.575, 'y': 38.1, 'drill': 3.0}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': 24.13, 'y': 38.1, 'id': 'GND', 'label': 'GND'}, {'x': 21.59, 'y': 38.1, 'id': '3M5V', 'label': '3-5V'}, {'x': 19.05, 'y': 38.1, 'id': 'CS', 'label': 'CS'}, {'x': 16.51, 'y': 38.1, 'id': 'C_D', 'label': 'C/D'}, {'x': 13.97, 'y': 38.1, 'id': 'WR', 'label': 'WR'}, {'x': 11.43, 'y': 38.1, 'id': 'RD', 'label': 'RD'}, {'x': 8.89, 'y': 38.1, 'id': 'RST', 'label': 'RST'}, {'x': 6.35, 'y': 38.1, 'id': 'Backlite', 'label': 'Backlite'}, {'x': 3.81, 'y': 38.1, 'id': 'XP', 'label': 'X+'}, {'x': 1.27, 'y': 38.1, 'id': 'YP', 'label': 'Y+'}, {'x': -1.27, 'y': 38.1, 'id': 'XM', 'label': 'X-'}, {'x': -3.81, 'y': 38.1, 'id': 'YM', 'label': 'Y-'}, {'x': -6.35, 'y': 38.1, 'id': 'D0', 'label': 'D0'}, {'x': -8.89, 'y': 38.1, 'id': 'D1', 'label': 'D1'}, {'x': -11.43, 'y': 38.1, 'id': 'D2', 'label': 'D2'}, {'x': -13.97, 'y': 38.1, 'id': 'D3', 'label': 'D3'}, {'x': -16.51, 'y': 38.1, 'id': 'D4', 'label': 'D4'}, {'x': -19.05, 'y': 38.1, 'id': 'D5', 'label': 'D5'}, {'x': -21.59, 'y': 38.1, 'id': 'D6', 'label': 'D6'}, {'x': -24.13, 'y': 38.1, 'id': 'D7', 'label': 'D7'}]}], 'other_th': [(24.13, -38.1), (21.59, -38.1), (19.05, -38.1), (16.51, -38.1), (13.97, -38.1), (11.43, -38.1), (8.89, -38.1), (6.35, -38.1), (3.81, -38.1), (1.27, -38.1), (-1.27, -38.1), (-3.81, -38.1), (-6.35, -38.1), (-8.89, -38.1), (-11.43, -38.1), (-13.97, -38.1), (-16.51, -38.1), (-19.05, -38.1), (-21.59, -38.1), (-24.13, -38.1)], 'smd': [{'name': 'R1', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -13.716, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -13.716, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R2', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -11.684, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -11.684, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -9.652, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -9.652, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R4', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -7.62, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -7.62, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'Q1', 'value': 'MMBT2222', 'package': 'SOT23-BEC', 'pads': [{'x': -16.764, 'y': -3.386, 'dx': 1.0, 'dy': 1.4}, {'x': -17.714, 'y': -1.186, 'dx': 1.0, 'dy': 1.4}, {'x': -15.814, 'y': -1.186, 'dx': 1.0, 'dy': 1.4}]}, {'name': 'R5', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': -17.714, 'y': 1.524, 'dx': 1.3, 'dy': 1.5}, {'x': -15.814, 'y': 1.524, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'IC2', 'value': '74LVC245', 'package': 'SO20W', 'pads': [{'x': 5.969, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 4.699, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 3.429, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 2.159, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 0.889, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -0.381, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -1.651, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -2.921, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -2.921, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -1.651, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -0.381, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 0.889, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 2.159, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 3.429, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 4.699, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 5.969, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -4.191, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -5.461, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -4.191, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -5.461, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}]}, {'name': 'IC3', 'value': '74LVC245', 'package': 'SO20W', 'pads': [{'x': 20.955, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 19.685, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 18.415, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 17.145, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 15.875, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 14.605, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 13.335, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 12.065, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 12.065, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 13.335, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 14.605, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 15.875, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 17.145, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 18.415, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 19.685, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 20.955, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 10.795, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 9.525, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 10.795, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 9.525, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}]}, {'name': 'IC1', 'value': 'MIC5225-3.3', 'package': 'SOT23-5L', 'pads': [{'x': 18.608, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 19.558, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 20.508, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 20.508, 'y': 1.554, 'dx': 0.55, 'dy': 1.2}, {'x': 18.608, 'y': 1.554, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'U$9', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 23.622, 'y': -15.494, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$11', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -22.352, 'y': 28.448, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 18.608, 'y': 4.826, 'dx': 1.3, 'dy': 1.5}, {'x': 20.508, 'y': 4.826, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -5.334, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -5.334, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -17.846, 'y': 8.636, 'dx': 1.3, 'dy': 1.5}, {'x': -19.746, 'y': 8.636, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 22.286, 'y': -4.826, 'dx': 1.3, 'dy': 1.5}, {'x': 20.386, 'y': -4.826, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'X1', 'value': '', 'package': 'MICROSD', 'pads': [{'x': -21.922, 'y': 25.254, 'dx': 1.9, 'dy': 1.4}, {'x': -22.822, 'y': 12.054, 'dx': 1.9, 'dy': 1.4}, {'x': -8.822, 'y': 23.654, 'dx': 1.4, 'dy': 1.8}, {'x': -8.822, 'y': 17.654, 'dx': 1.4, 'dy': 1.8}, {'x': -19.022, 'y': 24.354, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 23.254, 'dx': 1.5, 'dy': 0.7}, {'x': -19.422, 'y': 22.154, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 21.054, 'dx': 1.5, 'dy': 0.7}, {'x': -19.422, 'y': 19.954, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 18.854, 'dx': 1.5, 'dy': 0.7}, {'x': -18.622, 'y': 17.754, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 16.654, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 21.656, 'y': -30.988, 'dx': 1.3, 'dy': 1.5}, {'x': 23.556, 'y': -30.988, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'IC4', 'value': 'APX803-SAG', 'package': 'SOT23', 'pads': [{'x': 5.588, 'y': 10.244, 'dx': 1.0, 'dy': 1.4}, {'x': 6.538, 'y': 8.044, 'dx': 1.0, 'dy': 1.4}, {'x': 4.638, 'y': 8.044, 'dx': 1.0, 'dy': 1.4}]}, {'name': 'R6', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 8.382, 'y': 8.956, 'dx': 1.5, 'dy': 1.3}, {'x': 8.382, 'y': 10.856, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R7', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': 7.559, 'y': 27.559, 'dx': 1.3, 'dy': 1.5}, {'x': 9.459, 'y': 27.559, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -21.336, 'y': -10.922, 'dx': 0.762, 'dy': 1.524}, {'x': -23.368, 'y': -10.922, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ2', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -21.336, 'y': -7.112, 'dx': 0.762, 'dy': 1.524}, {'x': -23.368, 'y': -7.112, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -23.368, 'y': -3.175, 'dx': 0.762, 'dy': 1.524}, {'x': -21.336, 'y': -3.175, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ4', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -23.368, 'y': 0.889, 'dx': 0.762, 'dy': 1.524}, {'x': -21.336, 'y': 0.889, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'R8', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -22.479, 'y': -28.382, 'dx': 1.5, 'dy': 1.3}, {'x': -22.479, 'y': -26.482, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R9', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -20.066, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}, {'x': -20.066, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R10', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -14.859, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}, {'x': -14.859, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R11', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -17.526, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}, {'x': -17.526, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R12', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 7.747, 'y': 24.445, 'dx': 1.5, 'dy': 1.3}, {'x': 7.747, 'y': 22.545, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'U$23', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -16.002, 'y': -7.874, 'dx': 1.0, 'dy': 1.0}]}], 'big': [{'name': 'U$10', 'kind': 'display', 'package': 'TFT_2.83IN_240X320_50PIN', 'value': 'DISP_LCD_1.28IN_240X320_50PIN', 'x': 0.0, 'y': -0.16, 'w': 50.2, 'h': 69.4, 'd': 3.5, 'bottom': True}, {'name': 'X1', 'kind': 'microsd', 'package': 'MICROSD', 'value': '', 'x': -15.782, 'y': 18.604, 'w': 15.0, 'h': 14.2, 'd': 1.85, 'bottom': False}], 'main': 'IC2'}
eagle_multi(g, colour=(0.002, 0.10, 0.46), parts_at={'panel_level': 'IC2', 'sd_socket': 'X1', 'reset': 'IC4'}, anchored=['3M5V', 'Backlite', 'CS', 'C_D', 'D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'GND', 'RD', 'RST', 'WR', 'XM', 'XP', 'YM', 'YP'])
# W9 colour
kit.export()
