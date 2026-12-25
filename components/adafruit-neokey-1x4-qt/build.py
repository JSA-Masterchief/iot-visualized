"""NeoKey 1x4 QT I2C (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit NeoKey 1x4 QT I2C.brd. Components are simplified boxes. Header pins are drawn fitted. The header pins for the STEMMA QT connectors and the through-hole header are drawn; only the labelled header pads are listed."""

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
g = {'width': 76.2, 'height': 21.59, 'holes': [{'x': -28.575, 'y': 0.0, 'drill': 3.9}, {'x': -28.575, 'y': 0.0, 'drill': 3.0635}, {'x': -28.575, 'y': 0.0, 'drill': 3.0635}, {'x': -28.575, 'y': 0.0, 'drill': 1.8135}, {'x': -28.575, 'y': 0.0, 'drill': 1.8135}, {'x': 19.05, 'y': 8.255, 'drill': 2.5}, {'x': -19.05, 'y': 8.255, 'drill': 2.5}, {'x': 19.05, 'y': -8.255, 'drill': 2.5}, {'x': -19.05, 'y': -8.255, 'drill': 2.5}, {'x': -9.525, 'y': 0.0, 'drill': 3.9}, {'x': -9.525, 'y': 0.0, 'drill': 3.0635}, {'x': -9.525, 'y': 0.0, 'drill': 3.0635}, {'x': -9.525, 'y': 0.0, 'drill': 1.8135}, {'x': -9.525, 'y': 0.0, 'drill': 1.8135}, {'x': 9.525, 'y': 0.0, 'drill': 3.9}, {'x': 9.525, 'y': 0.0, 'drill': 3.0635}, {'x': 9.525, 'y': 0.0, 'drill': 3.0635}, {'x': 9.525, 'y': 0.0, 'drill': 1.8135}, {'x': 9.525, 'y': 0.0, 'drill': 1.8135}, {'x': 28.575, 'y': 0.0, 'drill': 3.9}, {'x': 28.575, 'y': 0.0, 'drill': 3.0635}, {'x': 28.575, 'y': 0.0, 'drill': 3.0635}, {'x': 28.575, 'y': 0.0, 'drill': 1.8135}, {'x': 28.575, 'y': 0.0, 'drill': 1.8135}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': 6.35, 'y': 8.89, 'id': 'VIN', 'label': 'VIN'}, {'x': 3.81, 'y': 8.89, 'id': '3', 'label': '3'}, {'x': 1.27, 'y': 8.89, 'id': 'M', 'label': '-'}, {'x': -1.27, 'y': 8.89, 'id': 'C', 'label': 'C'}, {'x': -3.81, 'y': 8.89, 'id': 'D', 'label': 'D'}, {'x': -6.35, 'y': 8.89, 'id': 'INT', 'label': 'INT'}]}], 'other_th': [(6.35, -8.89), (3.81, -8.89), (1.27, -8.89), (-1.27, -8.89), (-3.81, -8.89), (-6.35, -8.89)], 'smd': [{'name': 'C1', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 25.718, 'y': -2.819, 'dx': 1.0, 'dy': 1.075}, {'x': 25.718, 'y': -1.119, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 21.91, 'y': -2.667, 'dx': 1.24, 'dy': 1.5}, {'x': 23.81, 'y': -2.667, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 18.29, 'y': -3.396, 'dx': 0.55, 'dy': 1.2}, {'x': 19.24, 'y': -3.396, 'dx': 0.55, 'dy': 1.2}, {'x': 20.19, 'y': -3.396, 'dx': 0.55, 'dy': 1.2}, {'x': 20.19, 'y': -0.795, 'dx': 0.55, 'dy': 1.2}, {'x': 18.29, 'y': -0.795, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 16.447, 'y': -1.463, 'dx': 1.5, 'dy': 1.24}, {'x': 16.447, 'y': -3.363, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 19.152, 'y': 0.635, 'dx': 1.075, 'dy': 1.0}, {'x': 20.852, 'y': 0.635, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -24.541, 'y': -5.881, 'dx': 0.45, 'dy': 0.9}, {'x': -24.541, 'y': -7.581, 'dx': 0.45, 'dy': 0.9}, {'x': -23.641, 'y': -5.881, 'dx': 0.45, 'dy': 0.9}, {'x': -22.841, 'y': -5.881, 'dx': 0.45, 'dy': 0.9}, {'x': -21.941, 'y': -5.881, 'dx': 0.45, 'dy': 0.9}, {'x': -21.941, 'y': -7.581, 'dx': 0.45, 'dy': 0.9}, {'x': -23.641, 'y': -7.581, 'dx': 0.45, 'dy': 0.9}, {'x': -22.841, 'y': -7.581, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': -22.214, 'y': -3.29, 'dx': 0.5, 'dy': 0.5}, {'x': -22.214, 'y': -2.54, 'dx': 0.5, 'dy': 0.4}, {'x': -22.214, 'y': -1.79, 'dx': 0.5, 'dy': 0.5}, {'x': -24.014, 'y': -1.79, 'dx': 0.5, 'dy': 0.5}, {'x': -24.014, 'y': -2.54, 'dx': 0.5, 'dy': 0.4}, {'x': -24.014, 'y': -3.29, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -33.046, 'y': -2.675, 'dx': 1.55, 'dy': 0.6}, {'x': -33.046, 'y': -3.675, 'dx': 1.55, 'dy': 0.6}, {'x': -33.046, 'y': -1.675, 'dx': 1.55, 'dy': 0.6}, {'x': -33.046, 'y': -4.675, 'dx': 1.55, 'dy': 0.6}, {'x': -36.946, 'y': -0.375, 'dx': 1.8, 'dy': 1.2}, {'x': -36.946, 'y': -5.975, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 33.046, 'y': -3.675, 'dx': 1.55, 'dy': 0.6}, {'x': 33.046, 'y': -2.675, 'dx': 1.55, 'dy': 0.6}, {'x': 33.046, 'y': -4.675, 'dx': 1.55, 'dy': 0.6}, {'x': 33.046, 'y': -1.675, 'dx': 1.55, 'dy': 0.6}, {'x': 36.946, 'y': -5.975, 'dx': 1.8, 'dy': 1.2}, {'x': 36.946, 'y': -0.375, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 33.274, 'y': 9.652, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -36.767, 'y': 1.46, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 35.509, 'y': 6.286, 'dx': 0.8, 'dy': 0.8}, {'x': 37.009, 'y': 6.286, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 35.409, 'y': 4.826, 'dx': 1.075, 'dy': 1.0}, {'x': 37.109, 'y': 4.826, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C5', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 11.405, 'y': -2.604, 'dx': 1.075, 'dy': 1.0}, {'x': 13.105, 'y': -2.604, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C6', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -13.78, 'y': -4.167, 'dx': 1.0, 'dy': 1.075}, {'x': -13.78, 'y': -5.866, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C7', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -31.496, 'y': -2.882, 'dx': 1.0, 'dy': 1.075}, {'x': -31.496, 'y': -1.182, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'IC2', 'value': 'ATSAMD09D14A-MU', 'package': 'QFN24_4MM', 'pads': [{'x': 3.397, 'y': -3.917, 'dx': 0.8, 'dy': 0.28}, {'x': 3.397, 'y': -3.417, 'dx': 0.8, 'dy': 0.28}, {'x': 3.397, 'y': -2.917, 'dx': 0.8, 'dy': 0.28}, {'x': 3.397, 'y': -2.417, 'dx': 0.8, 'dy': 0.28}, {'x': 3.397, 'y': -1.917, 'dx': 0.8, 'dy': 0.28}, {'x': 3.397, 'y': -1.417, 'dx': 0.8, 'dy': 0.28}, {'x': 2.647, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': 2.147, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': 1.647, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': 1.147, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': 0.647, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': 0.147, 'y': -0.667, 'dx': 0.28, 'dy': 0.8}, {'x': -0.603, 'y': -1.417, 'dx': 0.8, 'dy': 0.28}, {'x': -0.603, 'y': -1.917, 'dx': 0.8, 'dy': 0.28}, {'x': -0.603, 'y': -2.417, 'dx': 0.8, 'dy': 0.28}, {'x': -0.603, 'y': -2.917, 'dx': 0.8, 'dy': 0.28}, {'x': -0.603, 'y': -3.417, 'dx': 0.8, 'dy': 0.28}, {'x': -0.603, 'y': -3.917, 'dx': 0.8, 'dy': 0.28}, {'x': 0.147, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 0.647, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 1.147, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 1.647, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 2.147, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 2.647, 'y': -4.667, 'dx': 0.28, 'dy': 0.8}, {'x': 1.397, 'y': -2.667, 'dx': 1.778, 'dy': 1.778}]}, {'name': 'TP5', 'value': '', 'package': 'TESTPOINT_ROUND_1.5MM', 'pads': [{'x': -14.669, 'y': -2.35, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'TP6', 'value': '', 'package': 'TESTPOINT_ROUND_1.5MM', 'pads': [{'x': -17.018, 'y': -2.35, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -17.057, 'y': -4.064, 'dx': 1.075, 'dy': 1.0}, {'x': -18.757, 'y': -4.064, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'TP7', 'value': '', 'package': 'TESTPOINT_ROUND_1.5MM', 'pads': [{'x': -12.256, 'y': -2.35, 'dx': 1.5, 'dy': 1.5}]}, {'name': 'IC3', 'value': '74AHCT1G125DBV', 'package': 'SOT23-5', 'pads': [{'x': 22.291, 'y': -7.449, 'dx': 0.69, 'dy': 0.99}, {'x': 23.241, 'y': -7.449, 'dx': 0.69, 'dy': 0.99}, {'x': 24.191, 'y': -7.449, 'dx': 0.69, 'dy': 0.99}, {'x': 24.191, 'y': -4.859, 'dx': 0.69, 'dy': 0.99}, {'x': 22.291, 'y': -4.859, 'dx': 0.69, 'dy': 0.99}]}, {'name': 'SJ2', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 2.413, 'y': 0.635, 'dx': 1.524, 'dy': 0.762}, {'x': 2.413, 'y': 2.667, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 0.381, 'y': 0.635, 'dx': 1.524, 'dy': 0.762}, {'x': 0.381, 'y': 2.667, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'SJ4', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -3.492, 'y': -2.032, 'dx': 0.762, 'dy': 1.524}, {'x': -5.524, 'y': -2.032, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ5', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -3.366, 'y': -4.064, 'dx': 0.762, 'dy': 1.524}, {'x': -5.398, 'y': -4.064, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 19.025, 'y': -4.953, 'dx': 1.075, 'dy': 1.0}, {'x': 20.725, 'y': -4.953, 'dx': 1.075, 'dy': 1.0}]}], 'big': [], 'main': 'IC2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'seesaw': 'IC2', 'regulator': 'U2', 'level': 'IC3'}, anchored=['3', 'C', 'D', 'INT', 'M', 'VIN'])
# W9 review additions
kit.box("mx_switch", 14.0, 14.0, 11.6, -28.575, 0.0, 1.6, kit.mat("mx_housing", (0.85, 0.85, 0.82), 0, .5), 0.4)
kit.box("keycap", 18.0, 18.0, 7.0, -28.575, 0.0, 1.6 + 11.6, kit.mat("keycap_clear", (0.75, 0.78, 0.8), 0, .3, 0.8), 1.0)
kit.box("mx_switch", 14.0, 14.0, 11.6, -9.525, 0.0, 1.6, kit.mat("mx_housing", (0.85, 0.85, 0.82), 0, .5), 0.4)
kit.box("keycap", 18.0, 18.0, 7.0, -9.525, 0.0, 1.6 + 11.6, kit.mat("keycap_clear", (0.75, 0.78, 0.8), 0, .3, 0.8), 1.0)
kit.box("mx_switch", 14.0, 14.0, 11.6, 9.525, 0.0, 1.6, kit.mat("mx_housing", (0.85, 0.85, 0.82), 0, .5), 0.4)
kit.box("keycap", 18.0, 18.0, 7.0, 9.525, 0.0, 1.6 + 11.6, kit.mat("keycap_clear", (0.75, 0.78, 0.8), 0, .3, 0.8), 1.0)
kit.box("mx_switch", 14.0, 14.0, 11.6, 28.575, 0.0, 1.6, kit.mat("mx_housing", (0.85, 0.85, 0.82), 0, .5), 0.4)
kit.box("keycap", 18.0, 18.0, 7.0, 28.575, 0.0, 1.6 + 11.6, kit.mat("keycap_clear", (0.75, 0.78, 0.8), 0, .3, 0.8), 1.0)
kit.export()
