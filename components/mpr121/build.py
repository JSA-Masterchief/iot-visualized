"""MPR121 12-key touch sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the chip and connector positions come from Adafruit's Eagle file Adafruit MPR121Q QT.brd in Adafruit-MPR121-PCB. Chips are simplified boxes. Header pins are drawn fitted. The guide's text does not name the electrode pins: the electrode numbers 0 to 11 come from the board file."""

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
g = {'width': 33.02, 'height': 19.177, 'holes': [{'x': -13.97, 'y': -6.922, 'drill': 2.5}, {'x': 13.97, 'y': -6.922, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -7.62, 'y': -6.922, 'id': 'VIN', 'label': 'VIN'}, {'x': -5.08, 'y': -6.922, 'id': '3Vo', 'label': '3Vo'}, {'x': -2.54, 'y': -6.922, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -6.922, 'id': 'SCL', 'label': 'SCL'}, {'x': 2.54, 'y': -6.922, 'id': 'SDA', 'label': 'SDA'}, {'x': 5.08, 'y': -6.922, 'id': 'INT', 'label': 'INT'}, {'x': 7.62, 'y': -6.922, 'id': 'ADDR', 'label': 'ADDR'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -15.24, 'y': 8.319, 'id': 'E11', 'label': '11'}, {'x': -12.7, 'y': 8.319, 'id': 'E10', 'label': '10'}, {'x': -10.16, 'y': 8.319, 'id': 'E9', 'label': '9'}, {'x': -7.62, 'y': 8.319, 'id': 'E8', 'label': '8'}, {'x': -5.08, 'y': 8.319, 'id': 'E7', 'label': '7'}, {'x': -2.54, 'y': 8.319, 'id': 'E6', 'label': '6'}, {'x': 0.0, 'y': 8.319, 'id': 'E5', 'label': '5'}, {'x': 2.54, 'y': 8.319, 'id': 'E4', 'label': '4'}, {'x': 5.08, 'y': 8.319, 'id': 'E3', 'label': '3'}, {'x': 7.62, 'y': 8.319, 'id': 'E2', 'label': '2'}, {'x': 10.16, 'y': 8.319, 'id': 'E1', 'label': '1'}, {'x': 12.7, 'y': 8.319, 'id': 'E0', 'label': '0'}, {'x': 15.24, 'y': 8.319, 'id': 'GND_2', 'label': 'GND'}]}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MPR121', 'package': 'QFN20_3MM_NOTHERMAL', 'pads': [{'x': 1.4, 'y': -0.064, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': 0.336, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': 0.736, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': -0.464, 'dx': 0.7, 'dy': 0.2}, {'x': 1.4, 'y': -0.864, 'dx': 0.7, 'dy': 0.2}, {'x': 0.0, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -0.4, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -0.8, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': 0.4, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': 0.8, 'y': 1.336, 'dx': 0.2, 'dy': 0.7}, {'x': -1.4, 'y': -0.064, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': 0.336, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': 0.736, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': -0.464, 'dx': 0.7, 'dy': 0.2}, {'x': -1.4, 'y': -0.864, 'dx': 0.7, 'dy': 0.2}, {'x': -0.0, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': -0.4, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': -0.8, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': 0.4, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}, {'x': 0.8, 'y': -1.464, 'dx': 0.2, 'dy': 0.7}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 2.769, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}, {'x': 4.469, 'y': -2.667, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R5', 'value': '75K', 'package': '0603-NO', 'pads': [{'x': 4.596, 'y': -0.826, 'dx': 1.075, 'dy': 1.0}, {'x': 2.896, 'y': -0.826, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 4.469, 'y': -4.255, 'dx': 1.075, 'dy': 1.0}, {'x': 2.769, 'y': -4.255, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': 6.096, 'y': -3.989, 'dx': 0.8, 'dy': 0.8}, {'x': 6.096, 'y': -2.489, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R7', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 6.096, 'y': -1.168, 'dx': 1.0, 'dy': 1.075}, {'x': 6.096, 'y': 0.532, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -8.829, 'y': -4.382, 'dx': 1.24, 'dy': 1.5}, {'x': -10.729, 'y': -4.382, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.174, 'y': -0.638, 'dx': 1.2, 'dy': 0.55}, {'x': -9.174, 'y': -1.588, 'dx': 1.2, 'dy': 0.55}, {'x': -9.174, 'y': -2.538, 'dx': 1.2, 'dy': 0.55}, {'x': -6.574, 'y': -2.538, 'dx': 1.2, 'dy': 0.55}, {'x': -6.574, 'y': -0.638, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.686, 'y': 0.952, 'dx': 1.24, 'dy': 1.5}, {'x': -9.586, 'y': 0.952, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -3.214, 'y': -1.461, 'dx': 1.075, 'dy': 1.0}, {'x': -4.914, 'y': -1.461, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R8', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 9.486, 'y': 1.871, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 1.871, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': 0.971, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': 0.171, 'dx': 0.9, 'dy': 0.45}, {'x': 9.486, 'y': -0.729, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': -0.729, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 0.971, 'dx': 0.9, 'dy': 0.45}, {'x': 7.786, 'y': 0.171, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 9.536, 'y': -4.624, 'dx': 0.5, 'dy': 0.5}, {'x': 9.536, 'y': -3.874, 'dx': 0.5, 'dy': 0.4}, {'x': 9.536, 'y': -3.124, 'dx': 0.5, 'dy': 0.5}, {'x': 7.736, 'y': -3.124, 'dx': 0.5, 'dy': 0.5}, {'x': 7.736, 'y': -3.874, 'dx': 0.5, 'dy': 0.4}, {'x': 7.736, 'y': -4.624, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'CONN3', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': 11.329, 'y': -1.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': -0.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': -2.072, 'dx': 1.55, 'dy': 0.6}, {'x': 11.329, 'y': 0.928, 'dx': 1.55, 'dy': 0.6}, {'x': 15.229, 'y': -3.372, 'dx': 1.8, 'dy': 1.2}, {'x': 15.229, 'y': 2.228, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN4', 'value': 'STEMMA_I2C_QT', 'package': 'JST_SH4', 'pads': [{'x': -11.329, 'y': -0.072, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': -1.072, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': 0.928, 'dx': 1.55, 'dy': 0.6}, {'x': -11.329, 'y': -2.072, 'dx': 1.55, 'dy': 0.6}, {'x': -15.229, 'y': 2.228, 'dx': 1.8, 'dy': 1.2}, {'x': -15.229, 'y': -3.371, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.668, 'y': -7.811, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 13.843, 'y': 3.746, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -15.736, 'y': 3.492, 'dx': 0.8, 'dy': 0.8}, {'x': -14.236, 'y': 3.492, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R9', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -9.183, 'y': 2.476, 'dx': 1.075, 'dy': 1.0}, {'x': -10.883, 'y': 2.476, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -2.135, 'y': -4.001, 'dx': 1.075, 'dy': 1.0}, {'x': -3.835, 'y': -4.001, 'dx': 1.075, 'dy': 1.0}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'reg': 'U2', 'qt': 'CONN3'}, anchored=['3Vo', 'ADDR', 'E0', 'E1', 'E10', 'E11', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9', 'GND', 'GND_2', 'INT', 'SCL', 'SDA', 'VIN'])
kit.export()
