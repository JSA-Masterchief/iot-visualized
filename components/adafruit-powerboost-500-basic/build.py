"""PowerBoost 500 Basic 5 V boost (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit PowerBoost 500 Basic.brd. Components are simplified boxes. Header pins are drawn fitted. The USB connector (CN1) and the battery connector are not part of the header and are drawn as simplified boxes."""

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
g = {'width': 27.94, 'height': 21.59, 'holes': [{'x': -11.43, 'y': 8.255, 'drill': 2.5}, {'x': -11.43, 'y': -8.255, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': -6.35, 'y': 9.525, 'id': 'Bat', 'label': 'Bat'}, {'x': -3.81, 'y': 9.525, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': 9.525, 'id': 'EN', 'label': 'EN'}, {'x': 1.27, 'y': 9.525, 'id': 'LB', 'label': 'LB'}, {'x': 3.81, 'y': 9.525, 'id': 'GND_2', 'label': 'GND'}, {'x': 6.35, 'y': 9.525, 'id': '5V', 'label': '5V'}]}], 'other_th': [(2.173, -2.367), (3.073, -3.267), (1.273, -3.267), (1.273, -1.467), (3.073, -1.467), (11.811, 1.673), (11.811, -1.827), (8.974, -1.0), (8.974, 1.0), (8.974, -3.5), (8.974, 3.5)], 'smd': [{'name': 'U1', 'value': 'TPS61090RSAR', 'package': 'PVQFN-16', 'pads': [{'x': 2.173, 'y': -2.367, 'dx': 2.7, 'dy': 2.7}, {'x': 4.273, 'y': -3.342, 'dx': 1.05, 'dy': 0.35}, {'x': 4.273, 'y': -2.692, 'dx': 1.05, 'dy': 0.35}, {'x': 4.273, 'y': -2.042, 'dx': 1.05, 'dy': 0.35}, {'x': 4.273, 'y': -1.392, 'dx': 1.05, 'dy': 0.35}, {'x': 3.148, 'y': -0.267, 'dx': 0.35, 'dy': 1.05}, {'x': 2.498, 'y': -0.267, 'dx': 0.35, 'dy': 1.05}, {'x': 1.848, 'y': -0.267, 'dx': 0.35, 'dy': 1.05}, {'x': 1.198, 'y': -0.267, 'dx': 0.35, 'dy': 1.05}, {'x': 0.073, 'y': -1.392, 'dx': 1.05, 'dy': 0.35}, {'x': 0.073, 'y': -2.042, 'dx': 1.05, 'dy': 0.35}, {'x': 0.073, 'y': -2.692, 'dx': 1.05, 'dy': 0.35}, {'x': 0.073, 'y': -3.342, 'dx': 1.05, 'dy': 0.35}, {'x': 1.198, 'y': -4.467, 'dx': 0.35, 'dy': 1.05}, {'x': 1.848, 'y': -4.467, 'dx': 0.35, 'dy': 1.05}, {'x': 2.498, 'y': -4.467, 'dx': 0.35, 'dy': 1.05}, {'x': 3.148, 'y': -4.467, 'dx': 0.35, 'dy': 1.05}]}, {'name': 'L1', 'value': 'VLC5045-6.8uH', 'package': 'INDUCTOR_5X5MM_TDK_VLC5045', 'pads': [{'x': 0.831, 'y': 3.331, 'dx': 2.0, 'dy': 5.0}, {'x': 4.031, 'y': 3.331, 'dx': 2.0, 'dy': 5.0}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -3.302, 'y': 2.601, 'dx': 1.5, 'dy': 1.3}, {'x': -3.302, 'y': 0.701, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'B1', 'value': '1.8-5V', 'package': 'JSTPH2', 'pads': [{'x': -6.714, 'y': -1.0, 'dx': 4.6, 'dy': 1.0}, {'x': -6.714, 'y': 1.0, 'dx': 4.6, 'dy': 1.0}, {'x': -11.914, 'y': -3.4, 'dx': 3.4, 'dy': 1.6}, {'x': -11.914, 'y': 3.4, 'dx': 3.4, 'dy': 1.6}]}, {'name': 'C2', 'value': '2.2uF', 'package': '0805-NO', 'pads': [{'x': 6.604, 'y': -4.892, 'dx': 1.5, 'dy': 1.3}, {'x': 6.604, 'y': -6.792, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -12.042, 'y': -1.04, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R9', 'value': '75K 1%', 'package': '0805-NO', 'pads': [{'x': 6.4, 'y': -1.208, 'dx': 1.5, 'dy': 1.3}, {'x': 6.4, 'y': -3.108, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R10', 'value': '49.9K 1%', 'package': '0805-NO', 'pads': [{'x': 6.382, 'y': 0.508, 'dx': 1.5, 'dy': 1.3}, {'x': 6.382, 'y': 2.408, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R11', 'value': '75K 1%', 'package': '0805-NO', 'pads': [{'x': 10.348, 'y': 9.398, 'dx': 1.3, 'dy': 1.5}, {'x': 8.448, 'y': 9.398, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R12', 'value': '49.9K 1%', 'package': '0805-NO', 'pads': [{'x': 6.35, 'y': 6.03, 'dx': 1.5, 'dy': 1.3}, {'x': 6.35, 'y': 4.13, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'PWR', 'value': 'GREEN', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 9.931, 'y': -9.43, 'dx': 1.2, 'dy': 1.2}, {'x': 12.031, 'y': -9.43, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R5', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': 8.443, 'y': -9.525, 'dx': 1.3, 'dy': 1.5}, {'x': 6.543, 'y': -9.525, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R13', 'value': '340K', 'package': '0805-NO', 'pads': [{'x': -2.954, 'y': -8.571, 'dx': 1.5, 'dy': 1.3}, {'x': -2.954, 'y': -6.671, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -1.524, 'y': 2.601, 'dx': 1.5, 'dy': 1.3}, {'x': -1.524, 'y': 0.701, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '1.87Mohm', 'package': '0805-NO', 'pads': [{'x': 1.397, 'y': -6.797, 'dx': 1.5, 'dy': 1.3}, {'x': 1.397, 'y': -8.697, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R4', 'value': '200K', 'package': '0805-NO', 'pads': [{'x': -0.508, 'y': -6.797, 'dx': 1.5, 'dy': 1.3}, {'x': -0.508, 'y': -8.697, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R2', 'value': '340K', 'package': '0805-NO', 'pads': [{'x': -2.921, 'y': -0.955, 'dx': 1.5, 'dy': 1.3}, {'x': -2.921, 'y': -2.855, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R1', 'value': '1.87Mohm', 'package': '0805-NO', 'pads': [{'x': -2.987, 'y': -4.572, 'dx': 1.3, 'dy': 1.5}, {'x': -4.887, 'y': -4.572, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C5', 'value': '100uF/6V', 'package': 'EIA3528-21/B-R', 'pads': [{'x': 4.191, 'y': -6.476, 'dx': 2.5, 'dy': 1.95}, {'x': 4.191, 'y': -9.526, 'dx': 2.5, 'dy': 1.95}]}, {'name': 'LBO', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -12.48, 'y': -5.207, 'dx': 1.2, 'dy': 1.2}, {'x': -10.38, 'y': -5.207, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R20', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': -8.382, 'y': -5.019, 'dx': 1.5, 'dy': 1.3}, {'x': -8.382, 'y': -6.919, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'Q1', 'value': 'MMUN2133LT1G', 'package': 'SC59-BEC', 'pads': [{'x': -8.185, 'y': -8.509, 'dx': 1.4, 'dy': 1.0}, {'x': -5.785, 'y': -7.559, 'dx': 1.4, 'dy': 1.0}, {'x': -5.785, 'y': -9.459, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'FID3', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 12.192, 'y': 9.398, 'dx': 1.0, 'dy': 1.0}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'boost': 'U1', 'power_led': 'PWR'}, anchored=['5V', 'Bat', 'EN', 'GND', 'GND_2', 'LB'])
kit.export()
