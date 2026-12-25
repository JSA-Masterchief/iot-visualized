"""2.7 in Tri-Color eInk display breakout. Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 2.7in Tri-Color eInk Display.brd. Components are simplified boxes. Header pins are drawn fitted. The 2.7 in guide says the pinouts are identical to the 2.13 in breakout. The product page variant (with SRAM) is the one modelled here."""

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
g = {'width': 72.4, 'height': 56.388, 'holes': [{'x': 33.66, 'y': -25.654, 'drill': 2.5}, {'x': -33.65, 'y': -25.654, 'drill': 2.5}, {'x': 33.66, 'y': 25.654, 'drill': 2.5}, {'x': -33.65, 'y': 25.654, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 15.245, 'y': -25.654, 'id': 'VIN', 'label': 'VIN'}, {'x': 12.705, 'y': -25.654, 'id': '3V3', 'label': '3V3'}, {'x': 10.165, 'y': -25.654, 'id': 'GND', 'label': 'GND'}, {'x': 7.625, 'y': -25.654, 'id': 'SCK', 'label': 'SCK'}, {'x': 5.085, 'y': -25.654, 'id': 'MISO', 'label': 'MISO'}, {'x': 2.545, 'y': -25.654, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 0.005, 'y': -25.654, 'id': 'ECS', 'label': 'ECS'}, {'x': -2.535, 'y': -25.654, 'id': 'D_C', 'label': 'D/C'}, {'x': -5.075, 'y': -25.654, 'id': 'SRCS', 'label': 'SRCS'}, {'x': -7.615, 'y': -25.654, 'id': 'SDCS', 'label': 'SDCS'}, {'x': -10.155, 'y': -25.654, 'id': 'RST', 'label': 'RST'}, {'x': -12.695, 'y': -25.654, 'id': 'BUSY', 'label': 'BUSY'}, {'x': -15.235, 'y': -25.654, 'id': 'ENA', 'label': 'ENA'}]}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -31.793, 'y': 14.471, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -21.854, 'y': -8.176, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C15', 'value': '10uF/10V+', 'package': '0805-NO', 'pads': [{'x': 3.684, 'y': 3.153, 'dx': 1.5, 'dy': 1.24}, {'x': 3.684, 'y': 5.053, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C16', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 14.383, 'y': 4.028, 'dx': 1.24, 'dy': 1.5}, {'x': 16.283, 'y': 4.028, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 7.863, 'y': -4.2, 'dx': 1.2, 'dy': 0.55}, {'x': 7.863, 'y': -3.25, 'dx': 1.2, 'dy': 0.55}, {'x': 7.863, 'y': -2.3, 'dx': 1.2, 'dy': 0.55}, {'x': 5.263, 'y': -2.3, 'dx': 1.2, 'dy': 0.55}, {'x': 5.263, 'y': -4.2, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C20', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 9.928, 'y': -4.327, 'dx': 1.5, 'dy': 1.24}, {'x': 9.928, 'y': -2.427, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C21', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 3.317, 'y': -4.2, 'dx': 1.5, 'dy': 1.24}, {'x': 3.317, 'y': -2.3, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U4', 'value': '23K256-I/SN', 'package': 'SOIC8_150MIL', 'pads': [{'x': -3.598, 'y': -5.609, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -5.609, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -6.879, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -4.339, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -3.069, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -6.879, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -4.339, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -3.069, 'dx': 2.2, 'dy': 0.6}]}, {'name': 'C1', 'value': '1uF', 'package': '0805_10MGAP', 'pads': [{'x': -11.35, 'y': -5.701, 'dx': 1.5, 'dy': 1.2}, {'x': -11.35, 'y': -7.801, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'X1', 'value': 'MICROSD', 'package': 'MICROSD', 'pads': [{'x': -32.576, 'y': 9.418, 'dx': 1.9, 'dy': 1.4}, {'x': -33.476, 'y': -3.782, 'dx': 1.9, 'dy': 1.4}, {'x': -19.476, 'y': 7.818, 'dx': 1.4, 'dy': 1.8}, {'x': -19.476, 'y': 1.818, 'dx': 1.4, 'dy': 1.8}, {'x': -29.676, 'y': 8.518, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 7.418, 'dx': 1.5, 'dy': 0.7}, {'x': -30.076, 'y': 6.318, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 5.218, 'dx': 1.5, 'dy': 0.7}, {'x': -30.076, 'y': 4.118, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 3.018, 'dx': 1.5, 'dy': 0.7}, {'x': -29.276, 'y': 1.918, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 0.818, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 24.897, 'y': 9.525, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R2', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -6.98, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -6.98, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R3', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -4.44, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -4.44, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -9.652, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -9.652, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C22', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -13.462, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -13.462, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C23', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -15.367, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -15.367, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C24', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -17.272, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -17.272, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 11.623, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}, {'x': 9.723, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 2.103, 'y': 7.112, 'dx': 1.24, 'dy': 1.5}, {'x': 4.003, 'y': 7.112, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D2', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 3.362, 'y': 11.176, 'dx': 1.4, 'dy': 1.4}, {'x': 7.062, 'y': 11.176, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'D1', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 5.284, 'y': 9.144, 'dx': 1.4, 'dy': 1.4}, {'x': 1.584, 'y': 9.144, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'C5', 'value': '4.7uF/25V', 'package': '0805-NO', 'pads': [{'x': 8.956, 'y': 9.144, 'dx': 1.24, 'dy': 1.5}, {'x': 7.056, 'y': 9.144, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D3', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 10.8, 'y': 5.389, 'dx': 1.4, 'dy': 1.4}, {'x': 10.8, 'y': 9.089, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'L1', 'value': '10uH', 'package': 'INDUCTOR_4X4MM_NR401', 'pads': [{'x': 8.644, 'y': 5.842, 'dx': 1.2, 'dy': 3.7}, {'x': 5.844, 'y': 5.842, 'dx': 1.2, 'dy': 3.7}]}, {'name': 'R4', 'value': '0.47ohm', 'package': '0805_10MGAP', 'pads': [{'x': 16.769, 'y': 6.57, 'dx': 1.5, 'dy': 1.2}, {'x': 16.769, 'y': 8.67, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'Q5', 'value': 'IRLML0100', 'package': 'SOT23-3', 'pads': [{'x': 14.467, 'y': 8.575, 'dx': 0.9, 'dy': 0.8}, {'x': 14.467, 'y': 10.475, 'dx': 0.9, 'dy': 0.8}, {'x': 12.367, 'y': 9.525, 'dx': 0.9, 'dy': 0.8}]}, {'name': 'IC1', 'value': '74HCT245DW', 'package': 'SO20W', 'pads': [{'x': -11.12, 'y': 10.668, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 9.398, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 8.128, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 6.858, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 5.588, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 4.318, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 3.048, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 3.048, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 4.318, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 5.588, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 6.858, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 8.128, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 9.398, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 10.668, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': -0.762, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': -0.762, 'dx': 2.032, 'dy': 0.66}]}, {'name': 'R5', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': 0.64, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': 0.64, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R6', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -9.52, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -9.52, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R1', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -14.6, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -14.6, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C6', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 12.517, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}, {'x': 14.417, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -11.557, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -11.557, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R7', 'value': 'DNP', 'package': '0805_10MGAP', 'pads': [{'x': 18.801, 'y': 6.57, 'dx': 1.5, 'dy': 1.2}, {'x': 18.801, 'y': 8.67, 'dx': 1.5, 'dy': 1.2}]}], 'big': [{'name': 'X1', 'kind': 'microsd', 'package': 'MICROSD', 'value': 'MICROSD', 'x': -26.436, 'y': 2.768, 'w': 15.0, 'h': 14.2, 'd': 1.85, 'bottom': False}, {'name': 'EINK1', 'kind': 'display', 'package': 'EINK_270IN', 'value': 'EINK_EPD0231EINK_270IN', 'x': 0.555, 'y': -0.072, 'w': 70.835, 'h': 45.2, 'd': 1.2, 'bottom': True}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'ram': 'U4', 'sd_socket': 'X1', 'regulator': 'U2', 'buffer': 'IC1'}, anchored=['3V3', 'BUSY', 'D_C', 'ECS', 'ENA', 'GND', 'MISO', 'MOSI', 'RST', 'SCK', 'SDCS', 'SRCS', 'VIN'])
kit.export()
