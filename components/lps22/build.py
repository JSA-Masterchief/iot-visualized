"""LPS22 pressure and temperature sensor (Adafruit, STEMMA QT). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit-LPS22-Rev-A.brd. Components are simplified boxes. The Eagle file is the QT revision of the LPS22 board. The guide's pinout is shared with the LPS25."""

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
g = {'width': 25.4, 'height': 17.78, 'holes': [{'x': -10.16, 'y': 6.35, 'drill': 2.5}, {'x': 10.16, 'y': 6.35, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -6.35, 'id': 'VIN', 'label': 'VIN'}, {'x': -6.35, 'y': -6.35, 'id': '3Vo', 'label': '3Vo'}, {'x': -3.81, 'y': -6.35, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -6.35, 'id': 'SCK', 'label': 'SCK'}, {'x': 1.27, 'y': -6.35, 'id': 'SDO', 'label': 'SDO'}, {'x': 3.81, 'y': -6.35, 'id': 'SDI', 'label': 'SDI'}, {'x': 6.35, 'y': -6.35, 'id': 'CS', 'label': 'CS'}, {'x': 8.89, 'y': -6.35, 'id': 'INT', 'label': 'INT'}]}], 'other_th': [], 'smd': [{'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -6.03, 'y': -3.175, 'dx': 1.24, 'dy': 1.5}, {'x': -4.13, 'y': -3.175, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -5.903, 'y': -1.3, 'dx': 0.55, 'dy': 1.2}, {'x': -4.953, 'y': -1.3, 'dx': 0.55, 'dy': 1.2}, {'x': -4.003, 'y': -1.3, 'dx': 0.55, 'dy': 1.2}, {'x': -4.003, 'y': 1.3, 'dx': 0.55, 'dy': 1.2}, {'x': -5.903, 'y': 1.3, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.522, 'y': 3.556, 'dx': 1.24, 'dy': 1.5}, {'x': -3.622, 'y': 3.556, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -2.54, 'y': 1.129, 'dx': 1.0, 'dy': 1.075}, {'x': -2.54, 'y': -0.571, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 5.872, 'y': 1.69, 'dx': 0.45, 'dy': 0.9}, {'x': 5.872, 'y': 3.39, 'dx': 0.45, 'dy': 0.9}, {'x': 4.972, 'y': 1.69, 'dx': 0.45, 'dy': 0.9}, {'x': 4.172, 'y': 1.69, 'dx': 0.45, 'dy': 0.9}, {'x': 3.272, 'y': 1.69, 'dx': 0.45, 'dy': 0.9}, {'x': 3.272, 'y': 3.39, 'dx': 0.45, 'dy': 0.9}, {'x': 4.972, 'y': 3.39, 'dx': 0.45, 'dy': 0.9}, {'x': 4.172, 'y': 3.39, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 5.091, 'y': -2.147, 'dx': 0.5, 'dy': 0.5}, {'x': 5.091, 'y': -1.397, 'dx': 0.5, 'dy': 0.4}, {'x': 5.091, 'y': -0.647, 'dx': 0.5, 'dy': 0.5}, {'x': 3.291, 'y': -0.647, 'dx': 0.5, 'dy': 0.5}, {'x': 3.291, 'y': -1.397, 'dx': 0.5, 'dy': 0.4}, {'x': 3.291, 'y': -2.147, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 7.519, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.519, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.519, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.519, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 11.419, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 11.419, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.519, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.519, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.419, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.419, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -11.557, 'y': -4.636, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 6.985, 'y': 7.404, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -9.894, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}, {'x': -8.394, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -7.112, 'y': 4.406, 'dx': 1.0, 'dy': 1.075}, {'x': -7.112, 'y': 2.706, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 0.598, 'y': -2.464, 'dx': 1.075, 'dy': 1.0}, {'x': 2.298, 'y': -2.464, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D2', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 1.88, 'y': 4.115, 'dx': 1.35, 'dy': 0.8}, {'x': -0.66, 'y': 4.115, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 0.977, 'y': 2.286, 'dx': 1.075, 'dy': 1.0}, {'x': -0.723, 'y': 2.286, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'U$2', 'value': 'LPS2X_LPS22', 'package': 'HLGA-10L-2X2MM', 'pads': [{'x': 0.0, 'y': 0.762, 'dx': 0.275, 'dy': 0.3}, {'x': 0.0, 'y': -0.762, 'dx': 0.275, 'dy': 0.3}, {'x': -0.5, 'y': 0.762, 'dx': 0.275, 'dy': 0.3}, {'x': 0.5, 'y': 0.762, 'dx': 0.275, 'dy': 0.3}, {'x': -0.5, 'y': -0.762, 'dx': 0.275, 'dy': 0.3}, {'x': 0.5, 'y': -0.762, 'dx': 0.275, 'dy': 0.3}, {'x': -0.762, 'y': 0.25, 'dx': 0.3, 'dy': 0.275}, {'x': 0.762, 'y': 0.25, 'dx': 0.3, 'dy': 0.275}, {'x': -0.762, 'y': -0.25, 'dx': 0.3, 'dy': 0.275}, {'x': 0.762, 'y': -0.25, 'dx': 0.3, 'dy': 0.275}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U$2', 'regulator': 'U2'}, anchored=['3Vo', 'CS', 'GND', 'INT', 'SCK', 'SDI', 'SDO', 'VIN'])
kit.export()
