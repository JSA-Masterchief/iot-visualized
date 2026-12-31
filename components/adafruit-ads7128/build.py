"""ADS7128 8-channel ADC and GPIO expander (Adafruit, STEMMA QT). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-ADS7128-8-Channel-ADC-and-GPIO-Expander-PCB/Adafruit ADS7128 8-Channel ADC and GPIO Expander.brd. Components are simplified boxes. Header pads are named from the Eagle net names because the silkscreen is drawn as shapes."""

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
g = {'width': 30.48, 'height': 17.78, 'holes': [{'x': -12.7, 'y': 6.35, 'drill': 2.5}, {'x': 12.7, 'y': 6.35, 'drill': 2.5}, {'x': -12.7, 'y': -6.35, 'drill': 2.5}, {'x': 12.7, 'y': -6.35, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': 8.89, 'y': 6.35, 'id': 'A0', 'label': 'A0'}, {'x': 6.35, 'y': 6.35, 'id': 'A1', 'label': 'A1'}, {'x': 3.81, 'y': 6.35, 'id': 'A2', 'label': 'A2'}, {'x': 1.27, 'y': 6.35, 'id': 'A3', 'label': 'A3'}, {'x': -1.27, 'y': 6.35, 'id': 'A4', 'label': 'A4'}, {'x': -3.81, 'y': 6.35, 'id': 'A5', 'label': 'A5'}, {'x': -6.35, 'y': 6.35, 'id': 'A6', 'label': 'A6'}, {'x': -8.89, 'y': 6.35, 'id': 'A7', 'label': 'A7'}]}, {'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -6.35, 'id': 'VIN', 'label': 'VIN'}, {'x': -6.35, 'y': -6.35, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -6.35, 'id': 'SCL', 'label': 'SCL'}, {'x': -1.27, 'y': -6.35, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -6.35, 'id': 'ADDR', 'label': 'ADDR'}, {'x': 3.81, 'y': -6.35, 'id': 'ALRT', 'label': 'ALRT'}, {'x': 6.35, 'y': -6.35, 'id': 'AVDD', 'label': 'AVDD'}, {'x': 8.89, 'y': -6.35, 'id': 'GND_2', 'label': 'GND'}]}], 'other_th': [], 'smd': [{'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -6.792, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}, {'x': -4.892, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -4.572, 'y': 0.166, 'dx': 1.0, 'dy': 1.075}, {'x': -4.572, 'y': 1.866, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -6.438, 'y': -1.27, 'dx': 1.075, 'dy': 1.0}, {'x': -4.738, 'y': -1.27, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': 8.152, 'y': 0.728, 'dx': 0.9, 'dy': 0.45}, {'x': 6.453, 'y': 0.728, 'dx': 0.9, 'dy': 0.45}, {'x': 8.152, 'y': -0.172, 'dx': 0.9, 'dy': 0.45}, {'x': 8.152, 'y': -0.972, 'dx': 0.9, 'dy': 0.45}, {'x': 8.152, 'y': -1.872, 'dx': 0.9, 'dy': 0.45}, {'x': 6.452, 'y': -1.872, 'dx': 0.9, 'dy': 0.45}, {'x': 6.453, 'y': -0.172, 'dx': 0.9, 'dy': 0.45}, {'x': 6.453, 'y': -0.972, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 10.059, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 10.059, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 10.059, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 10.059, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 13.959, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 13.959, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -10.059, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -10.059, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -10.059, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -10.059, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -13.959, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -13.959, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -9.652, 'y': -2.54, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'FID4', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 3.048, 'y': 1.207, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -12.434, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}, {'x': -10.934, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -8.064, 'y': 1.524, 'dx': 1.6, 'dy': 1.168}, {'x': -8.064, 'y': -0.0, 'dx': 1.6, 'dy': 1.168}, {'x': -8.064, 'y': 0.762, 'dx': 0.203, 'dy': 0.635}]}, {'name': 'C4', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -6.096, 'y': 0.129, 'dx': 1.5, 'dy': 1.24}, {'x': -6.096, 'y': 2.029, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R2', 'value': '5ohm', 'package': '0603-NO', 'pads': [{'x': -8.255, 'y': -3.39, 'dx': 1.0, 'dy': 1.075}, {'x': -8.255, 'y': -1.69, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U1', 'value': 'ADS7128', 'package': 'WQFN16', 'pads': [{'x': 0.0, 'y': 0.0, 'dx': 1.65, 'dy': 1.65}, {'x': 0.75, 'y': 1.475, 'dx': 0.28, 'dy': 0.85}, {'x': 0.25, 'y': 1.475, 'dx': 0.28, 'dy': 0.85}, {'x': -0.25, 'y': 1.475, 'dx': 0.28, 'dy': 0.85}, {'x': -0.75, 'y': 1.475, 'dx': 0.28, 'dy': 0.85}, {'x': -1.475, 'y': 0.75, 'dx': 0.85, 'dy': 0.28}, {'x': -1.475, 'y': 0.25, 'dx': 0.85, 'dy': 0.28}, {'x': -1.475, 'y': -0.25, 'dx': 0.85, 'dy': 0.28}, {'x': -1.475, 'y': -0.75, 'dx': 0.85, 'dy': 0.28}, {'x': -0.75, 'y': -1.475, 'dx': 0.28, 'dy': 0.85}, {'x': -0.25, 'y': -1.475, 'dx': 0.28, 'dy': 0.85}, {'x': 0.25, 'y': -1.475, 'dx': 0.28, 'dy': 0.85}, {'x': 0.75, 'y': -1.475, 'dx': 0.28, 'dy': 0.85}, {'x': 1.475, 'y': -0.75, 'dx': 0.85, 'dy': 0.28}, {'x': 1.475, 'y': -0.25, 'dx': 0.85, 'dy': 0.28}, {'x': 1.475, 'y': 0.25, 'dx': 0.85, 'dy': 0.28}, {'x': 1.475, 'y': 0.75, 'dx': 0.85, 'dy': 0.28}]}, {'name': 'C5', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -3.175, 'y': -1.373, 'dx': 1.0, 'dy': 1.075}, {'x': -3.175, 'y': -3.073, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C6', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 0.723, 'y': -3.239, 'dx': 1.075, 'dy': 1.0}, {'x': -0.977, 'y': -3.239, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C7', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -3.048, 'y': 0.166, 'dx': 1.0, 'dy': 1.075}, {'x': -3.048, 'y': 1.866, 'dx': 1.0, 'dy': 1.075}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1'}, anchored=['A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'ADDR', 'ALRT', 'AVDD', 'GND', 'GND_2', 'SCL', 'SDA', 'VIN'])
kit.export()
