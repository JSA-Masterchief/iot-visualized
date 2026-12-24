"""2.7 in Tri-Color eInk display breakout. Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 2.7in Tri-Color eInk Display.brd. Components are simplified boxes. Header pins are drawn fitted. The 2.7 in guide says the pinouts are identical to the 2.13 in breakout. The product page variant (with SRAM) is the one modelled here."""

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
g = {'width': 72.4, 'height': 56.388, 'holes': [{'x': 33.66, 'y': -25.654, 'drill': 2.5}, {'x': -33.65, 'y': -25.654, 'drill': 2.5}, {'x': 33.66, 'y': 25.654, 'drill': 2.5}, {'x': -33.65, 'y': 25.654, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 15.245, 'y': -25.654, 'id': 'VIN', 'label': 'VIN'}, {'x': 12.705, 'y': -25.654, 'id': '3V3', 'label': '3V3'}, {'x': 10.165, 'y': -25.654, 'id': 'GND', 'label': 'GND'}, {'x': 7.625, 'y': -25.654, 'id': 'SCK', 'label': 'SCK'}, {'x': 5.085, 'y': -25.654, 'id': 'MISO', 'label': 'MISO'}, {'x': 2.545, 'y': -25.654, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 0.005, 'y': -25.654, 'id': 'ECS', 'label': 'ECS'}, {'x': -2.535, 'y': -25.654, 'id': 'D_C', 'label': 'D/C'}, {'x': -5.075, 'y': -25.654, 'id': 'SRCS', 'label': 'SRCS'}, {'x': -7.615, 'y': -25.654, 'id': 'SDCS', 'label': 'SDCS'}, {'x': -10.155, 'y': -25.654, 'id': 'RST', 'label': 'RST'}, {'x': -12.695, 'y': -25.654, 'id': 'BUSY', 'label': 'BUSY'}, {'x': -15.235, 'y': -25.654, 'id': 'ENA', 'label': 'ENA'}]}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -31.793, 'y': 14.471, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -21.854, 'y': -8.176, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C15', 'value': '10uF/10V+', 'package': '0805-NO', 'pads': [{'x': 3.684, 'y': 3.153, 'dx': 1.5, 'dy': 1.24}, {'x': 3.684, 'y': 5.053, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C16', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 14.383, 'y': 4.028, 'dx': 1.24, 'dy': 1.5}, {'x': 16.283, 'y': 4.028, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 7.863, 'y': -4.2, 'dx': 1.2, 'dy': 0.55}, {'x': 7.863, 'y': -3.25, 'dx': 1.2, 'dy': 0.55}, {'x': 7.863, 'y': -2.3, 'dx': 1.2, 'dy': 0.55}, {'x': 5.263, 'y': -2.3, 'dx': 1.2, 'dy': 0.55}, {'x': 5.263, 'y': -4.2, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C20', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 9.928, 'y': -4.327, 'dx': 1.5, 'dy': 1.24}, {'x': 9.928, 'y': -2.427, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C21', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 3.317, 'y': -4.2, 'dx': 1.5, 'dy': 1.24}, {'x': 3.317, 'y': -2.3, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U4', 'value': '23K256-I/SN', 'package': 'SOIC8_150MIL', 'pads': [{'x': -3.598, 'y': -5.609, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -5.609, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -6.879, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -4.339, 'dx': 2.2, 'dy': 0.6}, {'x': -3.598, 'y': -3.069, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -6.879, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -4.339, 'dx': 2.2, 'dy': 0.6}, {'x': -8.798, 'y': -3.069, 'dx': 2.2, 'dy': 0.6}]}, {'name': 'C1', 'value': '1uF', 'package': '0805_10MGAP', 'pads': [{'x': -11.35, 'y': -5.701, 'dx': 1.5, 'dy': 1.2}, {'x': -11.35, 'y': -7.801, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'X1', 'value': 'MICROSD', 'package': 'MICROSD', 'pads': [{'x': -32.576, 'y': 9.418, 'dx': 1.9, 'dy': 1.4}, {'x': -33.476, 'y': -3.782, 'dx': 1.9, 'dy': 1.4}, {'x': -19.476, 'y': 7.818, 'dx': 1.4, 'dy': 1.8}, {'x': -19.476, 'y': 1.818, 'dx': 1.4, 'dy': 1.8}, {'x': -29.676, 'y': 8.518, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 7.418, 'dx': 1.5, 'dy': 0.7}, {'x': -30.076, 'y': 6.318, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 5.218, 'dx': 1.5, 'dy': 0.7}, {'x': -30.076, 'y': 4.118, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 3.018, 'dx': 1.5, 'dy': 0.7}, {'x': -29.276, 'y': 1.918, 'dx': 1.5, 'dy': 0.7}, {'x': -29.676, 'y': 0.818, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 24.897, 'y': 9.525, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R2', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -6.98, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -6.98, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R3', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -4.44, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -4.44, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -9.652, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -9.652, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C22', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -13.462, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -13.462, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C23', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -15.367, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -15.367, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C24', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -17.272, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -17.272, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 11.623, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}, {'x': 9.723, 'y': 2.921, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 2.103, 'y': 7.112, 'dx': 1.24, 'dy': 1.5}, {'x': 4.003, 'y': 7.112, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D2', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 3.362, 'y': 11.176, 'dx': 1.4, 'dy': 1.4}, {'x': 7.062, 'y': 11.176, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'D1', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 5.284, 'y': 9.144, 'dx': 1.4, 'dy': 1.4}, {'x': 1.584, 'y': 9.144, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'C5', 'value': '4.7uF/25V', 'package': '0805-NO', 'pads': [{'x': 8.956, 'y': 9.144, 'dx': 1.24, 'dy': 1.5}, {'x': 7.056, 'y': 9.144, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D3', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 10.8, 'y': 5.389, 'dx': 1.4, 'dy': 1.4}, {'x': 10.8, 'y': 9.089, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'L1', 'value': '10uH', 'package': 'INDUCTOR_4X4MM_NR401', 'pads': [{'x': 8.644, 'y': 5.842, 'dx': 1.2, 'dy': 3.7}, {'x': 5.844, 'y': 5.842, 'dx': 1.2, 'dy': 3.7}]}, {'name': 'R4', 'value': '0.47ohm', 'package': '0805_10MGAP', 'pads': [{'x': 16.769, 'y': 6.57, 'dx': 1.5, 'dy': 1.2}, {'x': 16.769, 'y': 8.67, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'Q5', 'value': 'IRLML0100', 'package': 'SOT23-3', 'pads': [{'x': 14.467, 'y': 8.575, 'dx': 0.9, 'dy': 0.8}, {'x': 14.467, 'y': 10.475, 'dx': 0.9, 'dy': 0.8}, {'x': 12.367, 'y': 9.525, 'dx': 0.9, 'dy': 0.8}]}, {'name': 'IC1', 'value': '74HCT245DW', 'package': 'SO20W', 'pads': [{'x': -11.12, 'y': 10.668, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 9.398, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 8.128, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 6.858, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 5.588, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 4.318, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 3.048, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 3.048, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 4.318, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 5.588, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 6.858, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 8.128, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 9.398, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 10.668, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': 0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -11.12, 'y': -0.762, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': 0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -1.062, 'y': -0.762, 'dx': 2.032, 'dy': 0.66}]}, {'name': 'R5', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': 0.64, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': 0.64, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R6', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -9.52, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -9.52, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R1', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -14.6, 'y': -10.729, 'dx': 1.5, 'dy': 1.24}, {'x': -14.6, 'y': -8.829, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C6', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 12.517, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}, {'x': 14.417, 'y': 6.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C7', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 8.072, 'y': -11.557, 'dx': 1.24, 'dy': 1.5}, {'x': 9.972, 'y': -11.557, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R7', 'value': 'DNP', 'package': '0805_10MGAP', 'pads': [{'x': 18.801, 'y': 6.57, 'dx': 1.5, 'dy': 1.2}, {'x': 18.801, 'y': 8.67, 'dx': 1.5, 'dy': 1.2}]}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'ram': 'U4', 'sd_socket': 'X1', 'regulator': 'U2', 'buffer': 'IC1'}, anchored=['3V3', 'BUSY', 'D_C', 'ECS', 'ENA', 'GND', 'MISO', 'MOSI', 'RST', 'SCK', 'SDCS', 'SRCS', 'VIN'])
kit.export()
