"""High Voltage UPDI Friend USB serial programmer (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-High-Voltage-UPDI-Friend-PCB/Adafruit High Voltage UPDI Friend.brd. Components are simplified boxes. Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes. No Uno wiring: this board talks to a computer over USB."""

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
g = {'width': 17.78, 'height': 27.94, 'holes': [{'x': 6.858, 'y': 11.938, 'drill': 2.2}, {'x': -6.858, 'y': 11.938, 'drill': 2.2}, {'x': 0.0, 'y': 9.779, 'drill': 0.65}, {'x': 0.0, 'y': 9.779, 'drill': 0.65}, {'x': 6.477, 'y': -2.54, 'drill': 0.9}, {'x': 6.477, 'y': -2.54, 'drill': 0.9}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 0.254, 'y': -11.43, 'id': 'UPDI', 'label': 'UPDI'}, {'x': 2.794, 'y': -11.43, 'id': 'PWR', 'label': 'PWR'}, {'x': 5.334, 'y': -11.43, 'id': 'GND', 'label': 'GND'}]}], 'other_th': [(4.32, 12.259), (-4.32, 12.259), (-4.32, 8.079), (4.32, 8.079)], 'smd': [{'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -2.987, 'y': 5.652, 'dx': 1.24, 'dy': 1.5}, {'x': -4.887, 'y': 5.652, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 5.969, 'y': 3.749, 'dx': 1.5, 'dy': 1.24}, {'x': 5.969, 'y': 5.649, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -7.874, 'y': 8.89, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 7.43, 'y': -9.525, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -1.524, 'y': -0.711, 'dx': 0.8, 'dy': 0.8}, {'x': -1.524, 'y': -2.211, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 7.556, 'y': 8.179, 'dx': 0.8, 'dy': 0.8}, {'x': 7.556, 'y': 6.679, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R1', 'value': '470', 'package': '0603-NO', 'pads': [{'x': -0.381, 'y': -2.438, 'dx': 1.0, 'dy': 1.075}, {'x': -0.381, 'y': -0.738, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 7.683, 'y': 5.422, 'dx': 1.0, 'dy': 1.075}, {'x': 7.683, 'y': 3.722, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.452, 'y': 5.905, 'dx': 1.075, 'dy': 1.0}, {'x': 4.152, 'y': 5.905, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -5.715, 'y': 7.532, 'dx': 1.0, 'dy': 1.075}, {'x': -5.715, 'y': 9.232, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': 5.715, 'y': 7.024, 'dx': 1.0, 'dy': 1.075}, {'x': 5.715, 'y': 8.724, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 3.492, 'y': -0.039, 'dx': 1.0, 'dy': 1.075}, {'x': 3.492, 'y': -1.739, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'X2', 'value': 'USB TYPE C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': 3.2, 'y': 7.504, 'dx': 0.575, 'dy': 1.15}, {'x': 2.4, 'y': 7.504, 'dx': 0.575, 'dy': 1.15}, {'x': 1.75, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': 1.25, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': 0.75, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': 0.25, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': -0.25, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': -0.75, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': -1.25, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': -1.75, 'y': 7.504, 'dx': 0.275, 'dy': 1.15}, {'x': -2.4, 'y': 7.504, 'dx': 0.575, 'dy': 1.15}, {'x': -3.2, 'y': 7.504, 'dx': 0.575, 'dy': 1.15}]}, {'name': 'U1', 'value': 'CH340E', 'package': 'MSOP10', 'pads': [{'x': 1.063, 'y': 5.288, 'dx': 0.25, 'dy': 1.0}, {'x': 0.563, 'y': 5.288, 'dx': 0.25, 'dy': 1.0}, {'x': 0.063, 'y': 5.288, 'dx': 0.25, 'dy': 1.0}, {'x': -0.437, 'y': 5.288, 'dx': 0.25, 'dy': 1.0}, {'x': -0.937, 'y': 5.288, 'dx': 0.25, 'dy': 1.0}, {'x': -0.937, 'y': 1.062, 'dx': 0.25, 'dy': 1.0}, {'x': -0.437, 'y': 1.062, 'dx': 0.25, 'dy': 1.0}, {'x': 0.063, 'y': 1.062, 'dx': 0.25, 'dy': 1.0}, {'x': 0.563, 'y': 1.062, 'dx': 0.25, 'dy': 1.0}, {'x': 1.063, 'y': 1.062, 'dx': 0.25, 'dy': 1.0}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 4.189, 'y': 4.221, 'dx': 0.55, 'dy': 1.2}, {'x': 3.239, 'y': 4.221, 'dx': 0.55, 'dy': 1.2}, {'x': 2.289, 'y': 4.221, 'dx': 0.55, 'dy': 1.2}, {'x': 2.288, 'y': 1.621, 'dx': 0.55, 'dy': 1.2}, {'x': 4.189, 'y': 1.621, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'L1', 'value': 'MPL2520S100MWT', 'package': 'INDUCTOR_1007', 'pads': [{'x': -6.779, 'y': -0.381, 'dx': 1.016, 'dy': 2.2}, {'x': -4.525, 'y': -0.381, 'dx': 1.016, 'dy': 2.2}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -4.638, 'y': -2.794, 'dx': 1.24, 'dy': 1.5}, {'x': -6.538, 'y': -2.794, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R6', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': -6.755, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}, {'x': -5.056, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R7', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -2.159, 'y': 2.261, 'dx': 1.0, 'dy': 1.075}, {'x': -2.159, 'y': 3.961, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U3', 'value': 'MT3608', 'package': 'SOT23-6', 'pads': [{'x': -3.526, 'y': 1.907, 'dx': 1.2, 'dy': 0.55}, {'x': -3.526, 'y': 2.857, 'dx': 1.2, 'dy': 0.55}, {'x': -3.526, 'y': 3.807, 'dx': 1.2, 'dy': 0.55}, {'x': -6.126, 'y': 3.808, 'dx': 1.2, 'dy': 0.55}, {'x': -6.126, 'y': 2.857, 'dx': 1.2, 'dy': 0.55}, {'x': -6.126, 'y': 1.908, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'D3', 'value': '1N5819', 'package': 'SOD-323', 'pads': [{'x': -2.858, 'y': -1.905, 'dx': 0.8, 'dy': 1.35}, {'x': -2.858, 'y': 0.635, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'C7', 'value': '22pF', 'package': '0603-NO', 'pads': [{'x': -5.056, 'y': -5.969, 'dx': 1.075, 'dy': 1.0}, {'x': -6.755, 'y': -5.969, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'X1', 'value': 'JST 3SH', 'package': 'JST_SH3', 'pads': [{'x': -5.08, 'y': -8.154, 'dx': 0.6, 'dy': 1.55}, {'x': -4.08, 'y': -8.154, 'dx': 0.6, 'dy': 1.55}, {'x': -6.08, 'y': -8.154, 'dx': 0.6, 'dy': 1.55}, {'x': -7.38, 'y': -12.054, 'dx': 1.2, 'dy': 1.8}, {'x': -2.78, 'y': -12.054, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'SW1', 'value': 'MSS12C02LS', 'package': 'SPDT_SMT_SSSS811101', 'pads': [{'x': 8.085, 'y': -6.19, 'dx': 0.8, 'dy': 1.0}, {'x': 5.885, 'y': -6.19, 'dx': 0.8, 'dy': 1.0}, {'x': 5.885, 'y': 1.11, 'dx': 0.8, 'dy': 1.0}, {'x': 8.085, 'y': 1.11, 'dx': 0.8, 'dy': 1.0}, {'x': 5.235, 'y': -0.29, 'dx': 1.5, 'dy': 0.7}, {'x': 5.235, 'y': -1.79, 'dx': 1.5, 'dy': 0.7}, {'x': 5.235, 'y': -4.79, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'C6', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 3.746, 'y': -3.278, 'dx': 1.0, 'dy': 1.075}, {'x': 3.746, 'y': -4.978, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'X3', 'value': 'COS4561', 'package': 'SOT23-6', 'pads': [{'x': -0.602, 'y': -3.686, 'dx': 1.2, 'dy': 0.55}, {'x': -0.602, 'y': -4.636, 'dx': 1.2, 'dy': 0.55}, {'x': -0.602, 'y': -5.585, 'dx': 1.2, 'dy': 0.55}, {'x': 1.998, 'y': -5.586, 'dx': 1.2, 'dy': 0.55}, {'x': 1.998, 'y': -4.636, 'dx': 1.2, 'dy': 0.55}, {'x': 1.998, 'y': -3.686, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -2.008, 'y': -5.969, 'dx': 1.075, 'dy': 1.0}, {'x': -3.708, 'y': -5.969, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C8', 'value': '0.01uF', 'package': '0603-NO', 'pads': [{'x': -3.708, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}, {'x': -2.008, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R8', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 1.079, 'y': -0.674, 'dx': 1.0, 'dy': 1.075}, {'x': 1.079, 'y': -2.374, 'dx': 1.0, 'dy': 1.075}]}], 'big': [{'name': 'X2', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USB TYPE C', 'x': 0.0, 'y': 11.181, 'w': 8.94, 'h': 7.355, 'd': 3.2, 'bottom': False}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'usb': 'X2', 'serial': 'U1', 'boost': 'U3', 'reg': 'U2', 'switch': 'SW1'}, anchored=['GND', 'PWR', 'UPDI'])
kit.export()
