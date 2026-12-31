"""Wiz5500 Ethernet co-processor breakout (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board-PCB/Adafruit-Wiz5500-Ethernet-Co-Processor-Breakout-Board.brd. Components are simplified boxes. Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes. The W5500 is a simplified box; the RJ45 jack is a through-hole part and is drawn as pads."""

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
g = {'width': 26.67, 'height': 42.037, 'holes': [{'x': 0.0, 'y': 11.113, 'drill': 3.2}, {'x': 0.0, 'y': 11.113, 'drill': 3.2}, {'x': -10.795, 'y': 18.351, 'drill': 2.5}, {'x': 10.795, 'y': 18.351, 'drill': 2.5}, {'x': -10.795, 'y': -1.334, 'drill': 2.5}, {'x': 10.795, 'y': -1.334, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -10.287, 'y': -18.479, 'id': 'VIN', 'label': 'VIN'}, {'x': -7.747, 'y': -18.479, 'id': '3V', 'label': '3V'}, {'x': -5.207, 'y': -18.479, 'id': 'GND', 'label': 'GND'}, {'x': -2.667, 'y': -18.479, 'id': 'SCK', 'label': 'SCK'}, {'x': -0.127, 'y': -18.479, 'id': 'MISO', 'label': 'MISO'}, {'x': 2.413, 'y': -18.479, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 4.953, 'y': -18.479, 'id': 'CS', 'label': 'CS'}, {'x': 7.493, 'y': -18.479, 'id': 'IRQ', 'label': 'IRQ'}, {'x': 10.033, 'y': -18.479, 'id': 'RST', 'label': 'RST'}]}], 'other_th': [(-6.325, 16.525), (-3.785, 18.045), (6.325, 18.044), (3.785, 16.524), (-7.875, 10.095), (7.875, 10.095), (-4.445, 4.255), (4.445, 6.795), (3.175, 4.255), (1.905, 6.795), (0.635, 4.255), (-0.635, 6.795), (-1.905, 4.255), (-3.175, 6.795)], 'smd': [{'name': 'U$1', 'value': 'W5500', 'package': 'LQFP48', 'pads': [{'x': 8.772, 'y': -10.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -10.314, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -9.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -9.314, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -8.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -8.314, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -7.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -7.314, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -6.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -6.314, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -5.814, 'dx': 1.1, 'dy': 0.285}, {'x': 8.772, 'y': -5.314, 'dx': 1.1, 'dy': 0.285}, {'x': 7.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 6.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 6.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 5.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 5.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 4.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 4.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 3.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 3.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 2.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 2.322, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 1.822, 'y': -3.864, 'dx': 0.285, 'dy': 1.1}, {'x': 0.372, 'y': -5.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -5.814, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -6.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -6.814, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -7.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -7.814, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -8.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -8.814, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -9.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -9.814, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -10.314, 'dx': 1.1, 'dy': 0.285}, {'x': 0.372, 'y': -10.814, 'dx': 1.1, 'dy': 0.285}, {'x': 1.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 2.322, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 2.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 3.322, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 3.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 4.322, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 4.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 5.322, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 5.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 6.322, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 6.822, 'y': -12.264, 'dx': 0.285, 'dy': 1.1}, {'x': 7.322, 'y': -12.264, 'dx': 0.28, 'dy': 1.1}]}, {'name': 'Y1', 'value': '25MHz 8pF', 'package': 'CRYSTAL_2X1.6', 'pads': [{'x': -2.802, 'y': -8.486, 'dx': 0.7, 'dy': 0.75}, {'x': -2.802, 'y': -7.135, 'dx': 0.7, 'dy': 0.75}, {'x': -3.802, 'y': -7.135, 'dx': 0.7, 'dy': 0.75}, {'x': -3.802, 'y': -8.486, 'dx': 0.7, 'dy': 0.75}]}, {'name': 'R1', 'value': '12.4K', 'package': '_0402NO', 'pads': [{'x': 10.414, 'y': -5.905, 'dx': 0.6, 'dy': 0.6}, {'x': 11.43, 'y': -5.905, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C1', 'value': '15pF', 'package': '_0402NO', 'pads': [{'x': -2.794, 'y': -9.588, 'dx': 0.6, 'dy': 0.6}, {'x': -3.81, 'y': -9.588, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C2', 'value': '15pF', 'package': '_0402NO', 'pads': [{'x': -4.128, 'y': -5.779, 'dx': 0.6, 'dy': 0.6}, {'x': -4.128, 'y': -4.763, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R2', 'value': '1M', 'package': '_0402NO', 'pads': [{'x': -1.524, 'y': -8.572, 'dx': 0.6, 'dy': 0.6}, {'x': -1.524, 'y': -7.556, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R3', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 8.7, 'y': -15.049, 'dx': 0.6, 'dy': 0.6}, {'x': 8.7, 'y': -14.034, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R5', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 7.175, 'y': -15.367, 'dx': 0.6, 'dy': 0.6}, {'x': 7.175, 'y': -14.351, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R6', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 5.778, 'y': -15.303, 'dx': 0.6, 'dy': 0.6}, {'x': 5.778, 'y': -14.288, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R7', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 4.255, 'y': -15.049, 'dx': 0.6, 'dy': 0.6}, {'x': 4.255, 'y': -14.034, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R8', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 10.008, 'y': -14.034, 'dx': 0.6, 'dy': 0.6}, {'x': 10.008, 'y': -15.049, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R4', 'value': '49.9', 'package': '_0402NO', 'pads': [{'x': 4.699, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': 4.699, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R9', 'value': '49.9', 'package': '_0402NO', 'pads': [{'x': 3.556, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': 3.556, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C3', 'value': '6.8nF', 'package': '_0402NO', 'pads': [{'x': -3.302, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': -3.302, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C4', 'value': '6.8nF', 'package': '_0402NO', 'pads': [{'x': -4.445, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': -4.445, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C5', 'value': '10nF', 'package': '_0402NO', 'pads': [{'x': -1.016, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': -1.016, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R10', 'value': '49.9', 'package': '_0402NO', 'pads': [{'x': -2.159, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': -2.159, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R11', 'value': '49.9', 'package': '_0402NO', 'pads': [{'x': 0.127, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': 0.127, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C6', 'value': '10nF', 'package': '_0402NO', 'pads': [{'x': 1.27, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': 1.27, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R12', 'value': '10', 'package': '_0402NO', 'pads': [{'x': 2.413, 'y': 1.334, 'dx': 0.6, 'dy': 0.6}, {'x': 2.413, 'y': 0.318, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C7', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 10.287, 'y': -4.572, 'dx': 0.6, 'dy': 0.6}, {'x': 11.303, 'y': -4.572, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C8', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 10.16, 'y': -7.429, 'dx': 0.6, 'dy': 0.6}, {'x': 11.176, 'y': -7.429, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C9', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 2.73, 'y': -1.842, 'dx': 0.6, 'dy': 0.6}, {'x': 2.73, 'y': -0.826, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C10', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 10.16, 'y': -8.763, 'dx': 0.6, 'dy': 0.6}, {'x': 11.176, 'y': -8.763, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C11', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 6.035, 'y': 0.826, 'dx': 1.24, 'dy': 1.5}, {'x': 7.935, 'y': 0.826, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -2.667, 'y': -15.557, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 12.255, 'y': 14.097, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C12', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 4.448, 'y': -1.079, 'dx': 1.24, 'dy': 1.5}, {'x': 6.348, 'y': -1.079, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C13', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 1.46, 'y': -1.842, 'dx': 0.6, 'dy': 0.6}, {'x': 1.46, 'y': -0.826, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C14', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.715, 'y': -11.178, 'dx': 1.5, 'dy': 1.24}, {'x': -5.715, 'y': -13.078, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C15', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 0.127, 'y': -13.779, 'dx': 0.6, 'dy': 0.6}, {'x': 1.143, 'y': -13.779, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'IC1', 'value': '74AHC1G125', 'package': 'SOT23-5L', 'pads': [{'x': -1.209, 'y': -11.209, 'dx': 0.55, 'dy': 1.2}, {'x': -2.159, 'y': -11.209, 'dx': 0.55, 'dy': 1.2}, {'x': -3.109, 'y': -11.209, 'dx': 0.55, 'dy': 1.2}, {'x': -3.109, 'y': -13.809, 'dx': 0.55, 'dy': 1.2}, {'x': -1.209, 'y': -13.809, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'FB1', 'value': 'ferrite', 'package': '0603-NO', 'pads': [{'x': -2.374, 'y': -2.096, 'dx': 1.075, 'dy': 1.0}, {'x': -0.674, 'y': -2.096, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'FB2', 'value': 'ferrite', 'package': '0603-NO', 'pads': [{'x': 10.668, 'y': -11.835, 'dx': 1.0, 'dy': 1.075}, {'x': 10.668, 'y': -10.136, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R13', 'value': '470', 'package': '_0402NO', 'pads': [{'x': -2.794, 'y': -4.128, 'dx': 0.6, 'dy': 0.6}, {'x': -2.794, 'y': -5.144, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R14', 'value': '470', 'package': '_0402NO', 'pads': [{'x': -1.461, 'y': -4.128, 'dx': 0.6, 'dy': 0.6}, {'x': -1.461, 'y': -5.144, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R15', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 2.921, 'y': -15.049, 'dx': 0.6, 'dy': 0.6}, {'x': 2.921, 'y': -14.034, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'U1', 'value': '74HC4050PWR', 'package': 'TSSOP16', 'pads': [{'x': -11.681, 'y': -4.773, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -5.423, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -6.073, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -6.723, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -7.373, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -8.023, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -8.673, 'dx': 0.991, 'dy': 0.305}, {'x': -11.681, 'y': -9.323, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -9.323, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -8.673, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -8.023, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -7.373, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -6.723, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -6.073, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -5.423, 'dx': 0.991, 'dy': 0.305}, {'x': -5.845, 'y': -4.773, 'dx': 0.991, 'dy': 0.305}]}, {'name': 'C16', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.967, 'y': -14.668, 'dx': 1.24, 'dy': 1.5}, {'x': -8.067, 'y': -14.668, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -10.571, 'y': -10.924, 'dx': 1.2, 'dy': 0.55}, {'x': -10.571, 'y': -11.874, 'dx': 1.2, 'dy': 0.55}, {'x': -10.571, 'y': -12.824, 'dx': 1.2, 'dy': 0.55}, {'x': -7.971, 'y': -12.825, 'dx': 1.2, 'dy': 0.55}, {'x': -7.971, 'y': -10.925, 'dx': 1.2, 'dy': 0.55}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U$1', 'regulator': 'U2'}, anchored=['3V', 'CS', 'GND', 'IRQ', 'MISO', 'MOSI', 'RST', 'SCK', 'VIN'])
kit.export()
