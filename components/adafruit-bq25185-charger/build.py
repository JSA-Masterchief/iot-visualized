"""bq25185 USB / DC / Solar lithium ion/polymer charger (Adafruit). Units: mm. Outline, holes, header pads with their labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-bq25185-Charger-Breakout-PCB/Adafruit bq25185 Breakout.brd. Components are simplified boxes. Header pads are named from the guide and the Eagle net names where the silkscreen is drawn as shapes. The Uno has no GND wire here because the board is powered from its own USB or battery: join the grounds yourself."""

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
g = {'width': 31.75, 'height': 25.4, 'holes': [{'x': 13.335, 'y': -10.16, 'drill': 2.5}, {'x': 13.335, 'y': 10.16, 'drill': 2.5}, {'x': -13.335, 'y': 10.16, 'drill': 2.5}, {'x': -13.335, 'y': -10.16, 'drill': 2.5}, {'x': 0.0, 'y': 8.636, 'drill': 0.65}, {'x': 0.0, 'y': 8.636, 'drill': 0.65}], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -12.7, 'y': 6.35, 'id': 'TH', 'label': 'TH'}, {'x': -12.7, 'y': 3.81, 'id': 'VS', 'label': 'VS'}, {'x': -12.7, 'y': 1.27, 'id': 'IS', 'label': 'IS'}, {'x': -12.7, 'y': -1.27, 'id': 'S1', 'label': 'S1'}, {'x': -12.7, 'y': -3.81, 'id': 'S2', 'label': 'S2'}, {'x': -12.7, 'y': -6.35, 'id': 'CE', 'label': '/CE'}]}], 'other_th': [(4.32, 11.116), (-4.32, 11.116), (-4.32, 6.936), (4.32, 6.936), (12.7, 6.35), (12.7, 3.81), (12.7, 1.27), (12.7, -1.27), (12.7, -3.81), (12.7, -6.35)], 'smd': [{'name': 'CHG', 'value': 'ORANGE', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -7.332, 'y': 10.033, 'dx': 1.2, 'dy': 1.2}, {'x': -9.432, 'y': 10.033, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'FAULT', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 8.67, 'y': 10.16, 'dx': 1.2, 'dy': 1.2}, {'x': 6.57, 'y': 10.16, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -8.978, 'y': 8.509, 'dx': 1.075, 'dy': 1.0}, {'x': -7.278, 'y': 8.509, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R2', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 6.77, 'y': 8.636, 'dx': 1.075, 'dy': 1.0}, {'x': 8.47, 'y': 8.636, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'VSYSOK', 'value': 'GREEN', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 5.908, 'y': 2.937, 'dx': 1.2, 'dy': 1.2}, {'x': 3.808, 'y': 2.937, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R3', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 7.382, 'y': 1.898, 'dx': 1.0, 'dy': 1.075}, {'x': 7.382, 'y': 0.198, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'JP2', 'value': 'FIDUCIAL1.5X3', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 9.651, 'y': -11.846, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'JP4', 'value': 'FIDUCIAL1.5X3', 'package': 'FIDUCIAL_0.5MM', 'pads': [{'x': 10.41, 'y': 8.524, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'C2', 'value': '22uF', 'package': '0805-NO', 'pads': [{'x': -3.715, 'y': 3.728, 'dx': 1.5, 'dy': 1.24}, {'x': -3.715, 'y': 1.828, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'VBAT', 'value': 'JST2PH', 'package': 'JSTPH2_BATT', 'pads': [{'x': -3.445, 'y': -5.317, 'dx': 1.0, 'dy': 4.6}, {'x': -5.445, 'y': -5.317, 'dx': 1.0, 'dy': 4.6}, {'x': -1.045, 'y': -10.517, 'dx': 1.6, 'dy': 3.4}, {'x': -7.845, 'y': -10.517, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'VSYS', 'value': 'JST2PH', 'package': 'JSTPH2_BATT', 'pads': [{'x': 5.445, 'y': -5.317, 'dx': 1.0, 'dy': 4.6}, {'x': 3.445, 'y': -5.317, 'dx': 1.0, 'dy': 4.6}, {'x': 7.845, 'y': -10.517, 'dx': 1.6, 'dy': 3.4}, {'x': 1.045, 'y': -10.517, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'X3', 'value': 'USBC', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': 3.2, 'y': 6.361, 'dx': 0.575, 'dy': 1.15}, {'x': 2.4, 'y': 6.361, 'dx': 0.575, 'dy': 1.15}, {'x': 1.75, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': 1.25, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': 0.75, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': 0.25, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': -0.25, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': -0.75, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': -1.25, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': -1.75, 'y': 6.361, 'dx': 0.275, 'dy': 1.15}, {'x': -2.4, 'y': 6.361, 'dx': 0.575, 'dy': 1.15}, {'x': -3.2, 'y': 6.361, 'dx': 0.575, 'dy': 1.15}]}, {'name': 'IC1', 'value': 'BQ25185', 'package': 'WSON10', 'pads': [{'x': -0.8, 'y': -1.05, 'dx': 0.2, 'dy': 0.5}, {'x': -0.4, 'y': -1.05, 'dx': 0.2, 'dy': 0.5}, {'x': -0.0, 'y': -1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.4, 'y': -1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.8, 'y': -1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.8, 'y': 1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.4, 'y': 1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.0, 'y': 1.05, 'dx': 0.2, 'dy': 0.5}, {'x': 0.0, 'y': 0.0, 'dx': 1.5, 'dy': 0.9}, {'x': -0.4, 'y': 1.05, 'dx': 0.2, 'dy': 0.5}, {'x': -0.8, 'y': 1.05, 'dx': 0.2, 'dy': 0.5}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 1.778, 'y': -0.039, 'dx': 1.0, 'dy': 1.075}, {'x': 1.778, 'y': -1.739, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C3', 'value': '22uF', 'package': '0805-NO', 'pads': [{'x': 3.749, 'y': -0.254, 'dx': 1.24, 'dy': 1.5}, {'x': 5.649, 'y': -0.254, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '22uF', 'package': '0805-NO', 'pads': [{'x': -5.268, 'y': -0.762, 'dx': 1.24, 'dy': 1.5}, {'x': -3.368, 'y': -0.762, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -5.754, 'y': 6.35, 'dx': 1.075, 'dy': 1.0}, {'x': -7.454, 'y': 6.35, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -2.032, 'y': 1.817, 'dx': 1.0, 'dy': 1.075}, {'x': -2.032, 'y': 3.517, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R7', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': 1.778, 'y': 2.198, 'dx': 1.0, 'dy': 1.075}, {'x': 1.778, 'y': 3.898, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -9.017, 'y': 6.35, 'dx': 1.168, 'dy': 1.6}, {'x': -10.541, 'y': 6.35, 'dx': 1.168, 'dy': 1.6}, {'x': -9.779, 'y': 6.35, 'dx': 0.635, 'dy': 0.203}]}, {'name': 'R8', 'value': '13K', 'package': '0603-NO', 'pads': [{'x': -7.366, 'y': 4.787, 'dx': 1.0, 'dy': 1.075}, {'x': -7.366, 'y': 3.087, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'SJ2', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -9.017, 'y': 3.81, 'dx': 1.168, 'dy': 1.6}, {'x': -10.541, 'y': 3.81, 'dx': 1.168, 'dy': 1.6}, {'x': -9.779, 'y': 3.81, 'dx': 0.635, 'dy': 0.203}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -10.541, 'y': 1.27, 'dx': 1.168, 'dy': 1.6}, {'x': -9.017, 'y': 1.27, 'dx': 1.168, 'dy': 1.6}, {'x': -9.779, 'y': 1.27, 'dx': 0.635, 'dy': 0.203}]}, {'name': 'R9', 'value': '600', 'package': '0603-NO', 'pads': [{'x': -7.366, 'y': -0.088, 'dx': 1.0, 'dy': 1.075}, {'x': -7.366, 'y': 1.612, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R10', 'value': '300', 'package': '0603-NO', 'pads': [{'x': -10.629, 'y': -0.635, 'dx': 1.075, 'dy': 1.0}, {'x': -8.929, 'y': -0.635, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R11', 'value': '1200', 'package': '0603-NO', 'pads': [{'x': -10.629, 'y': -2.159, 'dx': 1.075, 'dy': 1.0}, {'x': -8.929, 'y': -2.159, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R12', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -10.629, 'y': -3.683, 'dx': 1.075, 'dy': 1.0}, {'x': -8.929, 'y': -3.683, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D2', 'value': 'MBRX120', 'package': 'SOD-123FL', 'pads': [{'x': 6.337, 'y': 4.572, 'dx': 0.91, 'dy': 1.22}, {'x': 3.062, 'y': 4.572, 'dx': 0.91, 'dy': 1.22}]}, {'name': 'D1', 'value': 'MBRX120', 'package': 'SOD-123FL', 'pads': [{'x': 7.747, 'y': 3.189, 'dx': 1.22, 'dy': 0.91}, {'x': 7.747, 'y': 6.464, 'dx': 1.22, 'dy': 0.91}]}], 'big': [{'name': 'VBAT', 'kind': 'jstph', 'package': 'JSTPH2_BATT', 'value': 'JST2PH', 'x': -4.445, 'y': -8.267, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}, {'name': 'VSYS', 'kind': 'jstph', 'package': 'JSTPH2_BATT', 'value': 'JST2PH', 'x': 4.445, 'y': -8.267, 'w': 8.0, 'h': 7.5, 'd': 6.0, 'bottom': False}, {'name': 'X3', 'kind': 'usb', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'value': 'USBC', 'x': 0.0, 'y': 10.038, 'w': 8.94, 'h': 7.355, 'd': 3.2, 'bottom': False}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1', 'chg': 'CHG', 'fault': 'FAULT', 'batt': 'VBAT'}, anchored=['CE', 'IS', 'S1', 'S2', 'TH', 'VS'])
kit.export()
