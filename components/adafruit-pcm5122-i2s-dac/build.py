"""PCM5122 I2S DAC, hardware, I2C or SPI (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-PCM5122-I2S-DAC-PCB/Adafruit PCM5122 I2S DAC.brd. Components are simplified boxes. Header pads are named from the Eagle net names and the guide because the silkscreen is drawn as shapes. The TRRS jack is on the back and is not modelled; no Uno wiring because the Uno has no I2S."""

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
g = {'width': 35.56, 'height': 22.924, 'holes': [{'x': -15.24, 'y': -8.922, 'drill': 2.5}, {'x': 15.24, 'y': -8.922, 'drill': 2.5}, {'x': -15.24, 'y': 8.922, 'drill': 2.5}, {'x': 15.24, 'y': 8.922, 'drill': 2.5}, {'x': 11.049, 'y': -0.032, 'drill': 1.4}, {'x': 11.049, 'y': -0.032, 'drill': 1.4}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -11.43, 'y': -8.922, 'id': 'VIN', 'label': 'VIN'}, {'x': -8.89, 'y': -8.922, 'id': 'GND', 'label': 'GND'}, {'x': -6.35, 'y': -8.922, 'id': 'WSEL', 'label': 'WSEL'}, {'x': -3.81, 'y': -8.922, 'id': 'DIN', 'label': 'DIN'}, {'x': -1.27, 'y': -8.922, 'id': 'BCK', 'label': 'BCK'}, {'x': 1.27, 'y': -8.922, 'id': 'MCK', 'label': 'MCK'}, {'x': 3.81, 'y': -8.922, 'id': 'MUTE', 'label': 'MUTE'}, {'x': 6.35, 'y': -8.922, 'id': 'Lout', 'label': 'Lout'}, {'x': 8.89, 'y': -8.922, 'id': 'GND_2', 'label': 'GND'}, {'x': 11.43, 'y': -8.922, 'id': 'Rout', 'label': 'Rout'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -11.43, 'y': 8.858, 'id': 'A1', 'label': 'A1'}, {'x': -8.89, 'y': 8.858, 'id': 'A2', 'label': 'A2'}, {'x': -6.35, 'y': 8.858, 'id': 'AGN', 'label': 'AGN'}, {'x': -3.81, 'y': 8.858, 'id': 'MOD1', 'label': 'MOD1'}, {'x': -1.27, 'y': 8.858, 'id': 'MOD2', 'label': 'MOD2'}, {'x': 1.27, 'y': 8.858, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.81, 'y': 8.858, 'id': 'SCL', 'label': 'SCL'}, {'x': 6.35, 'y': 8.858, 'id': 'ATT0', 'label': 'ATT0'}, {'x': 8.89, 'y': 8.858, 'id': 'FILT', 'label': 'FILT'}, {'x': 11.43, 'y': 8.858, 'id': 'DEEM', 'label': 'DEEM'}]}], 'other_th': [(15.741, -2.482), (15.841, 2.968)], 'smd': [{'name': 'C7', 'value': '2.2nF', 'package': '0603-NO', 'pads': [{'x': 8.675, 'y': -5.302, 'dx': 1.075, 'dy': 1.0}, {'x': 10.375, 'y': -5.302, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C8', 'value': '2.2nF', 'package': '0603-NO', 'pads': [{'x': 12.216, 'y': 5.62, 'dx': 1.075, 'dy': 1.0}, {'x': 10.516, 'y': 5.62, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 3.619, 'y': -2.611, 'dx': 1.0, 'dy': 1.075}, {'x': 3.619, 'y': -4.311, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R6', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 4.255, 'y': -0.882, 'dx': 1.0, 'dy': 1.075}, {'x': 4.255, 'y': 0.818, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'FID1', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 12.764, 'y': 10.573, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'FID2', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -17.082, 'y': -6.572, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'U2', 'value': 'AP2127K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -16.096, 'y': -0.669, 'dx': 1.2, 'dy': 0.55}, {'x': -16.096, 'y': -1.619, 'dx': 1.2, 'dy': 0.55}, {'x': -16.096, 'y': -2.569, 'dx': 1.2, 'dy': 0.55}, {'x': -13.495, 'y': -2.569, 'dx': 1.2, 'dy': 0.55}, {'x': -13.495, 'y': -0.669, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C11', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -15.873, 'y': -4.477, 'dx': 1.24, 'dy': 1.5}, {'x': -13.973, 'y': -4.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C12', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -14.1, 'y': 1.683, 'dx': 1.24, 'dy': 1.5}, {'x': -16.0, 'y': 1.683, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'FB1', 'value': 'Ferrite', 'package': '0603-NO', 'pads': [{'x': -13.907, 'y': 5.263, 'dx': 1.0, 'dy': 1.075}, {'x': -13.907, 'y': 3.563, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R8', 'value': '100K', 'package': '0603-NO', 'pads': [{'x': 8.216, 'y': 5.493, 'dx': 1.075, 'dy': 1.0}, {'x': 6.516, 'y': 5.493, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C13', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.811, 'y': -3.019, 'dx': 1.5, 'dy': 1.24}, {'x': -11.811, 'y': -4.919, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C14', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -10.097, 'y': -3.182, 'dx': 1.0, 'dy': 1.075}, {'x': -10.097, 'y': -4.882, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C16', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -2.071, 'y': -5.937, 'dx': 1.075, 'dy': 1.0}, {'x': -3.771, 'y': -5.937, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C19', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 0.637, 'y': 1.556, 'dx': 1.24, 'dy': 1.5}, {'x': 2.537, 'y': 1.556, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C21', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 0.801, 'y': -0.095, 'dx': 1.075, 'dy': 1.0}, {'x': 2.501, 'y': -0.095, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C22', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -15.875, 'y': 5.427, 'dx': 1.5, 'dy': 1.24}, {'x': -15.875, 'y': 3.527, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'X3', 'value': 'TRRS_2SWITCH_PJ332A', 'package': 'PJ-332A', 'pads': [{'x': 6.891, 'y': 3.618, 'dx': 1.6, 'dy': 1.6}, {'x': 12.391, 'y': 3.618, 'dx': 1.6, 'dy': 1.6}, {'x': 8.591, 'y': -3.582, 'dx': 1.6, 'dy': 1.6}, {'x': 6.391, 'y': -3.582, 'dx': 1.6, 'dy': 1.6}]}, {'name': 'U1', 'value': 'PCM5122', 'package': 'SSOP-28N', 'pads': [{'x': -2.274, 'y': -4.257, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -3.607, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -2.957, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -2.307, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -1.657, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -1.007, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': -0.357, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 0.293, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 0.943, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 1.593, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 2.243, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 2.893, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 3.543, 'dx': 1.57, 'dy': 0.41}, {'x': -2.274, 'y': 4.193, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 4.193, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 3.543, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 2.893, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 2.243, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 1.593, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 0.943, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': 0.293, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -0.357, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -1.007, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -1.657, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -2.307, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -2.957, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -3.607, 'dx': 1.57, 'dy': 0.41}, {'x': -8.014, 'y': -4.257, 'dx': 1.57, 'dy': 0.41}]}, {'name': 'C1', 'value': '2.2uF', 'package': '0603-NO', 'pads': [{'x': 1.778, 'y': -2.611, 'dx': 1.0, 'dy': 1.075}, {'x': 1.778, 'y': -4.311, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C2', 'value': '2.2uF', 'package': '0603-NO', 'pads': [{'x': -0.0, 'y': -4.311, 'dx': 1.0, 'dy': 1.075}, {'x': 0.0, 'y': -2.611, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 4.699, 'y': 5.363, 'dx': 1.5, 'dy': 1.24}, {'x': 4.699, 'y': 3.463, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R15', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -10.263, 'y': 5.205, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 5.205, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': 4.305, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': 3.505, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': 2.605, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 2.605, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 4.305, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 3.505, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 0.42, 'y': 3.05, 'dx': 0.9, 'dy': 0.45}, {'x': 2.12, 'y': 3.05, 'dx': 0.9, 'dy': 0.45}, {'x': 0.42, 'y': 3.95, 'dx': 0.9, 'dy': 0.45}, {'x': 0.42, 'y': 4.75, 'dx': 0.9, 'dy': 0.45}, {'x': 0.42, 'y': 5.65, 'dx': 0.9, 'dy': 0.45}, {'x': 2.12, 'y': 5.65, 'dx': 0.9, 'dy': 0.45}, {'x': 2.12, 'y': 3.95, 'dx': 0.9, 'dy': 0.45}, {'x': 2.12, 'y': 4.75, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'R1', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -10.263, 'y': 1.078, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 1.078, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': 0.178, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': -0.622, 'dx': 0.9, 'dy': 0.45}, {'x': -10.263, 'y': -1.522, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': -1.522, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': 0.178, 'dx': 0.9, 'dy': 0.45}, {'x': -11.963, 'y': -0.622, 'dx': 0.9, 'dy': 0.45}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'regulator': 'U2'}, anchored=['A1', 'A2', 'AGN', 'ATT0', 'BCK', 'DEEM', 'DIN', 'FILT', 'GND', 'GND_2', 'Lout', 'MCK', 'MOD1', 'MOD2', 'MUTE', 'Rout', 'SCL', 'SDA', 'VIN', 'WSEL'])
kit.export()
