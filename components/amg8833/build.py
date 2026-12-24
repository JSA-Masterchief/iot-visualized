"""AMG8833 8x8 thermal camera (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the chip and connector positions come from Adafruit's Eagle file Adafruit AMG8833.brd in Adafruit-AMG8833-Breakout-PCB. Chips are simplified boxes. Header pins are drawn fitted. The top header strip (JP2) is drawn and not listed: the guide says it is mechanical only."""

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
            if e["name"] == g["main"] and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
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
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 2.5}, {'x': 10.16, 'y': 10.16, 'drill': 2.5}, {'x': -10.16, 'y': -10.16, 'drill': 2.5}, {'x': 10.16, 'y': -10.16, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -6.35, 'y': -10.16, 'id': 'VIN', 'label': 'VIN'}, {'x': -3.81, 'y': -10.16, 'id': '3Vo', 'label': '3Vo'}, {'x': -1.27, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -10.16, 'id': 'SDA', 'label': 'SDA'}, {'x': 6.35, 'y': -10.16, 'id': 'INT', 'label': 'INT'}]}], 'other_th': [(-6.35, 10.16), (-3.81, 10.16), (-1.27, 10.16), (1.27, 10.16), (3.81, 10.16), (6.35, 10.16)], 'smd': [{'name': 'U1', 'value': 'AMG8833', 'package': 'AMG8833', 'pads': [{'x': -3.05, 'y': 4.23, 'dx': 2.6, 'dy': 0.8}, {'x': -3.05, 'y': -6.77, 'dx': 2.6, 'dy': 0.8}, {'x': 3.05, 'y': 4.23, 'dx': 2.6, 'dy': 0.8}, {'x': 2.55, 'y': -6.77, 'dx': 3.6, 'dy': 0.8}, {'x': 3.05, 'y': -3.81, 'dx': 2.6, 'dy': 0.7}, {'x': 3.05, 'y': -2.54, 'dx': 2.6, 'dy': 0.7}, {'x': 3.05, 'y': -1.27, 'dx': 2.6, 'dy': 0.7}, {'x': 3.05, 'y': 0.0, 'dx': 2.6, 'dy': 0.7}, {'x': 3.05, 'y': 1.27, 'dx': 2.6, 'dy': 0.7}, {'x': -3.05, 'y': 1.27, 'dx': 2.6, 'dy': 0.7}, {'x': -3.05, 'y': 0.0, 'dx': 2.6, 'dy': 0.7}, {'x': -3.05, 'y': -1.27, 'dx': 2.6, 'dy': 0.7}, {'x': -3.05, 'y': -2.54, 'dx': 2.6, 'dy': 0.7}, {'x': -3.05, 'y': -3.81, 'dx': 2.6, 'dy': 0.7}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -0.95, 'y': 5.842, 'dx': 1.24, 'dy': 1.5}, {'x': 0.95, 'y': 5.842, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C2', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': -5.334, 'y': -1.358, 'dx': 1.0, 'dy': 1.075}, {'x': -5.334, 'y': 0.342, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C3', 'value': '2.2uF', 'package': '0805-NO', 'pads': [{'x': -5.273, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}, {'x': -7.173, 'y': -3.048, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R2', 'value': '22', 'package': '0603-NO', 'pads': [{'x': -5.334, 'y': 3.39, 'dx': 1.0, 'dy': 1.075}, {'x': -5.334, 'y': 1.69, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 6.819, 'y': -5.461, 'dx': 1.075, 'dy': 1.0}, {'x': 5.119, 'y': -5.461, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R5', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 5.715, 'y': 0.166, 'dx': 1.0, 'dy': 1.075}, {'x': 5.715, 'y': 1.866, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C6', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -2.452, 'y': 5.715, 'dx': 1.075, 'dy': 1.0}, {'x': -4.152, 'y': 5.715, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'C7', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.461, 'y': -6.792, 'dx': 1.5, 'dy': 1.24}, {'x': -5.461, 'y': -4.892, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U3', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -7.209, 'y': -6.538, 'dx': 1.2, 'dy': 0.55}, {'x': -7.209, 'y': -5.588, 'dx': 1.2, 'dy': 0.55}, {'x': -7.209, 'y': -4.638, 'dx': 1.2, 'dy': 0.55}, {'x': -9.809, 'y': -4.638, 'dx': 1.2, 'dy': 0.55}, {'x': -9.809, 'y': -6.538, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.43, 'y': -6.538, 'dx': 1.5, 'dy': 1.24}, {'x': -11.43, 'y': -4.638, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R8', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 9.056, 'y': 4.161, 'dx': 0.9, 'dy': 0.45}, {'x': 10.756, 'y': 4.161, 'dx': 0.9, 'dy': 0.45}, {'x': 9.056, 'y': 5.061, 'dx': 0.9, 'dy': 0.45}, {'x': 9.056, 'y': 5.861, 'dx': 0.9, 'dy': 0.45}, {'x': 9.056, 'y': 6.761, 'dx': 0.9, 'dy': 0.45}, {'x': 10.756, 'y': 6.761, 'dx': 0.9, 'dy': 0.45}, {'x': 10.756, 'y': 5.061, 'dx': 0.9, 'dy': 0.45}, {'x': 10.756, 'y': 5.861, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 6.973, 'y': 4.837, 'dx': 0.5, 'dy': 0.5}, {'x': 6.223, 'y': 4.837, 'dx': 0.4, 'dy': 0.5}, {'x': 5.473, 'y': 4.837, 'dx': 0.5, 'dy': 0.5}, {'x': 5.473, 'y': 3.037, 'dx': 0.5, 'dy': 0.5}, {'x': 6.223, 'y': 3.037, 'dx': 0.4, 'dy': 0.5}, {'x': 6.973, 'y': 3.037, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 11.303, 'y': -6.604, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -11.049, 'y': 6.604, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -9.894, 'y': 4.445, 'dx': 0.8, 'dy': 0.8}, {'x': -8.394, 'y': 4.445, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R9', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -6.858, 'y': 2.96, 'dx': 1.0, 'dy': 1.075}, {'x': -6.858, 'y': 4.66, 'dx': 1.0, 'dy': 1.075}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'grid': 'U1', 'reg': 'U3', 'qt': 'CONN3'}, anchored=['3Vo', 'GND', 'INT', 'SCL', 'SDA', 'VIN'])
kit.export()
