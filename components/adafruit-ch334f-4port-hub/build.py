"""CH334F mini 4-port USB hub breakout (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-CH334F-Breakout-PCB/Adafruit CH334F Mini 4-Port USB Hub Breakout.brd. Components are simplified boxes. Header pad labels are the guide's names with a port prefix; the pad order follows the Eagle nets. The hub's own USB host must power the board."""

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
g = {'width': 20.32, 'height': 30.48, 'holes': [{'x': 7.62, 'y': -12.7, 'drill': 2.5}, {'x': -7.62, 'y': -12.7, 'drill': 2.5}, {'x': 0.0, 'y': 11.303, 'drill': 0.65}, {'x': 0.0, 'y': 11.303, 'drill': 0.65}, {'x': -7.62, 'y': 12.7, 'drill': 2.5}, {'x': 7.62, 'y': 12.7, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 3.81, 'y': -12.7, 'id': 'H5V', 'label': 'H5V'}, {'x': 1.27, 'y': -12.7, 'id': 'HDP', 'label': 'HDP'}, {'x': -1.27, 'y': -12.7, 'id': 'HDM', 'label': 'HDM'}, {'x': -3.81, 'y': -12.7, 'id': 'HGND', 'label': 'HGND'}]}, {'horiz': False, 'out': -1, 'pins': [{'x': -7.62, 'y': 8.89, 'id': 'P1_5V', 'label': 'P1_5V'}, {'x': -7.62, 'y': 6.35, 'id': 'P1_DP', 'label': 'P1_DP'}, {'x': -7.62, 'y': 3.81, 'id': 'P1_DM', 'label': 'P1_DM'}, {'x': -7.62, 'y': 1.27, 'id': 'P1_GND', 'label': 'P1_GND'}]}, {'horiz': False, 'out': 1, 'pins': [{'x': 7.62, 'y': 8.89, 'id': 'P2_5V', 'label': 'P2_5V'}, {'x': 7.62, 'y': 6.35, 'id': 'P2_DP', 'label': 'P2_DP'}, {'x': 7.62, 'y': 3.81, 'id': 'P2_DM', 'label': 'P2_DM'}, {'x': 7.62, 'y': 1.27, 'id': 'P2_GND', 'label': 'P2_GND'}]}, {'horiz': False, 'out': -1, 'pins': [{'x': -7.62, 'y': -1.27, 'id': 'P3_5V', 'label': 'P3_5V'}, {'x': -7.62, 'y': -3.81, 'id': 'P3_DP', 'label': 'P3_DP'}, {'x': -7.62, 'y': -6.35, 'id': 'P3_DM', 'label': 'P3_DM'}, {'x': -7.62, 'y': -8.89, 'id': 'P3_GND', 'label': 'P3_GND'}]}, {'horiz': False, 'out': 1, 'pins': [{'x': 7.62, 'y': -1.27, 'id': 'P4_5V', 'label': 'P4_5V'}, {'x': 7.62, 'y': -3.81, 'id': 'P4_DP', 'label': 'P4_DP'}, {'x': 7.62, 'y': -6.35, 'id': 'P4_DM', 'label': 'P4_DM'}, {'x': 7.62, 'y': -8.89, 'id': 'P4_GND', 'label': 'P4_GND'}]}], 'other_th': [(4.32, 13.783), (-4.32, 13.783), (-4.32, 9.603), (4.32, 9.603)], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -5.271, 'y': -14.161, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'FID2', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 5.715, 'y': 14.542, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'Y1', 'value': '12MHz', 'package': 'CRYSTAL_2.5X2', 'pads': [{'x': 0.699, 'y': -5.832, 'dx': 0.9, 'dy': 0.75}, {'x': 2.349, 'y': -5.832, 'dx': 0.9, 'dy': 0.75}, {'x': 2.349, 'y': -4.582, 'dx': 0.9, 'dy': 0.75}, {'x': 0.699, 'y': -4.582, 'dx': 0.9, 'dy': 0.75}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 0.891, 'y': 4.382, 'dx': 1.24, 'dy': 1.5}, {'x': 2.792, 'y': 4.382, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '100uF', 'package': '_1206', 'pads': [{'x': 1.397, 'y': 6.921, 'dx': 1.4, 'dy': 1.8}, {'x': 3.937, 'y': 6.921, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'C4', 'value': '100uF', 'package': '_1206', 'pads': [{'x': -0.635, 'y': 6.921, 'dx': 1.4, 'dy': 1.8}, {'x': -3.175, 'y': 6.921, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'C5', 'value': '100uF', 'package': '_1206', 'pads': [{'x': -1.079, 'y': -7.938, 'dx': 1.4, 'dy': 1.8}, {'x': -3.619, 'y': -7.938, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'C6', 'value': '100uF', 'package': '_1206', 'pads': [{'x': 1.206, 'y': -7.938, 'dx': 1.4, 'dy': 1.8}, {'x': 3.746, 'y': -7.938, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'X1', 'value': 'USB C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': 3.2, 'y': 9.028, 'dx': 0.575, 'dy': 1.15}, {'x': 2.4, 'y': 9.028, 'dx': 0.575, 'dy': 1.15}, {'x': 1.75, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': 1.25, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': 0.75, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': 0.25, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': -0.25, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': -0.75, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': -1.25, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': -1.75, 'y': 9.028, 'dx': 0.275, 'dy': 1.15}, {'x': -2.4, 'y': 9.028, 'dx': 0.575, 'dy': 1.15}, {'x': -3.2, 'y': 9.028, 'dx': 0.575, 'dy': 1.15}]}, {'name': 'R1', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': 5.652, 'y': 10.058, 'dx': 1.0, 'dy': 1.075}, {'x': 5.652, 'y': 8.358, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -5.588, 'y': 9.994, 'dx': 1.0, 'dy': 1.075}, {'x': -5.588, 'y': 8.294, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': 3.771, 'y': -9.906, 'dx': 1.075, 'dy': 1.0}, {'x': 2.071, 'y': -9.906, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'ACTLED', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 0.75, 'y': -9.906, 'dx': 0.8, 'dy': 0.8}, {'x': -0.75, 'y': -9.906, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'X2', 'value': 'CH334F', 'package': 'QFN24_4MM', 'pads': [{'x': -0.488, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 0.012, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 0.512, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 1.012, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 1.512, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 2.012, 'y': -2.635, 'dx': 0.28, 'dy': 0.8}, {'x': 2.762, 'y': -1.885, 'dx': 0.8, 'dy': 0.28}, {'x': 2.762, 'y': -1.385, 'dx': 0.8, 'dy': 0.28}, {'x': 2.762, 'y': -0.885, 'dx': 0.8, 'dy': 0.28}, {'x': 2.762, 'y': -0.385, 'dx': 0.8, 'dy': 0.28}, {'x': 2.762, 'y': 0.115, 'dx': 0.8, 'dy': 0.28}, {'x': 2.762, 'y': 0.615, 'dx': 0.8, 'dy': 0.28}, {'x': 2.012, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': 1.512, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': 1.012, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': 0.512, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': 0.012, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': -0.488, 'y': 1.365, 'dx': 0.28, 'dy': 0.8}, {'x': -1.238, 'y': 0.615, 'dx': 0.8, 'dy': 0.28}, {'x': -1.238, 'y': 0.115, 'dx': 0.8, 'dy': 0.28}, {'x': -1.238, 'y': -0.385, 'dx': 0.8, 'dy': 0.28}, {'x': -1.238, 'y': -0.885, 'dx': 0.8, 'dy': 0.28}, {'x': -1.238, 'y': -1.385, 'dx': 0.8, 'dy': 0.28}, {'x': -1.238, 'y': -1.885, 'dx': 0.8, 'dy': 0.28}, {'x': 0.762, 'y': -0.635, 'dx': 1.778, 'dy': 1.778}]}, {'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -3.622, 'y': 1.143, 'dx': 1.24, 'dy': 1.5}, {'x': -5.522, 'y': 1.143, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C9', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -3.849, 'y': -1.016, 'dx': 1.075, 'dy': 1.0}, {'x': -5.549, 'y': -1.016, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'PTC2', 'value': '5V/2A', 'package': '0805-NO', 'pads': [{'x': -2.601, 'y': 4.445, 'dx': 1.24, 'dy': 1.5}, {'x': -0.701, 'y': 4.445, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'P4LED', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 4.445, 'y': -4.33, 'dx': 0.8, 'dy': 0.8}, {'x': 4.445, 'y': -5.83, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'P3LED', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -4.508, 'y': -4.33, 'dx': 0.8, 'dy': 0.8}, {'x': -4.508, 'y': -5.83, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R4', 'value': '4.7K', 'package': '0603-NO', 'pads': [{'x': -2.349, 'y': -4.103, 'dx': 1.0, 'dy': 1.075}, {'x': -2.349, 'y': -5.803, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'P2LED', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 4.445, 'y': 3.06, 'dx': 0.8, 'dy': 0.8}, {'x': 4.445, 'y': 4.56, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'P1LED', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -4.445, 'y': 3.06, 'dx': 0.8, 'dy': 0.8}, {'x': -4.445, 'y': 4.56, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R5', 'value': '4.7K', 'package': '0603-NO', 'pads': [{'x': -0.889, 'y': -4.103, 'dx': 1.0, 'dy': 1.075}, {'x': -0.889, 'y': -5.803, 'dx': 1.0, 'dy': 1.075}]}], 'big': [{'name': 'X1', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB C', 'x': 0.0, 'y': 12.706, 'w': 8.94, 'h': 7.355, 'd': 3.2, 'bottom': False}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'X2', 'usb': 'X1', 'xtal': 'Y1'}, anchored=['H5V', 'HDM', 'HDP', 'HGND', 'P1_5V', 'P1_DM', 'P1_DP', 'P1_GND', 'P2_5V', 'P2_DM', 'P2_DP', 'P2_GND', 'P3_5V', 'P3_DM', 'P3_DP', 'P3_GND', 'P4_5V', 'P4_DM', 'P4_DP', 'P4_GND'])
kit.export()
