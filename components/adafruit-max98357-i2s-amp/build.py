"""I2S 3 W class-D amplifier breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit MAX98357 Breakout.brd. Components are simplified boxes. Header pins are drawn fitted. The I2S driver used by the sketch is the ESP32 core's legacy driver (driver/i2s.h)."""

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
g = {'width': 17.78, 'height': 19.05, 'holes': [{'x': 6.35, 'y': 6.985, 'drill': 2.5}, {'x': -6.35, 'y': 6.985, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 7.62, 'y': -6.985, 'id': 'Vin', 'label': 'Vin'}, {'x': 5.08, 'y': -6.985, 'id': 'GND', 'label': 'GND'}, {'x': 2.54, 'y': -6.985, 'id': 'SD', 'label': 'SD'}, {'x': 0.0, 'y': -6.985, 'id': 'GAIN', 'label': 'GAIN'}, {'x': -2.54, 'y': -6.985, 'id': 'DIN', 'label': 'DIN'}, {'x': -5.08, 'y': -6.985, 'id': 'BCLK', 'label': 'BCLK'}, {'x': -7.62, 'y': -6.985, 'id': 'LRC', 'label': 'LRC'}]}], 'other_th': [(-1.8, 5.969), (1.7, 5.969)], 'smd': [{'name': 'U1', 'value': 'MAX98357A', 'package': 'QFN16_3MM', 'pads': [{'x': 0.0, 'y': -1.905, 'dx': 1.5, 'dy': 1.5}, {'x': -0.75, 'y': -3.405, 'dx': 0.28, 'dy': 0.8}, {'x': -0.25, 'y': -3.405, 'dx': 0.28, 'dy': 0.8}, {'x': 0.25, 'y': -3.405, 'dx': 0.28, 'dy': 0.8}, {'x': 0.75, 'y': -3.405, 'dx': 0.28, 'dy': 0.8}, {'x': 1.5, 'y': -2.655, 'dx': 0.8, 'dy': 0.28}, {'x': 1.5, 'y': -2.155, 'dx': 0.8, 'dy': 0.28}, {'x': 1.5, 'y': -1.655, 'dx': 0.8, 'dy': 0.28}, {'x': 1.5, 'y': -1.155, 'dx': 0.8, 'dy': 0.28}, {'x': 0.75, 'y': -0.405, 'dx': 0.28, 'dy': 0.8}, {'x': 0.25, 'y': -0.405, 'dx': 0.28, 'dy': 0.8}, {'x': -0.25, 'y': -0.405, 'dx': 0.28, 'dy': 0.8}, {'x': -0.75, 'y': -0.405, 'dx': 0.28, 'dy': 0.8}, {'x': -1.5, 'y': -1.155, 'dx': 0.8, 'dy': 0.28}, {'x': -1.5, 'y': -1.655, 'dx': 0.8, 'dy': 0.28}, {'x': -1.5, 'y': -2.155, 'dx': 0.8, 'dy': 0.28}, {'x': -1.5, 'y': -2.655, 'dx': 0.8, 'dy': 0.28}]}, {'name': 'R1', 'value': '1M', 'package': '0805-NO', 'pads': [{'x': 3.876, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}, {'x': 5.776, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 3.81, 'y': -2.347, 'dx': 1.5, 'dy': 1.24}, {'x': 3.81, 'y': -0.447, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 5.842, 'y': -2.347, 'dx': 1.5, 'dy': 1.24}, {'x': 5.842, 'y': -0.447, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'FB1', 'value': 'Ferrite', 'package': '0805-NO', 'pads': [{'x': 1.59, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}, {'x': 3.49, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'FB2', 'value': 'Ferrite', 'package': '0805-NO', 'pads': [{'x': -1.59, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}, {'x': -3.49, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C4', 'value': '220pF', 'package': '0805-NO', 'pads': [{'x': -5.4, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}, {'x': -7.3, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C5', 'value': '220pF', 'package': '0805-NO', 'pads': [{'x': 5.273, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}, {'x': 7.173, 'y': 1.397, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 7.747, 'y': -1.524, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -2.413, 'y': 8.255, 'dx': 1.0, 'dy': 1.0}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'amp': 'U1'}, anchored=['BCLK', 'DIN', 'GAIN', 'GND', 'LRC', 'SD', 'Vin'])
kit.export()
