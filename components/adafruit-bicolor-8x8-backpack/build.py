"""Bi-color 8x8 LED matrix backpack, 1.2 in (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit bicolor 8x8.brd. Components are simplified boxes. The Eagle file is the earlier board with a 4-pin header and without the STEMMA QT connectors the product page describes. The matrix is drawn as a box, not as LEDs."""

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
g = {'width': 40.64, 'height': 33.02, 'holes': [{'x': -18.415, 'y': -13.97, 'drill': 2.0}, {'x': 18.415, 'y': -13.97, 'drill': 2.0}, {'x': -18.415, 'y': 13.97, 'drill': 2.0}, {'x': 18.415, 'y': 13.97, 'drill': 2.0}], 'headers': [{'horiz': False, 'out': 1, 'pins': [{'x': 18.415, 'y': 3.81, 'id': 'SCL', 'label': 'SCL'}, {'x': 18.415, 'y': 1.27, 'id': 'SDA', 'label': 'SDA'}, {'x': 18.415, 'y': -1.27, 'id': 'GND', 'label': 'GND'}, {'x': 18.415, 'y': -3.81, 'id': 'VCC', 'label': 'VCC'}]}], 'other_th': [(13.97, -12.0), (11.43, -12.0), (8.89, -12.0), (6.35, -12.0), (3.81, -12.0), (1.27, -12.0), (-1.27, -12.0), (-3.81, -12.0), (-3.81, 12.0), (-1.27, 12.0), (1.27, 12.0), (3.81, 12.0), (6.35, 12.0), (8.89, 12.0), (11.43, 12.0), (13.97, 12.0), (-6.35, -12.0), (-8.89, -12.0), (-11.43, -12.0), (-13.97, -12.0), (-6.35, 12.0), (-8.89, 12.0), (-11.43, 12.0), (-13.97, 12.0)], 'smd': [{'name': 'R1', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 10.414, 'y': -4.969, 'dx': 1.4, 'dy': 1.1}, {'x': 10.414, 'y': -6.969, 'dx': 1.4, 'dy': 1.1}]}, {'name': 'R2', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 12.446, 'y': -4.969, 'dx': 1.4, 'dy': 1.1}, {'x': 12.446, 'y': -6.969, 'dx': 1.4, 'dy': 1.1}]}, {'name': 'A1', 'value': '', 'package': 'SOLDERJUMPER_REFLOW_NOPASTE', 'pads': [{'x': -12.827, 'y': 3.048, 'dx': 1.6, 'dy': 1.168}, {'x': -12.827, 'y': 4.572, 'dx': 1.6, 'dy': 1.168}]}, {'name': 'A0', 'value': '', 'package': 'SOLDERJUMPER_REFLOW_NOPASTE', 'pads': [{'x': -10.668, 'y': 3.048, 'dx': 1.6, 'dy': 1.168}, {'x': -10.668, 'y': 4.572, 'dx': 1.6, 'dy': 1.168}]}, {'name': 'U$1', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 14.224, 'y': 7.874, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$2', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -13.716, 'y': -8.763, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C1', 'value': '10uF', 'package': 'C0805', 'pads': [{'x': 11.557, 'y': -2.347, 'dx': 1.5, 'dy': 1.3}, {'x': 11.557, 'y': -0.447, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -12.827, 'y': -1.762, 'dx': 1.4, 'dy': 1.1}, {'x': -12.827, 'y': 0.238, 'dx': 1.4, 'dy': 1.1}]}, {'name': 'R4', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -10.668, 'y': -1.762, 'dx': 1.4, 'dy': 1.1}, {'x': -10.668, 'y': 0.238, 'dx': 1.4, 'dy': 1.1}]}, {'name': 'U2', 'value': '28-SOIC', 'package': 'SOP28_300MIL', 'pads': [{'x': 8.255, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 6.985, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 5.715, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 4.445, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 3.175, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 1.905, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 0.635, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -0.635, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -1.905, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -3.175, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -4.445, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -5.715, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -6.985, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -8.255, 'y': 5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -8.255, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -6.985, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -5.715, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -4.445, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -3.175, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -1.905, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': -0.635, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 0.635, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 1.905, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 3.175, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 4.445, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 5.715, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 6.985, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}, {'x': 8.255, 'y': -5.08, 'dx': 0.635, 'dy': 2.286}]}, {'name': 'R5', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -14.986, 'y': -1.762, 'dx': 1.4, 'dy': 1.1}, {'x': -14.986, 'y': 0.238, 'dx': 1.4, 'dy': 1.1}]}, {'name': 'A2', 'value': '', 'package': 'SOLDERJUMPER_REFLOW_NOPASTE', 'pads': [{'x': -14.986, 'y': 3.048, 'dx': 1.6, 'dy': 1.168}, {'x': -14.986, 'y': 4.572, 'dx': 1.6, 'dy': 1.168}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323F', 'pads': [{'x': -13.208, 'y': -6.588, 'dx': 0.8, 'dy': 1.0}, {'x': -13.208, 'y': -4.588, 'dx': 0.8, 'dy': 1.0}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'driver': 'U2'}, anchored=['GND', 'SCL', 'SDA', 'VCC'])
kit.export()
