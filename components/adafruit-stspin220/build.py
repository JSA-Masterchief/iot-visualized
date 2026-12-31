"""STSPIN220 stepper motor driver breakout (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-STSPIN220-Stepper-Motor-Driver-Breakout-Board-PCB/Adafruit STSPIN220 Stepper Motor Driver.brd. Components are simplified boxes. Header pads are named from the Eagle net names because the silkscreen is drawn as shapes. Terminal-block pads in pad order: OUTA1, OUTA2, OUTB2, OUTB1, GND, VMOTOR in the Eagle nets, here named by the guide's 1A, 2A, 2B, 1B and +."""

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
g = {'width': 26.67, 'height': 24.13, 'holes': [{'x': -10.795, 'y': 9.525, 'drill': 2.2}, {'x': 10.795, 'y': 9.525, 'drill': 2.2}, {'x': -10.795, 'y': -5.08, 'drill': 2.2}, {'x': 10.795, 'y': -5.08, 'drill': 2.2}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -9.525, 'id': 'VDD', 'label': 'VDD'}, {'x': -6.35, 'y': -9.525, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -9.525, 'id': 'DIR', 'label': 'DIR'}, {'x': -1.27, 'y': -9.525, 'id': 'STEP', 'label': 'STEP'}, {'x': 1.27, 'y': -9.525, 'id': 'MS1', 'label': 'MS1'}, {'x': 3.81, 'y': -9.525, 'id': 'MS2', 'label': 'MS2'}, {'x': 6.35, 'y': -9.525, 'id': 'EN', 'label': 'EN'}, {'x': 8.89, 'y': -9.525, 'id': 'RST', 'label': 'RST'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': 6.35, 'y': 8.255, 'id': '1A', 'label': '1A'}, {'x': 3.81, 'y': 8.255, 'id': '2A', 'label': '2A'}, {'x': 1.27, 'y': 8.255, 'id': '2B', 'label': '2B'}, {'x': -1.27, 'y': 8.255, 'id': '1B', 'label': '1B'}, {'x': -3.81, 'y': 8.255, 'id': 'GND_2', 'label': 'GND'}, {'x': -6.35, 'y': 8.255, 'id': 'VMOT', 'label': '+'}]}], 'other_th': [], 'smd': [{'name': 'RSNSA', 'value': '0.5Ω/1W', 'package': '_1206', 'pads': [{'x': 3.683, 'y': 2.159, 'dx': 1.4, 'dy': 1.8}, {'x': 6.223, 'y': 2.159, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'RSNSB', 'value': '0.5Ω/1W', 'package': '_1206', 'pads': [{'x': -3.048, 'y': 2.032, 'dx': 1.4, 'dy': 1.8}, {'x': -5.588, 'y': 2.032, 'dx': 1.4, 'dy': 1.8}]}, {'name': 'C8', 'value': '0.22uF/50V', 'package': '0603-NO', 'pads': [{'x': -12.09, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}, {'x': -10.39, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'VR1', 'value': '10Ktrimmer', 'package': 'RTRIM3314J', 'pads': [{'x': 9.341, 'y': -0.349, 'dx': 1.3, 'dy': 2.0}, {'x': 11.741, 'y': -0.349, 'dx': 1.3, 'dy': 2.0}, {'x': 10.541, 'y': 3.551, 'dx': 2.0, 'dy': 2.0}]}, {'name': 'R4', 'value': '60K', 'package': '0603-NO', 'pads': [{'x': 10.248, 'y': -2.286, 'dx': 1.075, 'dy': 1.0}, {'x': 8.548, 'y': -2.286, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'U$10', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 8.738, 'y': 11.252, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'U$11', 'value': 'FIDUCIAL_0.5MM', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': -11.748, 'y': -9.779, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.845, 'y': -6.223, 'dx': 1.24, 'dy': 1.5}, {'x': -7.745, 'y': -6.223, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '0.22uF/50V', 'package': '0603-NO', 'pads': [{'x': -6.072, 'y': -4.508, 'dx': 1.075, 'dy': 1.0}, {'x': -7.772, 'y': -4.508, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C4', 'value': '47uF/16V', 'package': 'PANASONIC_C', 'pads': [{'x': -9.716, 'y': 0.109, 'dx': 1.4, 'dy': 2.6}, {'x': -9.716, 'y': 4.209, 'dx': 1.4, 'dy': 2.6}]}, {'name': 'D2', 'value': 'YELLOW', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -2.044, 'y': -3.873, 'dx': 0.8, 'dy': 0.8}, {'x': -3.544, 'y': -3.873, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -2.044, 'y': -5.08, 'dx': 0.8, 'dy': 0.8}, {'x': -3.544, 'y': -5.08, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'D3', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -3.544, 'y': -6.35, 'dx': 0.8, 'dy': 0.8}, {'x': -2.044, 'y': -6.35, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'C5', 'value': '0.22uF/50V', 'package': '0603-NO', 'pads': [{'x': -7.151, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}, {'x': -8.851, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R5', 'value': '33K', 'package': '0603-NO', 'pads': [{'x': -0.787, 'y': -6.604, 'dx': 1.075, 'dy': 1.0}, {'x': 0.913, 'y': -6.604, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R11', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 0.913, 'y': -5.016, 'dx': 1.075, 'dy': 1.0}, {'x': -0.787, 'y': -5.016, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R12', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 1.294, 'y': -3.492, 'dx': 1.075, 'dy': 1.0}, {'x': -0.406, 'y': -3.492, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'X1', 'value': 'STSPIN220', 'package': 'PVQFN-16_3MM', 'pads': [{'x': 0.317, 'y': 0.889, 'dx': 1.66, 'dy': 1.66}, {'x': 1.817, 'y': 0.139, 'dx': 0.8, 'dy': 0.28}, {'x': 1.817, 'y': 0.639, 'dx': 0.8, 'dy': 0.28}, {'x': 1.817, 'y': 1.139, 'dx': 0.8, 'dy': 0.28}, {'x': 1.817, 'y': 1.639, 'dx': 0.8, 'dy': 0.28}, {'x': 1.067, 'y': 2.389, 'dx': 0.28, 'dy': 0.8}, {'x': 0.567, 'y': 2.389, 'dx': 0.28, 'dy': 0.8}, {'x': 0.067, 'y': 2.389, 'dx': 0.28, 'dy': 0.8}, {'x': -0.433, 'y': 2.389, 'dx': 0.28, 'dy': 0.8}, {'x': -1.183, 'y': 1.639, 'dx': 0.8, 'dy': 0.28}, {'x': -1.183, 'y': 1.139, 'dx': 0.8, 'dy': 0.28}, {'x': -1.183, 'y': 0.639, 'dx': 0.8, 'dy': 0.28}, {'x': -1.183, 'y': 0.139, 'dx': 0.8, 'dy': 0.28}, {'x': -0.433, 'y': -0.611, 'dx': 0.28, 'dy': 0.8}, {'x': 0.067, 'y': -0.611, 'dx': 0.28, 'dy': 0.8}, {'x': 0.567, 'y': -0.611, 'dx': 0.28, 'dy': 0.8}, {'x': 1.067, 'y': -0.611, 'dx': 0.28, 'dy': 0.8}]}, {'name': 'CEN', 'value': '10nF', 'package': '0603-NO', 'pads': [{'x': 4.342, 'y': -4.826, 'dx': 1.075, 'dy': 1.0}, {'x': 2.642, 'y': -4.826, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'CSTBY', 'value': '1nF', 'package': '0603-NO', 'pads': [{'x': 5.944, 'y': -6.35, 'dx': 1.075, 'dy': 1.0}, {'x': 7.644, 'y': -6.35, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'ROFF', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': -3.517, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}, {'x': -1.817, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'RCOFF', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -4.025, 'y': -1.143, 'dx': 1.075, 'dy': 1.0}, {'x': -2.325, 'y': -1.143, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'COFF', 'value': '22nF', 'package': '0603-NO', 'pads': [{'x': -5.525, 'y': -1.309, 'dx': 1.0, 'dy': 1.075}, {'x': -5.525, 'y': -3.009, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R1', 'value': '20K Pack', 'package': 'RESPACK_4X0603', 'pads': [{'x': 7.137, 'y': -0.478, 'dx': 0.9, 'dy': 0.45}, {'x': 5.437, 'y': -0.478, 'dx': 0.9, 'dy': 0.45}, {'x': 7.136, 'y': -1.378, 'dx': 0.9, 'dy': 0.45}, {'x': 7.136, 'y': -2.178, 'dx': 0.9, 'dy': 0.45}, {'x': 7.136, 'y': -3.078, 'dx': 0.9, 'dy': 0.45}, {'x': 5.436, 'y': -3.078, 'dx': 0.9, 'dy': 0.45}, {'x': 5.437, 'y': -1.378, 'dx': 0.9, 'dy': 0.45}, {'x': 5.437, 'y': -2.178, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'R2', 'value': '20K', 'package': '0603-NO', 'pads': [{'x': 6.008, 'y': -4.699, 'dx': 1.075, 'dy': 1.0}, {'x': 7.708, 'y': -4.699, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '20K', 'package': '0603-NO', 'pads': [{'x': 4.469, 'y': -6.54, 'dx': 1.075, 'dy': 1.0}, {'x': 2.769, 'y': -6.54, 'dx': 1.075, 'dy': 1.0}]}], 'big': []}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'X1'}, anchored=['1A', '1B', '2A', '2B', 'DIR', 'EN', 'GND', 'GND_2', 'MS1', 'MS2', 'RST', 'STEP', 'VDD', 'VMOT'])
kit.export()
