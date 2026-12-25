"""DRV8871 brushed DC motor driver breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit DRV8871.brd. Components are simplified boxes. The DRV8871 chip itself is not a separate element in this Eagle file, so only the two capacitors are listed as parts. The screw terminals and the Rlim resistor are drawn as pads."""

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
g = {'width': 20.32, 'height': 24.13, 'holes': [{'x': -7.62, 'y': -9.525, 'drill': 2.5}, {'x': 7.62, 'y': -9.525, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 3.81, 'y': -9.525, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -9.525, 'id': 'VM', 'label': 'VM'}, {'x': -1.27, 'y': -9.525, 'id': 'IN1', 'label': 'IN1'}, {'x': -3.81, 'y': -9.525, 'id': 'IN2', 'label': 'IN2'}]}], 'other_th': [(-6.461, -0.393), (-6.461, -1.893), (-4.461, -1.893), (-4.461, -0.393), (8.001, -5.715), (-2.159, -5.715), (-6.118, 8.255), (-2.618, 8.255), (2.518, 8.255), (6.018, 8.255)], 'smd': [{'name': 'U1', 'value': 'DRV8871', 'package': 'HSOP8', 'pads': [{'x': -5.461, 'y': -1.143, 'dx': 4.9, 'dy': 2.95}, {'x': -3.556, 'y': 1.732, 'dx': 0.45, 'dy': 2.15}, {'x': -7.366, 'y': -4.018, 'dx': 0.45, 'dy': 2.15}, {'x': -6.096, 'y': -4.018, 'dx': 0.45, 'dy': 2.15}, {'x': -4.826, 'y': -4.018, 'dx': 0.45, 'dy': 2.15}, {'x': -3.556, 'y': -4.018, 'dx': 0.45, 'dy': 2.15}, {'x': -4.826, 'y': 1.732, 'dx': 0.45, 'dy': 2.15}, {'x': -6.096, 'y': 1.732, 'dx': 0.45, 'dy': 2.15}, {'x': -7.366, 'y': 1.732, 'dx': 0.45, 'dy': 2.15}]}, {'name': 'C1', 'value': '0.1uF/50V', 'package': '0805-NO', 'pads': [{'x': -1.397, 'y': 1.331, 'dx': 1.5, 'dy': 1.24}, {'x': -1.397, 'y': -0.569, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '22uF/63V', 'package': 'PANASONIC_D', 'pads': [{'x': 6.972, 'y': -0.889, 'dx': 3.556, 'dy': 1.4}, {'x': 1.664, 'y': -0.889, 'dx': 3.556, 'dy': 1.4}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 8.89, 'y': 9.525, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -8.763, 'y': -6.604, 'dx': 1.0, 'dy': 1.0}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'bulk_cap': 'C2', 'decoupling_cap': 'C1'}, anchored=['GND', 'IN1', 'IN2', 'VM'])
kit.export()
