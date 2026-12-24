"""ICM-20948 9-DoF IMU (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the chip and connector positions come from Adafruit's Eagle file Adafruit ICM20948.brd in Adafruit-ICM20948-PCB. Chips are simplified boxes. Header pins are drawn fitted. Pad 3 of the second header is marked G on the silkscreen; the guide does not name it, so it is drawn and not listed."""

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
g = {'width': 25.4, 'height': 17.78, 'holes': [{'x': -10.16, 'y': 6.35, 'drill': 2.5}, {'x': 10.16, 'y': 6.35, 'drill': 2.5}, {'x': -10.16, 'y': -6.35, 'drill': 2.5}, {'x': 10.16, 'y': -6.35, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -6.35, 'y': -6.35, 'id': 'VIN', 'label': 'VIN'}, {'x': -3.81, 'y': -6.35, 'id': '1V8', 'label': '1V8'}, {'x': -1.27, 'y': -6.35, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -6.35, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -6.35, 'id': 'SDA', 'label': 'SDA'}, {'x': 6.35, 'y': -6.35, 'id': 'INT', 'label': 'INT'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': 6.35, 'y': 6.35, 'id': 'CS', 'label': 'CS'}, {'x': 3.81, 'y': 6.35, 'id': 'SDO', 'label': 'SDO'}, {'x': -1.27, 'y': 6.35, 'id': 'AC', 'label': 'AC'}, {'x': -3.81, 'y': 6.35, 'id': 'AD', 'label': 'AD'}, {'x': -6.35, 'y': 6.35, 'id': 'FS', 'label': 'FS'}]}], 'other_th': [(1.27, 6.35)], 'smd': [{'name': 'U$21', 'value': 'MPU-9250_ICM20948', 'package': 'QFN24_3MM_NOEP', 'pads': [{'x': 1.373, 'y': -1.0, 'dx': 0.55, 'dy': 0.2}, {'x': 0.873, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': 0.473, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': 0.073, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -0.327, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -0.727, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -1.127, 'y': -1.5, 'dx': 0.2, 'dy': 0.55}, {'x': 1.373, 'y': -0.6, 'dx': 0.55, 'dy': 0.2}, {'x': 1.373, 'y': -0.2, 'dx': 0.55, 'dy': 0.2}, {'x': 1.373, 'y': 0.2, 'dx': 0.55, 'dy': 0.2}, {'x': 1.373, 'y': 0.6, 'dx': 0.55, 'dy': 0.2}, {'x': 1.373, 'y': 1.0, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': -1.0, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': -0.6, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': -0.2, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': 0.2, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': 0.6, 'dx': 0.55, 'dy': 0.2}, {'x': -1.627, 'y': 1.0, 'dx': 0.55, 'dy': 0.2}, {'x': 0.073, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}, {'x': 0.473, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}, {'x': 0.873, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -0.327, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -0.727, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}, {'x': -1.127, 'y': 1.5, 'dx': 0.2, 'dy': 0.55}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -0.826, 'y': 3.124, 'dx': 1.075, 'dy': 1.0}, {'x': -2.526, 'y': 3.124, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R2', 'value': '4.7K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 5.625, 'y': 4.348, 'dx': 0.9, 'dy': 0.45}, {'x': 3.925, 'y': 4.348, 'dx': 0.9, 'dy': 0.45}, {'x': 5.625, 'y': 3.448, 'dx': 0.9, 'dy': 0.45}, {'x': 5.625, 'y': 2.648, 'dx': 0.9, 'dy': 0.45}, {'x': 5.625, 'y': 1.748, 'dx': 0.9, 'dy': 0.45}, {'x': 3.925, 'y': 1.748, 'dx': 0.9, 'dy': 0.45}, {'x': 3.925, 'y': 3.448, 'dx': 0.9, 'dy': 0.45}, {'x': 3.925, 'y': 2.648, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.046, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}, {'x': -5.146, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U1', 'value': 'MIC5225-1.8V', 'package': 'SOT23-5', 'pads': [{'x': -6.157, 'y': -1.554, 'dx': 0.55, 'dy': 1.2}, {'x': -5.207, 'y': -1.554, 'dx': 0.55, 'dy': 1.2}, {'x': -4.257, 'y': -1.554, 'dx': 0.55, 'dy': 1.2}, {'x': -4.257, 'y': 1.046, 'dx': 0.55, 'dy': 1.2}, {'x': -6.157, 'y': 1.046, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.776, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}, {'x': -3.876, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -2.921, 'y': 0.659, 'dx': 1.0, 'dy': 1.075}, {'x': -2.921, 'y': -1.041, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 4.23, 'y': -3.078, 'dx': 0.9, 'dy': 0.45}, {'x': 5.93, 'y': -3.078, 'dx': 0.9, 'dy': 0.45}, {'x': 4.23, 'y': -2.178, 'dx': 0.9, 'dy': 0.45}, {'x': 4.23, 'y': -1.378, 'dx': 0.9, 'dy': 0.45}, {'x': 4.23, 'y': -0.478, 'dx': 0.9, 'dy': 0.45}, {'x': 5.93, 'y': -0.478, 'dx': 0.9, 'dy': 0.45}, {'x': 5.93, 'y': -2.178, 'dx': 0.9, 'dy': 0.45}, {'x': 5.93, 'y': -1.378, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -11.049, 'y': 0.191, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 10.922, 'y': 0.038, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -9.894, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}, {'x': -8.394, 'y': 3.683, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R4', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -7.239, 'y': 4.406, 'dx': 1.0, 'dy': 1.075}, {'x': -7.239, 'y': 2.706, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 1.386, 'y': -2.425, 'dx': 0.5, 'dy': 0.5}, {'x': 1.386, 'y': -3.175, 'dx': 0.5, 'dy': 0.4}, {'x': 1.386, 'y': -3.925, 'dx': 0.5, 'dy': 0.5}, {'x': 3.186, 'y': -3.925, 'dx': 0.5, 'dy': 0.5}, {'x': 3.186, 'y': -3.175, 'dx': 0.5, 'dy': 0.4}, {'x': 3.186, 'y': -2.425, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 2.932, 'y': 2.552, 'dx': 0.5, 'dy': 0.5}, {'x': 2.932, 'y': 3.302, 'dx': 0.5, 'dy': 0.4}, {'x': 2.932, 'y': 4.052, 'dx': 0.5, 'dy': 0.5}, {'x': 1.132, 'y': 4.052, 'dx': 0.5, 'dy': 0.5}, {'x': 1.132, 'y': 3.302, 'dx': 0.5, 'dy': 0.4}, {'x': 1.132, 'y': 2.552, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'D2', 'value': '1n4148', 'package': 'SOD-323_MINI', 'pads': [{'x': 7.049, 'y': 4.626, 'dx': 0.8, 'dy': 0.9}, {'x': 7.049, 'y': 2.486, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -3.453, 'y': -3.683, 'dx': 1.075, 'dy': 1.0}, {'x': -1.753, 'y': -3.683, 'dx': 1.075, 'dy': 1.0}]}], 'main': 'U$21'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'imu': 'U$21', 'reg': 'U1', 'qt': 'CONN3'}, anchored=['1V8', 'AC', 'AD', 'CS', 'FS', 'GND', 'INT', 'SCL', 'SDA', 'SDO', 'VIN'])
kit.export()
