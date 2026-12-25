"""Bi-color 24-bar bargraph LED backpack (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit bicolor bargraph 24.brd. Components are simplified boxes. The Eagle file is the earlier board without the STEMMA QT connectors that the product page now describes. The bargraph modules are drawn as pads, not as parts."""

import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more labelled header rows.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = fam._p()
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    cx = {}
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
    for (x, y) in g["other_th"]:
        kit.cyl("pad", 0.85, 0.04, x, y, t, p["gold"], 20)
    for hi, row in enumerate(g["headers"]):
        for i, h in enumerate(row["pins"]):
            kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], t, p["gold"], 20)
            kit.male_pin(f"h{hi}_{i}", h["x"], h["y"], t, p["gold"], p["plastic"])
            if h["id"] not in anchored:
                continue
            st = 3.0 if i % 2 == 0 else 6.2
            if row["horiz"]:
                kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)
            else:
                kit.pin_anchor(h["id"], h["x"] + row["out"] * st, h["y"], t + 0.8)
    for pid, ename in parts_at.items():
        x, y = cx[ename]
        kit.part_anchor(pid, x, y, t + 2.2)


kit.start()
g = {'width': 100.33, 'height': 12.7, 'holes': [{'x': 47.625, 'y': 0.0, 'drill': 2.5}, {'x': -47.625, 'y': 0.0, 'drill': 2.5}], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -43.053, 'y': 3.81, 'id': 'SCL', 'label': 'SCL'}, {'x': -43.053, 'y': 1.27, 'id': 'SDA', 'label': 'SDA'}, {'x': -43.053, 'y': -1.27, 'id': 'GND', 'label': 'G'}, {'x': -43.053, 'y': -3.81, 'id': 'VCC', 'label': 'VCC'}]}], 'other_th': [(37.669, 3.6), (35.129, 3.6), (32.589, 3.6), (30.049, 3.6), (27.509, 3.6), (24.969, 3.6), (22.429, 3.6), (22.529, -3.6), (25.069, -3.6), (27.609, -3.6), (30.149, -3.6), (32.689, -3.6), (35.229, -3.6), (37.769, -3.6), (7.062, 3.6), (4.522, 3.6), (1.982, 3.6), (-0.558, 3.6), (-3.098, 3.6), (-5.638, 3.6), (-8.178, 3.6), (-8.078, -3.6), (-5.538, -3.6), (-2.998, -3.6), (-0.458, -3.6), (2.082, -3.6), (4.622, -3.6), (7.162, -3.6)], 'smd': [{'name': 'R1', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -38.415, 'y': 1.016, 'dx': 1.3, 'dy': 1.5}, {'x': -36.515, 'y': 1.016, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R2', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -38.415, 'y': 3.048, 'dx': 1.3, 'dy': 1.5}, {'x': -36.515, 'y': 3.048, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'U$1', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -12.319, 'y': -4.826, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$2', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -12.319, 'y': 4.826, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -36.515, 'y': 5.08, 'dx': 1.3, 'dy': 1.5}, {'x': -38.415, 'y': 5.08, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R3', 'value': '47K', 'package': '0805-NO', 'pads': [{'x': -38.415, 'y': -3.048, 'dx': 1.3, 'dy': 1.5}, {'x': -36.515, 'y': -3.048, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R4', 'value': '47K', 'package': '0805-NO', 'pads': [{'x': -38.415, 'y': -5.08, 'dx': 1.3, 'dy': 1.5}, {'x': -36.515, 'y': -5.08, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'U2', 'value': '28-SOIC', 'package': 'SOP28_300MIL', 'pads': [{'x': -33.528, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -32.258, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -30.988, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -29.718, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -28.448, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -27.178, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -25.908, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -24.638, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -23.368, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -22.098, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -20.828, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -19.558, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -18.288, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -17.018, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -17.018, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -18.288, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -19.558, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -20.828, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -22.098, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -23.368, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -24.638, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -25.908, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -27.178, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -28.448, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -29.718, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -30.988, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -32.258, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -33.528, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}]}, {'name': 'R5', 'value': '47K', 'package': '0805-NO', 'pads': [{'x': -38.415, 'y': -1.016, 'dx': 1.3, 'dy': 1.5}, {'x': -36.515, 'y': -1.016, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323F', 'pads': [{'x': -40.259, 'y': -1.0, 'dx': 0.8, 'dy': 1.0}, {'x': -40.259, 'y': 1.0, 'dx': 0.8, 'dy': 1.0}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'driver': 'U2'}, anchored=['GND', 'SCL', 'SDA', 'VCC'])
kit.export()
