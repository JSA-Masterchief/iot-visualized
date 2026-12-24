"""microSD card breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file microsd.brd. Components are simplified boxes. Header pins are drawn fitted. The SD library ships with the Arduino AVR core, so no Library Manager install is needed."""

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
g = {'width': 31.75, 'height': 25.4, 'holes': [{'x': -13.335, 'y': 10.16, 'drill': 2.2}, {'x': -13.335, 'y': -10.16, 'drill': 2.2}, {'x': 6.985, 'y': 10.16, 'drill': 2.2}, {'x': 6.985, 'y': -10.16, 'drill': 2.2}], 'headers': [{'horiz': False, 'out': 1, 'pins': [{'x': 14.605, 'y': -9.017, 'id': '5v', 'label': '5v'}, {'x': 14.605, 'y': -6.477, 'id': '3v', 'label': '3v'}, {'x': 14.605, 'y': -3.937, 'id': 'GND', 'label': 'GND'}, {'x': 14.605, 'y': -1.397, 'id': 'CLK', 'label': 'CLK'}, {'x': 14.605, 'y': 1.143, 'id': 'DO', 'label': 'DO'}, {'x': 14.605, 'y': 3.683, 'id': 'DI', 'label': 'DI'}, {'x': 14.605, 'y': 6.223, 'id': 'CS', 'label': 'CS'}, {'x': 14.605, 'y': 8.763, 'id': 'CD', 'label': 'CD'}]}], 'other_th': [], 'smd': [{'name': 'IC1', 'value': '4050D', 'package': 'SO16', 'pads': [{'x': 2.134, 'y': 5.461, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': 5.461, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': 4.191, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': 2.921, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': 4.191, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': 2.921, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': 1.651, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': 1.651, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': 0.381, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': 0.381, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': -0.889, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': -2.159, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': -0.889, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': -2.159, 'dx': 2.032, 'dy': 0.66}, {'x': 2.134, 'y': -3.429, 'dx': 2.032, 'dy': 0.66}, {'x': 8.28, 'y': -3.429, 'dx': 2.032, 'dy': 0.66}]}, {'name': 'X1', 'value': 'MICROSD', 'package': 'MICROSD', 'pads': [{'x': -13.667, 'y': 6.458, 'dx': 1.9, 'dy': 1.4}, {'x': -14.567, 'y': -6.742, 'dx': 1.9, 'dy': 1.4}, {'x': -0.567, 'y': 4.858, 'dx': 1.4, 'dy': 1.8}, {'x': -0.567, 'y': -1.142, 'dx': 1.4, 'dy': 1.8}, {'x': -10.767, 'y': 5.558, 'dx': 1.5, 'dy': 0.7}, {'x': -10.767, 'y': 4.458, 'dx': 1.5, 'dy': 0.7}, {'x': -11.167, 'y': 3.358, 'dx': 1.5, 'dy': 0.7}, {'x': -10.767, 'y': 2.258, 'dx': 1.5, 'dy': 0.7}, {'x': -11.167, 'y': 1.158, 'dx': 1.5, 'dy': 0.7}, {'x': -10.767, 'y': 0.058, 'dx': 1.5, 'dy': 0.7}, {'x': -10.367, 'y': -1.042, 'dx': 1.5, 'dy': 0.7}, {'x': -10.767, 'y': -2.142, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'IC2', 'value': 'LP298XS', 'package': 'SOT23-5L', 'pads': [{'x': 0.538, 'y': -10.602, 'dx': 1.2, 'dy': 0.55}, {'x': 0.538, 'y': -9.652, 'dx': 1.2, 'dy': 0.55}, {'x': 0.538, 'y': -8.702, 'dx': 1.2, 'dy': 0.55}, {'x': -2.062, 'y': -8.702, 'dx': 1.2, 'dy': 0.55}, {'x': -2.062, 'y': -10.602, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C1', 'value': '10uF/10V', 'package': 'A/3216-18R', 'pads': [{'x': -5.102, 'y': -9.525, 'dx': 1.95, 'dy': 1.5}, {'x': -7.852, 'y': -9.525, 'dx': 1.95, 'dy': 1.5}]}, {'name': 'C2', 'value': '0.1uF', 'package': 'C0805K', 'pads': [{'x': 1.413, 'y': -6.223, 'dx': 1.1, 'dy': 1.4}, {'x': 3.413, 'y': -6.223, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'ACT', 'value': 'RED', 'package': 'CHIP-LED0805', 'pads': [{'x': -7.205, 'y': 8.382, 'dx': 1.2, 'dy': 1.2}, {'x': -9.305, 'y': 8.382, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '1K', 'package': 'R0805', 'pads': [{'x': -3.064, 'y': 8.382, 'dx': 1.1, 'dy': 1.4}, {'x': -5.064, 'y': 8.382, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'U$1', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.795, 'y': -4.953, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$2', 'value': 'FIDUCIAL', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 10.668, 'y': 10.795, 'dx': 1.0, 'dy': 1.0}]}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'socket': 'X1', 'shifter': 'IC1', 'regulator': 'IC2'}, anchored=['3v', '5v', 'CLK', 'CS', 'DI', 'DO', 'GND'])
kit.export()
