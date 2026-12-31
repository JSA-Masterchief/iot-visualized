"""TPS65131 split power supply boost converter, +6~15V / -6~-15V (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-TPS65131-Split-Power-Supply-PCB/Adafruit TPS65131 Split Power Supply.brd. Components are simplified boxes. Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes."""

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
g = {'width': 19.05, 'height': 27.94, 'holes': [{'x': -6.985, 'y': 11.43, 'drill': 2.5}, {'x': 6.985, 'y': 11.43, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -7.62, 'y': -11.43, 'id': 'VPOS', 'label': 'V+'}, {'x': -5.08, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -11.43, 'id': 'VIN', 'label': 'VIN'}, {'x': 0.0, 'y': -11.43, 'id': 'GND_2', 'label': 'GND'}, {'x': 2.54, 'y': -11.43, 'id': 'EN', 'label': 'EN'}, {'x': 5.08, 'y': -11.43, 'id': 'GND_2_2', 'label': 'GND'}, {'x': 7.62, 'y': -11.43, 'id': 'VNEG', 'label': 'V-'}]}], 'other_th': [], 'smd': [{'name': 'C7', 'value': '4.7nF', 'package': '0603-NO', 'pads': [{'x': -3.873, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}, {'x': -3.873, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': 1.463, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}, {'x': 3.363, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -0.0, 'y': -2.247, 'dx': 1.0, 'dy': 1.075}, {'x': 0.0, 'y': -0.547, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C8', 'value': '220nF', 'package': '0603-NO', 'pads': [{'x': -2.477, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}, {'x': -2.477, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C10', 'value': '15pF', 'package': '0603-NO', 'pads': [{'x': 1.905, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}, {'x': 1.905, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C5', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': 7.935, 'y': -2.413, 'dx': 1.24, 'dy': 1.5}, {'x': 6.035, 'y': -2.413, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C50', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': 7.935, 'y': -4.318, 'dx': 1.24, 'dy': 1.5}, {'x': 6.035, 'y': -4.318, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D2', 'value': 'MBR120', 'package': 'SOD-123FL', 'pads': [{'x': 3.556, 'y': 5.32, 'dx': 1.22, 'dy': 0.91}, {'x': 3.556, 'y': 2.045, 'dx': 1.22, 'dy': 0.91}]}, {'name': 'L2', 'value': '4.7uH 2A / YSMC0420V-4R7M', 'package': 'INDUCTOR_4X4MM_NR401', 'pads': [{'x': 6.985, 'y': 3.559, 'dx': 3.7, 'dy': 1.2}, {'x': 6.985, 'y': 0.759, 'dx': 3.7, 'dy': 1.2}]}, {'name': 'R7', 'value': '100', 'package': '0603-NO', 'pads': [{'x': 3.263, 'y': -1.27, 'dx': 1.075, 'dy': 1.0}, {'x': 1.563, 'y': -1.27, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '59K', 'package': '0603-NO', 'pads': [{'x': -1.08, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}, {'x': -1.08, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '750K', 'package': '0603-NO', 'pads': [{'x': 0.508, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}, {'x': 0.508, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U1', 'value': 'TPS65131', 'package': 'QFN24_4MM', 'pads': [{'x': 1.3, 'y': 1.544, 'dx': 0.84, 'dy': 0.26}, {'x': 1.3, 'y': 2.044, 'dx': 0.84, 'dy': 0.26}, {'x': 1.3, 'y': 2.544, 'dx': 0.84, 'dy': 0.26}, {'x': 1.3, 'y': 3.044, 'dx': 0.84, 'dy': 0.26}, {'x': 1.3, 'y': 3.544, 'dx': 0.84, 'dy': 0.26}, {'x': 1.3, 'y': 4.044, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 4.044, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 3.544, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 3.044, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 2.544, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 2.044, 'dx': 0.84, 'dy': 0.26}, {'x': -2.57, 'y': 1.544, 'dx': 0.84, 'dy': 0.26}, {'x': -1.885, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': -1.385, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': -0.885, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': -0.385, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': 0.115, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': 0.615, 'y': 0.859, 'dx': 0.26, 'dy': 0.84}, {'x': 0.615, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': 0.115, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': -0.385, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': -0.885, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': -1.385, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': -1.885, 'y': 4.729, 'dx': 0.26, 'dy': 0.84}, {'x': -0.635, 'y': 2.794, 'dx': 2.1, 'dy': 2.1}]}, {'name': 'Q1', 'value': 'AO3401A', 'package': 'SOT23-WIDE', 'pads': [{'x': 3.683, 'y': -6.715, 'dx': 1.0, 'dy': 1.2}, {'x': 2.733, 'y': -4.715, 'dx': 1.0, 'dy': 1.2}, {'x': 4.633, 'y': -4.715, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'C1', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': -0.635, 'y': -4.384, 'dx': 1.5, 'dy': 1.24}, {'x': -0.635, 'y': -6.284, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'L1', 'value': '4.7uH 2A / YSMC0420V-4R7M', 'package': 'INDUCTOR_4X4MM_NR401', 'pads': [{'x': -3.81, 'y': -6.226, 'dx': 3.7, 'dy': 1.2}, {'x': -3.81, 'y': -3.426, 'dx': 3.7, 'dy': 1.2}]}, {'name': 'D1', 'value': 'MBR120', 'package': 'SOD-123FL', 'pads': [{'x': -5.448, 'y': -1.524, 'dx': 0.91, 'dy': 1.22}, {'x': -2.173, 'y': -1.524, 'dx': 0.91, 'dy': 1.22}]}, {'name': 'R1', 'value': '560K', 'package': '0603-NO', 'pads': [{'x': -4.572, 'y': 2.12, 'dx': 1.0, 'dy': 1.075}, {'x': -4.572, 'y': 0.42, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C9', 'value': '15pF', 'package': '0603-NO', 'pads': [{'x': -6.096, 'y': 0.42, 'dx': 1.0, 'dy': 1.075}, {'x': -6.096, 'y': 2.12, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': -7.62, 'y': 2.12, 'dx': 1.0, 'dy': 1.075}, {'x': -7.62, 'y': 0.42, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C4', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': -7.112, 'y': -3.109, 'dx': 1.5, 'dy': 1.24}, {'x': -7.112, 'y': -1.209, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C40', 'value': '22uF/16V', 'package': '0805-NO', 'pads': [{'x': -7.112, 'y': -6.919, 'dx': 1.5, 'dy': 1.24}, {'x': -7.112, 'y': -5.019, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C6', 'value': '10nF', 'package': '0603-NO', 'pads': [{'x': -5.803, 'y': 3.556, 'dx': 1.075, 'dy': 1.0}, {'x': -4.103, 'y': 3.556, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R5', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': -0.674, 'y': -8.509, 'dx': 1.075, 'dy': 1.0}, {'x': -2.374, 'y': -8.509, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'VR1', 'value': '100K', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'pads': [{'x': -6.287, 'y': 5.154, 'dx': 1.6, 'dy': 1.5}, {'x': -5.287, 'y': 8.404, 'dx': 1.2, 'dy': 1.2}, {'x': -7.287, 'y': 8.404, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'VR2', 'value': '100K', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'pads': [{'x': 5.281, 'y': 7.366, 'dx': 1.5, 'dy': 1.6}, {'x': 8.531, 'y': 6.366, 'dx': 1.2, 'dy': 1.2}, {'x': 8.531, 'y': 8.366, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R6', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': 3.302, 'y': 8.47, 'dx': 1.0, 'dy': 1.075}, {'x': 3.302, 'y': 6.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'FID1', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -6.35, 'y': -9.144, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'FID2', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 4.699, 'y': 13.208, 'dx': 0.5, 'dy': 0.5}]}], 'big': [{'name': 'VR1', 'kind': 'trimpot', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'value': '100K', 'x': -6.277, 'y': 6.692, 'w': 3.0, 'h': 3.423, 'd': 2.0, 'bottom': False}, {'name': 'VR2', 'kind': 'trimpot', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'value': '100K', 'x': 6.819, 'y': 7.356, 'w': 3.424, 'h': 3.0, 'd': 2.0, 'bottom': False}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'trim_pos': 'VR1', 'trim_neg': 'VR2'}, anchored=['EN', 'GND', 'GND_2', 'GND_2_2', 'VIN', 'VNEG', 'VPOS'])
kit.export()
