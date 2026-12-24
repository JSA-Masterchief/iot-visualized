"""2.13 in Tri-Color eInk display breakout. Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 2.13in Tri-Color eInk Display.brd. Components are simplified boxes. Header pins are drawn fitted. The header pins are the same on the 2.13 and 2.7 in boards (per the guide). The product page variant (with SRAM) is the one modelled here."""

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
g = {'width': 60.97, 'height': 39.37, 'holes': [{'x': 27.945, 'y': -17.145, 'drill': 2.5}, {'x': -27.935, 'y': -17.145, 'drill': 2.5}, {'x': 27.945, 'y': 17.145, 'drill': 2.5}, {'x': -27.935, 'y': 17.145, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 15.245, 'y': -17.145, 'id': 'VIN', 'label': 'VIN'}, {'x': 12.705, 'y': -17.145, 'id': '3V3', 'label': '3V3'}, {'x': 10.165, 'y': -17.145, 'id': 'GND', 'label': 'GND'}, {'x': 7.625, 'y': -17.145, 'id': 'SCK', 'label': 'SCK'}, {'x': 5.085, 'y': -17.145, 'id': 'MISO', 'label': 'MISO'}, {'x': 2.545, 'y': -17.145, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 0.005, 'y': -17.145, 'id': 'ECS', 'label': 'ECS'}, {'x': -2.535, 'y': -17.145, 'id': 'D_C', 'label': 'D/C'}, {'x': -5.075, 'y': -17.145, 'id': 'SRCS', 'label': 'SRCS'}, {'x': -7.615, 'y': -17.145, 'id': 'SDCS', 'label': 'SDCS'}, {'x': -10.155, 'y': -17.145, 'id': 'RST', 'label': 'RST'}, {'x': -12.695, 'y': -17.145, 'id': 'BUSY', 'label': 'BUSY'}, {'x': -15.235, 'y': -17.145, 'id': 'ENA', 'label': 'ENA'}]}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -29.126, 'y': 13.582, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -23.886, 'y': -16.939, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C15', 'value': '10uF/10V+', 'package': '0805-NO', 'pads': [{'x': 3.557, 'y': 0.105, 'dx': 1.5, 'dy': 1.24}, {'x': 3.557, 'y': 2.005, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C16', 'value': 'VSH2', 'package': '0805-NO', 'pads': [{'x': 11.97, 'y': 2.25, 'dx': 1.24, 'dy': 1.5}, {'x': 13.87, 'y': 2.25, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': 13.832, 'y': -13.471, 'dx': 1.2, 'dy': 0.55}, {'x': 13.832, 'y': -12.521, 'dx': 1.2, 'dy': 0.55}, {'x': 13.832, 'y': -11.571, 'dx': 1.2, 'dy': 0.55}, {'x': 11.232, 'y': -11.571, 'dx': 1.2, 'dy': 0.55}, {'x': 11.232, 'y': -13.471, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C20', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 16.151, 'y': -13.471, 'dx': 1.5, 'dy': 1.24}, {'x': 16.151, 'y': -11.571, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C21', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 9.286, 'y': -13.471, 'dx': 1.5, 'dy': 1.24}, {'x': 9.286, 'y': -11.571, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U4', 'value': '23K640-I/SN', 'package': 'SOIC8_150MIL', 'pads': [{'x': -4.233, 'y': -7.895, 'dx': 2.2, 'dy': 0.6}, {'x': -9.433, 'y': -7.895, 'dx': 2.2, 'dy': 0.6}, {'x': -4.233, 'y': -9.165, 'dx': 2.2, 'dy': 0.6}, {'x': -4.233, 'y': -6.625, 'dx': 2.2, 'dy': 0.6}, {'x': -4.233, 'y': -5.355, 'dx': 2.2, 'dy': 0.6}, {'x': -9.433, 'y': -9.165, 'dx': 2.2, 'dy': 0.6}, {'x': -9.433, 'y': -6.625, 'dx': 2.2, 'dy': 0.6}, {'x': -9.433, 'y': -5.355, 'dx': 2.2, 'dy': 0.6}]}, {'name': 'C1', 'value': '1uF', 'package': '0805_10MGAP', 'pads': [{'x': -11.985, 'y': -7.987, 'dx': 1.5, 'dy': 1.2}, {'x': -11.985, 'y': -10.087, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'X1', 'value': 'MICROSD', 'package': 'MICROSD', 'pads': [{'x': -28.131, 'y': 7.132, 'dx': 1.9, 'dy': 1.4}, {'x': -29.031, 'y': -6.068, 'dx': 1.9, 'dy': 1.4}, {'x': -15.031, 'y': 5.532, 'dx': 1.4, 'dy': 1.8}, {'x': -15.031, 'y': -0.468, 'dx': 1.4, 'dy': 1.8}, {'x': -25.231, 'y': 6.232, 'dx': 1.5, 'dy': 0.7}, {'x': -25.231, 'y': 5.132, 'dx': 1.5, 'dy': 0.7}, {'x': -25.631, 'y': 4.032, 'dx': 1.5, 'dy': 0.7}, {'x': -25.231, 'y': 2.932, 'dx': 1.5, 'dy': 0.7}, {'x': -25.631, 'y': 1.832, 'dx': 1.5, 'dy': 0.7}, {'x': -25.231, 'y': 0.732, 'dx': 1.5, 'dy': 0.7}, {'x': -24.831, 'y': -0.368, 'dx': 1.5, 'dy': 0.7}, {'x': -25.231, 'y': -1.468, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 23.246, 'y': 17.018, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R2', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -7.615, 'y': -13.015, 'dx': 1.5, 'dy': 1.24}, {'x': -7.615, 'y': -11.115, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R3', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -5.075, 'y': -13.015, 'dx': 1.5, 'dy': 1.24}, {'x': -5.075, 'y': -11.115, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '1uF/10V', 'package': '0805-NO', 'pads': [{'x': 11.12, 'y': -2.667, 'dx': 1.24, 'dy': 1.5}, {'x': 13.02, 'y': -2.667, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C22', 'value': '1uF/25V', 'package': '0805-NO', 'pads': [{'x': 11.12, 'y': -4.572, 'dx': 1.24, 'dy': 1.5}, {'x': 13.02, 'y': -4.572, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C23', 'value': '1uF/25V', 'package': '0805-NO', 'pads': [{'x': 11.12, 'y': -6.477, 'dx': 1.24, 'dy': 1.5}, {'x': 13.02, 'y': -6.477, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C24', 'value': '.1uF', 'package': '0805-NO', 'pads': [{'x': 11.12, 'y': -8.382, 'dx': 1.24, 'dy': 1.5}, {'x': 13.02, 'y': -8.382, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '1uF/25V', 'package': '0805-NO', 'pads': [{'x': 9.977, 'y': 0.381, 'dx': 1.24, 'dy': 1.5}, {'x': 11.877, 'y': 0.381, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '1uF/25V', 'package': '0805-NO', 'pads': [{'x': 1.468, 'y': 4.826, 'dx': 1.24, 'dy': 1.5}, {'x': 3.368, 'y': 4.826, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D2', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 2.727, 'y': 8.89, 'dx': 1.4, 'dy': 1.4}, {'x': 6.427, 'y': 8.89, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'D1', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 4.649, 'y': 6.858, 'dx': 1.4, 'dy': 1.4}, {'x': 0.949, 'y': 6.858, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'C5', 'value': '4.7uF/25V', 'package': '0805-NO', 'pads': [{'x': 8.321, 'y': 6.858, 'dx': 1.24, 'dy': 1.5}, {'x': 6.421, 'y': 6.858, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D3', 'value': 'MBR0530', 'package': 'SOD-123', 'pads': [{'x': 10.165, 'y': 3.103, 'dx': 1.4, 'dy': 1.4}, {'x': 10.165, 'y': 6.803, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'L1', 'value': '47uH', 'package': 'INDUCTOR_4X4MM_NR401', 'pads': [{'x': 8.009, 'y': 3.556, 'dx': 1.2, 'dy': 3.7}, {'x': 5.209, 'y': 3.556, 'dx': 1.2, 'dy': 3.7}]}, {'name': 'R4', 'value': '.47ohm', 'package': '0805_10MGAP', 'pads': [{'x': 15.499, 'y': 4.792, 'dx': 1.5, 'dy': 1.2}, {'x': 15.499, 'y': 6.892, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'Q5', 'value': 'IRLML0100', 'package': 'SOT23-3', 'pads': [{'x': 13.832, 'y': 6.289, 'dx': 0.9, 'dy': 0.8}, {'x': 13.832, 'y': 8.189, 'dx': 0.9, 'dy': 0.8}, {'x': 11.732, 'y': 7.239, 'dx': 0.9, 'dy': 0.8}]}, {'name': 'IC1', 'value': '74HCT245DW', 'package': 'SO20W', 'pads': [{'x': -11.755, 'y': 8.382, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 7.112, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 5.842, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 4.572, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 3.302, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 2.032, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': 0.762, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': -0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': -0.508, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 0.762, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 2.032, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 3.302, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 4.572, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 5.842, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 7.112, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': 8.382, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': -1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -11.755, 'y': -3.048, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': -1.778, 'dx': 2.032, 'dy': 0.66}, {'x': -1.697, 'y': -3.048, 'dx': 2.032, 'dy': 0.66}]}, {'name': 'R5', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': 0.005, 'y': -13.015, 'dx': 1.5, 'dy': 1.24}, {'x': 0.005, 'y': -11.115, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R6', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -10.155, 'y': -13.015, 'dx': 1.5, 'dy': 1.24}, {'x': -10.155, 'y': -11.115, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R1', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -15.235, 'y': -13.015, 'dx': 1.5, 'dy': 1.24}, {'x': -15.235, 'y': -11.115, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C6', 'value': '1uF/10V', 'package': '0805-NO', 'pads': [{'x': 11.882, 'y': 4.191, 'dx': 1.24, 'dy': 1.5}, {'x': 13.782, 'y': 4.191, 'dx': 1.24, 'dy': 1.5}]}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'ram': 'U4', 'sd_socket': 'X1', 'regulator': 'U2', 'buffer': 'IC1'}, anchored=['3V3', 'BUSY', 'D_C', 'ECS', 'ENA', 'GND', 'MISO', 'MOSI', 'RST', 'SCK', 'SDCS', 'SRCS', 'VIN'])
kit.export()
