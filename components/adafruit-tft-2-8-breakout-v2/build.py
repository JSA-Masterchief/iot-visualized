"""2.8 in TFT touch breakout v2 (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 2.8 TFT Breakout v2.brd. Components are simplified boxes. Header pins are drawn fitted. The 20-pin header JP1 is labelled for the 8-bit side; the unlabelled header JP2 (SPI side) is drawn but not listed."""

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
g = {'width': 62.484, 'height': 81.28, 'holes': [{'x': -28.575, 'y': -38.1, 'drill': 3.0}, {'x': 28.575, 'y': -38.1, 'drill': 3.0}, {'x': -28.575, 'y': 38.1, 'drill': 3.0}, {'x': 28.575, 'y': 38.1, 'drill': 3.0}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': 24.13, 'y': 38.1, 'id': 'GND', 'label': 'GND'}, {'x': 21.59, 'y': 38.1, 'id': '3M5V', 'label': '3-5V'}, {'x': 19.05, 'y': 38.1, 'id': 'CS', 'label': 'CS'}, {'x': 16.51, 'y': 38.1, 'id': 'C_D', 'label': 'C/D'}, {'x': 13.97, 'y': 38.1, 'id': 'WR', 'label': 'WR'}, {'x': 11.43, 'y': 38.1, 'id': 'RD', 'label': 'RD'}, {'x': 8.89, 'y': 38.1, 'id': 'RST', 'label': 'RST'}, {'x': 6.35, 'y': 38.1, 'id': 'Backlite', 'label': 'Backlite'}, {'x': 3.81, 'y': 38.1, 'id': 'XP', 'label': 'X+'}, {'x': 1.27, 'y': 38.1, 'id': 'YP', 'label': 'Y+'}, {'x': -1.27, 'y': 38.1, 'id': 'XM', 'label': 'X-'}, {'x': -3.81, 'y': 38.1, 'id': 'YM', 'label': 'Y-'}, {'x': -6.35, 'y': 38.1, 'id': 'D0', 'label': 'D0'}, {'x': -8.89, 'y': 38.1, 'id': 'D1', 'label': 'D1'}, {'x': -11.43, 'y': 38.1, 'id': 'D2', 'label': 'D2'}, {'x': -13.97, 'y': 38.1, 'id': 'D3', 'label': 'D3'}, {'x': -16.51, 'y': 38.1, 'id': 'D4', 'label': 'D4'}, {'x': -19.05, 'y': 38.1, 'id': 'D5', 'label': 'D5'}, {'x': -21.59, 'y': 38.1, 'id': 'D6', 'label': 'D6'}, {'x': -24.13, 'y': 38.1, 'id': 'D7', 'label': 'D7'}]}], 'other_th': [(24.13, -38.1), (21.59, -38.1), (19.05, -38.1), (16.51, -38.1), (13.97, -38.1), (11.43, -38.1), (8.89, -38.1), (6.35, -38.1), (3.81, -38.1), (1.27, -38.1), (-1.27, -38.1), (-3.81, -38.1), (-6.35, -38.1), (-8.89, -38.1), (-11.43, -38.1), (-13.97, -38.1), (-16.51, -38.1), (-19.05, -38.1), (-21.59, -38.1), (-24.13, -38.1)], 'smd': [{'name': 'R1', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -13.716, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -13.716, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R2', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -11.684, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -11.684, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -9.652, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -9.652, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R4', 'value': '10', 'package': '0805-NO', 'pads': [{'x': -7.62, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -7.62, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'Q1', 'value': 'MMBT2222', 'package': 'SOT23-BEC', 'pads': [{'x': -16.764, 'y': -3.386, 'dx': 1.0, 'dy': 1.4}, {'x': -17.714, 'y': -1.186, 'dx': 1.0, 'dy': 1.4}, {'x': -15.814, 'y': -1.186, 'dx': 1.0, 'dy': 1.4}]}, {'name': 'R5', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': -17.714, 'y': 1.524, 'dx': 1.3, 'dy': 1.5}, {'x': -15.814, 'y': 1.524, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'IC2', 'value': '74LVC245', 'package': 'SO20W', 'pads': [{'x': 5.969, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 4.699, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 3.429, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 2.159, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': 0.889, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -0.381, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -1.651, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -2.921, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -2.921, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -1.651, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -0.381, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 0.889, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 2.159, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 3.429, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 4.699, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': 5.969, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -4.191, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -5.461, 'y': 23.571, 'dx': 0.66, 'dy': 2.032}, {'x': -4.191, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}, {'x': -5.461, 'y': 13.513, 'dx': 0.66, 'dy': 2.032}]}, {'name': 'IC3', 'value': '74LVC245', 'package': 'SO20W', 'pads': [{'x': 20.955, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 19.685, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 18.415, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 17.145, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 15.875, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 14.605, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 13.335, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 12.065, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 12.065, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 13.335, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 14.605, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 15.875, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 17.145, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 18.415, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 19.685, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 20.955, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 10.795, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 9.525, 'y': 23.317, 'dx': 0.66, 'dy': 2.032}, {'x': 10.795, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}, {'x': 9.525, 'y': 13.259, 'dx': 0.66, 'dy': 2.032}]}, {'name': 'IC1', 'value': 'MIC5225-3.3', 'package': 'SOT23-5L', 'pads': [{'x': 18.608, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 19.558, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 20.508, 'y': -1.046, 'dx': 0.55, 'dy': 1.2}, {'x': 20.508, 'y': 1.554, 'dx': 0.55, 'dy': 1.2}, {'x': 18.608, 'y': 1.554, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'U$9', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 23.622, 'y': -15.494, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$11', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -22.352, 'y': 28.448, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 18.608, 'y': 4.826, 'dx': 1.3, 'dy': 1.5}, {'x': 20.508, 'y': 4.826, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -5.334, 'y': -1.082, 'dx': 1.5, 'dy': 1.3}, {'x': -5.334, 'y': -2.982, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -17.846, 'y': 8.636, 'dx': 1.3, 'dy': 1.5}, {'x': -19.746, 'y': 8.636, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 22.286, 'y': -4.826, 'dx': 1.3, 'dy': 1.5}, {'x': 20.386, 'y': -4.826, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'X1', 'value': '', 'package': 'MICROSD', 'pads': [{'x': -21.922, 'y': 25.254, 'dx': 1.9, 'dy': 1.4}, {'x': -22.822, 'y': 12.054, 'dx': 1.9, 'dy': 1.4}, {'x': -8.822, 'y': 23.654, 'dx': 1.4, 'dy': 1.8}, {'x': -8.822, 'y': 17.654, 'dx': 1.4, 'dy': 1.8}, {'x': -19.022, 'y': 24.354, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 23.254, 'dx': 1.5, 'dy': 0.7}, {'x': -19.422, 'y': 22.154, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 21.054, 'dx': 1.5, 'dy': 0.7}, {'x': -19.422, 'y': 19.954, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 18.854, 'dx': 1.5, 'dy': 0.7}, {'x': -18.622, 'y': 17.754, 'dx': 1.5, 'dy': 0.7}, {'x': -19.022, 'y': 16.654, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 21.656, 'y': -30.988, 'dx': 1.3, 'dy': 1.5}, {'x': 23.556, 'y': -30.988, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'IC4', 'value': 'APX803-SAG', 'package': 'SOT23', 'pads': [{'x': 5.588, 'y': 10.244, 'dx': 1.0, 'dy': 1.4}, {'x': 6.538, 'y': 8.044, 'dx': 1.0, 'dy': 1.4}, {'x': 4.638, 'y': 8.044, 'dx': 1.0, 'dy': 1.4}]}, {'name': 'R6', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 8.382, 'y': 8.956, 'dx': 1.5, 'dy': 1.3}, {'x': 8.382, 'y': 10.856, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R7', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': 7.559, 'y': 27.559, 'dx': 1.3, 'dy': 1.5}, {'x': 9.459, 'y': 27.559, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -21.336, 'y': -10.922, 'dx': 0.762, 'dy': 1.524}, {'x': -23.368, 'y': -10.922, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ2', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -21.336, 'y': -7.112, 'dx': 0.762, 'dy': 1.524}, {'x': -23.368, 'y': -7.112, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -23.368, 'y': -3.175, 'dx': 0.762, 'dy': 1.524}, {'x': -21.336, 'y': -3.175, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ4', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -23.368, 'y': 0.889, 'dx': 0.762, 'dy': 1.524}, {'x': -21.336, 'y': 0.889, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'R8', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -22.479, 'y': -28.382, 'dx': 1.5, 'dy': 1.3}, {'x': -22.479, 'y': -26.482, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R9', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -20.066, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}, {'x': -20.066, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R10', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -14.859, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}, {'x': -14.859, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R11', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -17.526, 'y': -27.117, 'dx': 1.5, 'dy': 1.3}, {'x': -17.526, 'y': -29.017, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R12', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 7.747, 'y': 24.445, 'dx': 1.5, 'dy': 1.3}, {'x': 7.747, 'y': 22.545, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'U$23', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -16.002, 'y': -7.874, 'dx': 1.0, 'dy': 1.0}]}], 'main': 'IC2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'panel_level': 'IC2', 'sd_socket': 'X1', 'reset': 'IC4'}, anchored=['3M5V', 'Backlite', 'CS', 'C_D', 'D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'GND', 'RD', 'RST', 'WR', 'XM', 'XP', 'YM', 'YP'])
kit.export()
