"""Mini GPS PA1010D (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit PA1010D Mini GPS.brd. Components are simplified boxes. Header pins are drawn fitted. The second header (JP2, unlabelled on the board) is drawn but not listed."""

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
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 2.5}, {'x': 10.16, 'y': 10.16, 'drill': 2.5}, {'x': -10.16, 'y': -10.16, 'drill': 2.5}, {'x': 10.16, 'y': -10.16, 'drill': 2.5}, {'x': 0.0, 'y': 0.762, 'drill': 3.0}, {'x': 0.0, 'y': 0.0, 'drill': 1.5}, {'x': 0.0, 'y': 0.0, 'drill': 1.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -6.35, 'y': -10.16, 'id': 'VIN', 'label': 'VIN'}, {'x': -3.81, 'y': -10.16, 'id': '3Vo', 'label': '3Vo'}, {'x': -1.27, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -10.16, 'id': 'SDA', 'label': 'SDA'}, {'x': 6.35, 'y': -10.16, 'id': 'Rst', 'label': 'Rst'}]}], 'other_th': [(-6.35, 10.16), (-3.81, 10.16), (-1.27, 10.16), (1.27, 10.16), (3.81, 10.16), (6.35, 10.16)], 'smd': [{'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.557, 'y': -6.792, 'dx': 1.5, 'dy': 1.24}, {'x': -11.557, 'y': -4.892, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.047, 'y': -5.273, 'dx': 1.2, 'dy': 0.55}, {'x': -9.047, 'y': -6.223, 'dx': 1.2, 'dy': 0.55}, {'x': -9.047, 'y': -7.173, 'dx': 1.2, 'dy': 0.55}, {'x': -6.447, 'y': -7.173, 'dx': 1.2, 'dy': 0.55}, {'x': -6.447, 'y': -5.273, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -2.794, 'y': -7.3, 'dx': 1.5, 'dy': 1.24}, {'x': -2.794, 'y': -5.4, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -6.897, 'y': -3.81, 'dx': 1.075, 'dy': 1.0}, {'x': -8.597, 'y': -3.81, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 9.564, 'y': 4.161, 'dx': 0.9, 'dy': 0.45}, {'x': 11.264, 'y': 4.161, 'dx': 0.9, 'dy': 0.45}, {'x': 9.564, 'y': 5.061, 'dx': 0.9, 'dy': 0.45}, {'x': 9.564, 'y': 5.861, 'dx': 0.9, 'dy': 0.45}, {'x': 9.564, 'y': 6.761, 'dx': 0.9, 'dy': 0.45}, {'x': 11.264, 'y': 6.761, 'dx': 0.9, 'dy': 0.45}, {'x': 11.264, 'y': 5.061, 'dx': 0.9, 'dy': 0.45}, {'x': 11.264, 'y': 5.861, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'Q2', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 7.504, 'y': 6.489, 'dx': 0.5, 'dy': 0.5}, {'x': 7.504, 'y': 7.239, 'dx': 0.5, 'dy': 0.4}, {'x': 7.504, 'y': 7.989, 'dx': 0.5, 'dy': 0.5}, {'x': 5.704, 'y': 7.989, 'dx': 0.5, 'dy': 0.5}, {'x': 5.704, 'y': 7.239, 'dx': 0.5, 'dy': 0.4}, {'x': 5.704, 'y': 6.489, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -7.646, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -7.646, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -11.546, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -11.546, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 11.557, 'y': -7.302, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -7.62, 'y': 11.849, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -8.878, 'y': 5.08, 'dx': 0.8, 'dy': 0.8}, {'x': -7.378, 'y': 5.08, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'X1', 'value': 'GPS_PA1010D', 'package': 'GPS_PA1010D', 'pads': [{'x': -4.75, 'y': 4.612, 'dx': 1.2, 'dy': 0.8}, {'x': -4.75, 'y': 3.012, 'dx': 1.2, 'dy': 0.8}, {'x': -4.75, 'y': 1.412, 'dx': 1.2, 'dy': 0.8}, {'x': -4.75, 'y': -1.488, 'dx': 1.2, 'dy': 0.8}, {'x': -4.75, 'y': -3.088, 'dx': 1.2, 'dy': 0.8}, {'x': 4.75, 'y': 4.612, 'dx': 1.2, 'dy': 0.8}, {'x': 4.75, 'y': 3.012, 'dx': 1.2, 'dy': 0.8}, {'x': 4.75, 'y': 1.412, 'dx': 1.2, 'dy': 0.8}, {'x': 4.75, 'y': -1.488, 'dx': 1.2, 'dy': 0.8}, {'x': 4.75, 'y': -3.088, 'dx': 1.2, 'dy': 0.8}]}, {'name': 'D2', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 1.905, 'y': 7.239, 'dx': 1.35, 'dy': 0.8}, {'x': -0.635, 'y': 7.239, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'D3', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -8.878, 'y': 6.223, 'dx': 0.8, 'dy': 0.8}, {'x': -7.378, 'y': 6.223, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R1', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': -10.072, 'y': 7.015, 'dx': 0.9, 'dy': 0.45}, {'x': -11.772, 'y': 7.015, 'dx': 0.9, 'dy': 0.45}, {'x': -10.072, 'y': 6.115, 'dx': 0.9, 'dy': 0.45}, {'x': -10.072, 'y': 5.315, 'dx': 0.9, 'dy': 0.45}, {'x': -10.072, 'y': 4.415, 'dx': 0.9, 'dy': 0.45}, {'x': -11.772, 'y': 4.415, 'dx': 0.9, 'dy': 0.45}, {'x': -11.772, 'y': 6.115, 'dx': 0.9, 'dy': 0.45}, {'x': -11.772, 'y': 5.315, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'FB1', 'value': 'FERRITE', 'package': '0805-NO', 'pads': [{'x': -4.699, 'y': -5.4, 'dx': 1.5, 'dy': 1.24}, {'x': -4.699, 'y': -7.3, 'dx': 1.5, 'dy': 1.24}]}], 'main': 'X1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'gps': 'X1', 'regulator': 'U2'}, anchored=['3Vo', 'GND', 'Rst', 'SCL', 'SDA', 'VIN'])
kit.export()
