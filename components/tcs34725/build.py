"""TCS34725 RGB colour sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit TCS34725.brd. Components are simplified boxes. The guide is from 2013 for the breakout; the product page describes the same sensor with its LED and IR filter. The Eagle file is the breakout board."""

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
g = {'width': 20.32, 'height': 20.32, 'holes': [{'x': -7.62, 'y': 7.62, 'drill': 2.5}, {'x': 7.62, 'y': 7.62, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 7.62, 'y': -8.636, 'id': 'VIN', 'label': 'VIN'}, {'x': 5.08, 'y': -8.636, 'id': 'GND', 'label': 'GND'}, {'x': 2.54, 'y': -8.636, 'id': '3V3', 'label': '3V3'}, {'x': 0.0, 'y': -8.636, 'id': 'SCL', 'label': 'SCL'}, {'x': -2.54, 'y': -8.636, 'id': 'SDA', 'label': 'SDA'}, {'x': -5.08, 'y': -8.636, 'id': 'INT', 'label': 'INT'}, {'x': -7.62, 'y': -8.636, 'id': 'LED', 'label': 'LED'}]}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'TCS34725', 'package': 'TCS3472_FN6', 'pads': [{'x': 1.15, 'y': -0.81, 'dx': 1.2, 'dy': 0.4}, {'x': 1.25, 'y': -0.16, 'dx': 1.0, 'dy': 0.4}, {'x': 1.25, 'y': 0.49, 'dx': 1.0, 'dy': 0.4}, {'x': -0.65, 'y': 0.49, 'dx': 1.0, 'dy': 0.4}, {'x': -0.65, 'y': -0.16, 'dx': 1.0, 'dy': 0.4}, {'x': -0.65, 'y': -0.81, 'dx': 1.0, 'dy': 0.4}]}, {'name': 'C1', 'value': '0.1µF', 'package': '_0805', 'pads': [{'x': 2.066, 'y': -3.11, 'dx': 1.2, 'dy': 1.3}, {'x': 4.098, 'y': -3.11, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'R1', 'value': '10K', 'package': '_0805', 'pads': [{'x': 3.97, 'y': -0.923, 'dx': 1.3, 'dy': 1.2}, {'x': 3.97, 'y': 1.109, 'dx': 1.3, 'dy': 1.2}]}, {'name': 'R2', 'value': '10K', 'package': '_0805', 'pads': [{'x': -3.69, 'y': 3.597, 'dx': 1.2, 'dy': 1.3}, {'x': -1.658, 'y': 3.597, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'Q1', 'value': 'BSS138', 'package': 'SOT23-WIDE', 'pads': [{'x': -2.801, 'y': -5.692, 'dx': 1.0, 'dy': 1.27}, {'x': -3.751, 'y': -3.692, 'dx': 1.0, 'dy': 1.27}, {'x': -1.851, 'y': -3.692, 'dx': 1.0, 'dy': 1.27}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT23-WIDE', 'pads': [{'x': 1.624, 'y': 4.74, 'dx': 1.0, 'dy': 1.27}, {'x': 2.574, 'y': 2.74, 'dx': 1.0, 'dy': 1.27}, {'x': 0.674, 'y': 2.74, 'dx': 1.0, 'dy': 1.27}]}, {'name': 'R3', 'value': '10K', 'package': '_0805', 'pads': [{'x': 0.142, 'y': -3.213, 'dx': 1.3, 'dy': 1.2}, {'x': 0.142, 'y': -5.245, 'dx': 1.3, 'dy': 1.2}]}, {'name': 'R4', 'value': '10K', 'package': '_0805', 'pads': [{'x': 2.451, 'y': -5.287, 'dx': 1.2, 'dy': 1.3}, {'x': 4.483, 'y': -5.287, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'U2', 'value': 'RT9193', 'package': 'SOT23-5', 'pads': [{'x': 8.433, 'y': -2.769, 'dx': 1.2, 'dy': 0.55}, {'x': 8.433, 'y': -1.819, 'dx': 1.2, 'dy': 0.55}, {'x': 8.433, 'y': -0.869, 'dx': 1.2, 'dy': 0.55}, {'x': 5.833, 'y': -0.869, 'dx': 1.2, 'dy': 0.55}, {'x': 5.833, 'y': -2.769, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C3', 'value': '10µF', 'package': '_0805', 'pads': [{'x': 8.657, 'y': -5.169, 'dx': 1.2, 'dy': 1.3}, {'x': 6.625, 'y': -5.169, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'LED1', 'value': '45-21/LK2C-B38452C4CB2/2T', 'package': 'EVERLIGHT_45-21', 'pads': [{'x': -2.919, 'y': 1.552, 'dx': 1.4, 'dy': 1.4}, {'x': -2.919, 'y': -1.348, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'R5', 'value': 'TBD', 'package': '_0805', 'pads': [{'x': -5.745, 'y': 1.871, 'dx': 1.3, 'dy': 1.2}, {'x': -5.745, 'y': -0.161, 'dx': 1.3, 'dy': 1.2}]}, {'name': 'C2', 'value': '10µF', 'package': '_0805', 'pads': [{'x': 6.257, 'y': 1.017, 'dx': 1.2, 'dy': 1.3}, {'x': 8.289, 'y': 1.017, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT23-WIDE', 'pads': [{'x': -8.119, 'y': -3.318, 'dx': 1.27, 'dy': 1.0}, {'x': -6.119, 'y': -2.368, 'dx': 1.27, 'dy': 1.0}, {'x': -6.119, 'y': -4.268, 'dx': 1.27, 'dy': 1.0}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 7.392, 'y': 4.22, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -8.93, 'y': -5.62, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R6', 'value': '10K', 'package': '_0805', 'pads': [{'x': -8.255, 'y': -0.127, 'dx': 1.3, 'dy': 1.2}, {'x': -8.255, 'y': 1.905, 'dx': 1.3, 'dy': 1.2}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'regulator': 'U2', 'white_led': 'LED1'}, anchored=['3V3', 'GND', 'INT', 'LED', 'SCL', 'SDA', 'VIN'])
kit.export()
