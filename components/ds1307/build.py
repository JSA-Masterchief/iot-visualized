"""DS1307 real time clock breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file DS1307 Rev B.brd. Components are simplified boxes. The Eagle file is the board the product page describes (the pinout is the same)."""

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
g = {'width': 21.59, 'height': 25.4, 'holes': [{'x': -8.255, 'y': 10.16, 'drill': 2.2}, {'x': 8.255, 'y': -10.16, 'drill': 2.2}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 3.175, 'y': -10.16, 'id': 'SQW', 'label': 'SQW'}, {'x': 0.635, 'y': -10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': -1.905, 'y': -10.16, 'id': 'SDA', 'label': 'SDA'}, {'x': -4.445, 'y': -10.16, 'id': '5V', 'label': '5V'}, {'x': -6.985, 'y': -10.16, 'id': 'GND', 'label': 'GND'}]}], 'other_th': [], 'smd': [{'name': 'Q1', 'value': '32.768', 'package': 'CRYSTAL_8X3.8', 'pads': [{'x': 2.584, 'y': -6.807, 'dx': 1.3, 'dy': 1.9}, {'x': 8.084, 'y': -6.807, 'dx': 1.3, 'dy': 1.9}, {'x': 8.084, 'y': -3.607, 'dx': 1.3, 'dy': 1.9}, {'x': 2.584, 'y': -3.607, 'dx': 1.3, 'dy': 1.9}]}, {'name': 'R2', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -8.255, 'y': -6.665, 'dx': 1.5, 'dy': 1.24}, {'x': -8.255, 'y': -4.765, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R1', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -8.255, 'y': -2.982, 'dx': 1.5, 'dy': 1.24}, {'x': -8.255, 'y': -1.082, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -4.384, 'y': -7.874, 'dx': 1.24, 'dy': 1.5}, {'x': -6.284, 'y': -7.874, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'B1', 'value': 'CR1220', 'package': 'CR1220', 'pads': [{'x': 0.508, 'y': 5.842, 'dx': 6.35, 'dy': 6.35}, {'x': -7.717, 'y': 5.842, 'dx': 3.2, 'dy': 3.2}, {'x': 8.733, 'y': 5.842, 'dx': 3.2, 'dy': 3.2}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -4.953, 'y': 10.922, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 5.842, 'y': -5.08, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U1', 'value': 'DS1307', 'package': 'SOIC8_150MIL', 'pads': [{'x': -0.448, 'y': -4.699, 'dx': 2.2, 'dy': 0.6}, {'x': -5.648, 'y': -4.699, 'dx': 2.2, 'dy': 0.6}, {'x': -0.448, 'y': -5.969, 'dx': 2.2, 'dy': 0.6}, {'x': -0.448, 'y': -3.429, 'dx': 2.2, 'dy': 0.6}, {'x': -0.448, 'y': -2.159, 'dx': 2.2, 'dy': 0.6}, {'x': -5.648, 'y': -5.969, 'dx': 2.2, 'dy': 0.6}, {'x': -5.648, 'y': -3.429, 'dx': 2.2, 'dy': 0.6}, {'x': -5.648, 'y': -2.159, 'dx': 2.2, 'dy': 0.6}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'coin_cell': 'B1'}, anchored=['5V', 'GND', 'SCL', 'SDA', 'SQW'])
kit.export()
