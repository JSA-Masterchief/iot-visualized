"""PCM5102 I2S DAC with line level output (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-PCM510x-I2S-DAC-PCB/Adafruit PCM510x I2S DAC.brd. Components are simplified boxes. Header pads are named from the Eagle net names and the guide because the silkscreen is drawn as shapes. The TRRS jack is on the back and is not modelled; no Uno wiring because the Uno has no I2S."""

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
g = {'width': 30.48, 'height': 20.32, 'holes': [{'x': -12.7, 'y': -7.62, 'drill': 2.5}, {'x': 12.7, 'y': -7.62, 'drill': 2.5}, {'x': -12.7, 'y': 7.62, 'drill': 2.5}, {'x': 12.7, 'y': 7.62, 'drill': 2.5}, {'x': 8.382, 'y': 0.0, 'drill': 1.4}, {'x': 8.382, 'y': 0.0, 'drill': 1.4}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -7.62, 'id': 'VIN', 'label': 'VIN'}, {'x': -6.35, 'y': -7.62, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -7.62, 'id': 'WSEL', 'label': 'WSEL'}, {'x': -1.27, 'y': -7.62, 'id': 'DIN', 'label': 'DIN'}, {'x': 1.27, 'y': -7.62, 'id': 'BCK', 'label': 'BCK'}, {'x': 3.81, 'y': -7.62, 'id': 'Lout', 'label': 'Lout'}, {'x': 6.35, 'y': -7.62, 'id': 'G', 'label': 'G'}, {'x': 8.89, 'y': -7.62, 'id': 'Rout', 'label': 'Rout'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': 6.35, 'y': 7.62, 'id': '3V', 'label': '3V'}, {'x': 3.81, 'y': 7.62, 'id': 'FM', 'label': 'FM'}, {'x': 1.27, 'y': 7.62, 'id': 'MU', 'label': 'MU'}, {'x': -1.27, 'y': 7.62, 'id': 'MCK', 'label': 'MCK'}, {'x': -3.81, 'y': 7.62, 'id': 'FIL', 'label': 'FIL'}, {'x': -6.35, 'y': 7.62, 'id': 'DE', 'label': 'DE'}]}], 'other_th': [(13.074, -2.45), (13.174, 3.0)], 'smd': [{'name': 'C7', 'value': '2.2nF', 'package': '0603-NO', 'pads': [{'x': 7.557, 'y': -3.976, 'dx': 1.0, 'dy': 1.075}, {'x': 7.557, 'y': -5.676, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C8', 'value': '2.2nF', 'package': '0603-NO', 'pads': [{'x': 11.977, 'y': 4.699, 'dx': 1.075, 'dy': 1.0}, {'x': 13.677, 'y': 4.699, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 3.023, 'y': -5.271, 'dx': 1.075, 'dy': 1.0}, {'x': 4.723, 'y': -5.271, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 6.008, 'y': 4.064, 'dx': 1.075, 'dy': 1.0}, {'x': 7.708, 'y': 4.064, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'FID1', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 6.414, 'y': -9.335, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'FID2', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -9.779, 'y': 9.017, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'U2', 'value': 'AP2127K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -13.746, 'y': -0.828, 'dx': 1.2, 'dy': 0.55}, {'x': -13.746, 'y': -1.778, 'dx': 1.2, 'dy': 0.55}, {'x': -13.746, 'y': -2.728, 'dx': 1.2, 'dy': 0.55}, {'x': -11.146, 'y': -2.728, 'dx': 1.2, 'dy': 0.55}, {'x': -11.146, 'y': -0.828, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C11', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -13.269, 'y': -4.318, 'dx': 1.24, 'dy': 1.5}, {'x': -11.369, 'y': -4.318, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C12', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.75, 'y': 0.762, 'dx': 1.24, 'dy': 1.5}, {'x': -13.65, 'y': 0.762, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'FB1', 'value': 'Ferrite', 'package': '0603-NO', 'pads': [{'x': -11.43, 'y': 4.279, 'dx': 1.0, 'dy': 1.075}, {'x': -11.43, 'y': 2.579, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '10k', 'package': '0603-NO', 'pads': [{'x': -3.341, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}, {'x': -5.041, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R1', 'value': '10k', 'package': '0603-NO', 'pads': [{'x': -1.993, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}, {'x': -0.293, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R8', 'value': '10k', 'package': '0603-NO', 'pads': [{'x': -8.089, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}, {'x': -6.389, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R9', 'value': '10k', 'package': '0603-NO', 'pads': [{'x': 1.309, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}, {'x': 3.009, 'y': 5.334, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R10', 'value': '10k', 'package': '0603-NO', 'pads': [{'x': 7.581, 'y': 5.715, 'dx': 1.075, 'dy': 1.0}, {'x': 5.881, 'y': 5.715, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'X1', 'value': 'PCM510XA', 'package': 'TSSOP20', 'pads': [{'x': -5.966, 'y': 1.782, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': 1.132, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': 0.482, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -0.168, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -0.818, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -1.468, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -2.118, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -2.768, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -3.418, 'dx': 0.991, 'dy': 0.305}, {'x': -5.966, 'y': -4.068, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -4.068, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -3.418, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -2.768, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -2.118, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -1.468, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -0.818, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': -0.168, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': 0.482, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': 1.132, 'dx': 0.991, 'dy': 0.305}, {'x': -0.13, 'y': 1.782, 'dx': 0.991, 'dy': 0.305}]}, {'name': 'C13', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.651, 'y': 0.315, 'dx': 1.5, 'dy': 1.24}, {'x': 1.651, 'y': -1.585, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C14', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.159, 'y': 1.817, 'dx': 1.0, 'dy': 1.075}, {'x': 2.159, 'y': 3.517, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C15', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -2.733, 'y': 3.175, 'dx': 1.24, 'dy': 1.5}, {'x': -4.633, 'y': 3.175, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C16', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -1.104, 'y': 3.175, 'dx': 1.075, 'dy': 1.0}, {'x': 0.596, 'y': 3.175, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C17', 'value': '2.2uF', 'package': '0603-NO', 'pads': [{'x': -9.232, 'y': 0.127, 'dx': 1.075, 'dy': 1.0}, {'x': -7.532, 'y': 0.127, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C18', 'value': '2.2uF', 'package': '0603-NO', 'pads': [{'x': -7.405, 'y': -1.397, 'dx': 1.075, 'dy': 1.0}, {'x': -9.105, 'y': -1.397, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C19', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.747, 'y': -2.86, 'dx': 1.5, 'dy': 1.24}, {'x': -7.747, 'y': -4.76, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C20', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -9.398, 'y': -3.087, 'dx': 1.0, 'dy': 1.075}, {'x': -9.398, 'y': -4.787, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C21', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -7.532, 'y': 2.159, 'dx': 1.075, 'dy': 1.0}, {'x': -9.232, 'y': 2.159, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C22', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -13.208, 'y': 4.379, 'dx': 1.5, 'dy': 1.24}, {'x': -13.208, 'y': 2.479, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'X3', 'value': 'TRRS_2SWITCH_PJ332A', 'package': 'PJ-332A', 'pads': [{'x': 4.224, 'y': 3.65, 'dx': 1.6, 'dy': 1.6}, {'x': 9.724, 'y': 3.65, 'dx': 1.6, 'dy': 1.6}, {'x': 5.924, 'y': -3.55, 'dx': 1.6, 'dy': 1.6}, {'x': 3.724, 'y': -3.55, 'dx': 1.6, 'dy': 1.6}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'X1', 'regulator': 'U2'}, anchored=['3V', 'BCK', 'DE', 'DIN', 'FIL', 'FM', 'G', 'GND', 'Lout', 'MCK', 'MU', 'Rout', 'VIN', 'WSEL'])
kit.export()
