"""0.56 in 4-digit 7-segment LED backpack, STEMMA QT (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit 0.56 7-Segment QT.brd. Components are simplified boxes. The Eagle file is this product's board with its two STEMMA QT connectors, so the outline and connectors are exact for this revision."""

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
g = {'width': 50.038, 'height': 26.67, 'holes': [{'x': -21.844, 'y': -11.43, 'drill': 2.0}, {'x': 21.844, 'y': -11.43, 'drill': 2.0}, {'x': -21.844, 'y': 11.43, 'drill': 2.0}, {'x': 21.844, 'y': 11.43, 'drill': 2.0}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': -3.556, 'y': 11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': -1.016, 'y': 11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.524, 'y': 11.43, 'id': 'GND', 'label': '-'}, {'x': 4.064, 'y': 11.43, 'id': 'VCC', 'label': '+'}]}], 'other_th': [(7.62, -7.62), (5.08, -7.62), (2.54, -7.62), (0.0, -7.62), (-2.54, -7.62), (-5.08, -7.62), (-7.62, -7.62), (-7.62, 7.62), (-5.08, 7.62), (-2.54, 7.62), (0.0, 7.62), (2.54, 7.62), (5.08, 7.62), (7.62, 7.62)], 'smd': [{'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 18.542, 'y': -4.66, 'dx': 1.0, 'dy': 1.075}, {'x': 18.542, 'y': -2.96, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 21.805, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}, {'x': 20.105, 'y': -4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'A1', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 13.335, 'y': -3.048, 'dx': 1.524, 'dy': 0.762}, {'x': 13.335, 'y': -5.08, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'A0', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 15.875, 'y': -3.048, 'dx': 1.524, 'dy': 0.762}, {'x': 15.875, 'y': -5.08, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323F', 'pads': [{'x': 13.335, 'y': 4.81, 'dx': 0.8, 'dy': 1.0}, {'x': 13.335, 'y': 2.81, 'dx': 0.8, 'dy': 1.0}]}, {'name': 'U$1', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 19.05, 'y': 10.795, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$2', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -24.13, 'y': -9.652, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C1', 'value': '10uF', 'package': '0805_10MGAP', 'pads': [{'x': -15.494, 'y': 2.574, 'dx': 1.5, 'dy': 1.2}, {'x': -15.494, 'y': 0.474, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'R3', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': 13.335, 'y': 1.358, 'dx': 1.0, 'dy': 1.075}, {'x': 13.335, 'y': -0.342, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R4', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': 15.875, 'y': 1.358, 'dx': 1.0, 'dy': 1.075}, {'x': 15.875, 'y': -0.342, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'U2', 'value': 'HT16K33', 'package': 'SOP28_300MIL_SKINNY', 'pads': [{'x': -8.255, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -6.985, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -5.715, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -4.445, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -3.175, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -1.905, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -0.635, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 0.635, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 1.905, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 3.175, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 4.445, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 5.715, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 6.985, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 8.255, 'y': -5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 8.255, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 6.985, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 5.715, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 4.445, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 3.175, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 1.905, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': 0.635, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -0.635, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -1.905, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -3.175, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -4.445, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -5.715, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -6.985, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}, {'x': -8.255, 'y': 5.08, 'dx': 0.635, 'dy': 1.778}]}, {'name': 'A2', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 10.795, 'y': -3.048, 'dx': 1.524, 'dy': 0.762}, {'x': 10.795, 'y': -5.08, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'R5', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': 10.795, 'y': 1.358, 'dx': 1.0, 'dy': 1.075}, {'x': 10.795, 'y': -0.342, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QTRA', 'package': 'JST_SH4_RA', 'pads': [{'x': -19.904, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -19.904, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': -19.904, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -19.904, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': -22.452, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}, {'x': -22.452, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'CONN2', 'value': 'STEMMA_I2C_QTRA', 'package': 'JST_SH4_RA', 'pads': [{'x': 19.904, 'y': 0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 19.904, 'y': -0.5, 'dx': 1.55, 'dy': 0.6}, {'x': 19.904, 'y': 1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 19.904, 'y': -1.5, 'dx': 1.55, 'dy': 0.6}, {'x': 22.452, 'y': -2.8, 'dx': 1.8, 'dy': 1.2}, {'x': 22.452, 'y': 2.8, 'dx': 1.8, 'dy': 1.2}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0603_NOOUTLINE', 'pads': [{'x': -23.61, 'y': 4.445, 'dx': 0.8, 'dy': 0.8}, {'x': -22.11, 'y': 4.445, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'R6', 'value': '47K', 'package': '0603-NO', 'pads': [{'x': -18.962, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}, {'x': -20.662, 'y': 4.445, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'LEDJMP', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': -15.748, 'y': 4.445, 'dx': 1.168, 'dy': 1.6}, {'x': -17.272, 'y': 4.445, 'dx': 1.168, 'dy': 1.6}, {'x': -16.51, 'y': 4.445, 'dx': 0.635, 'dy': 0.203}]}, {'name': 'D3', 'value': 'DNP', 'package': 'SOD-323F', 'pads': [{'x': -13.97, 'y': 3.445, 'dx': 0.8, 'dy': 1.0}, {'x': -13.97, 'y': 5.445, 'dx': 0.8, 'dy': 1.0}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'driver': 'U2'}, anchored=['GND', 'SCL', 'SDA', 'VCC'])
kit.export()
