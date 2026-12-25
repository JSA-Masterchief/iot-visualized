"""4-channel I2C-safe bi-directional level shifter, BSS138 (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit FET 4-Channel Shifter.brd. Components are simplified boxes. Header pins are drawn fitted. Both 6-pin headers are labelled and fully listed. The 10K pull-up resistors and the four BSS138 FETs are drawn from the Eagle file."""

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
g = {'width': 15.24, 'height': 20.447, 'holes': [], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -5.08, 'y': -6.413, 'id': 'GND', 'label': 'GND'}, {'x': -5.08, 'y': -3.873, 'id': 'A4', 'label': 'A4'}, {'x': -5.08, 'y': -1.333, 'id': 'A3', 'label': 'A3'}, {'x': -5.08, 'y': 1.207, 'id': 'A2', 'label': 'A2'}, {'x': -5.08, 'y': 3.747, 'id': 'A1', 'label': 'A1'}, {'x': -5.08, 'y': 6.287, 'id': 'LV', 'label': 'LV'}]}, {'horiz': False, 'out': 1, 'pins': [{'x': 5.08, 'y': -6.413, 'id': 'GND_2', 'label': 'GND'}, {'x': 5.08, 'y': -3.873, 'id': 'B4', 'label': 'B4'}, {'x': 5.08, 'y': -1.333, 'id': 'B3', 'label': 'B3'}, {'x': 5.08, 'y': 1.207, 'id': 'B2', 'label': 'B2'}, {'x': 5.08, 'y': 3.747, 'id': 'B1', 'label': 'B1'}, {'x': 5.08, 'y': 6.287, 'id': 'HV', 'label': 'HV'}]}], 'other_th': [], 'smd': [{'name': 'Q2', 'value': 'BSS138', 'package': 'SOT23', 'pads': [{'x': -0.424, 'y': 1.715, 'dx': 1.4, 'dy': 1.0}, {'x': -2.624, 'y': 0.765, 'dx': 1.4, 'dy': 1.0}, {'x': -2.624, 'y': 2.665, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'Q1', 'value': 'BSS138', 'package': 'SOT23', 'pads': [{'x': 2.878, 'y': 4.255, 'dx': 1.4, 'dy': 1.0}, {'x': 0.678, 'y': 3.305, 'dx': 1.4, 'dy': 1.0}, {'x': 0.678, 'y': 5.205, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'R2', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 1.286, 'y': 1.715, 'dx': 1.1, 'dy': 1.4}, {'x': 3.286, 'y': 1.715, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'R3', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 2.778, 'y': 6.795, 'dx': 1.1, 'dy': 1.4}, {'x': 0.778, 'y': 6.795, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'R4', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -1.032, 'y': 4.763, 'dx': 1.1, 'dy': 1.4}, {'x': -3.032, 'y': 4.763, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'R1', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -1.032, 'y': 6.795, 'dx': 1.1, 'dy': 1.4}, {'x': -3.032, 'y': 6.795, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT23', 'pads': [{'x': 3.132, 'y': -3.111, 'dx': 1.4, 'dy': 1.0}, {'x': 0.932, 'y': -4.061, 'dx': 1.4, 'dy': 1.0}, {'x': 0.932, 'y': -2.161, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'R5', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -1.032, 'y': -1.079, 'dx': 1.1, 'dy': 1.4}, {'x': -3.032, 'y': -1.079, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'R6', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 3.286, 'y': -0.317, 'dx': 1.1, 'dy': 1.4}, {'x': 1.286, 'y': -0.317, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'Q4', 'value': 'BSS138', 'package': 'SOT23', 'pads': [{'x': -0.678, 'y': -6.159, 'dx': 1.4, 'dy': 1.0}, {'x': -2.878, 'y': -7.109, 'dx': 1.4, 'dy': 1.0}, {'x': -2.878, 'y': -5.209, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'R7', 'value': '10K', 'package': 'R0805', 'pads': [{'x': 3.032, 'y': -6.159, 'dx': 1.1, 'dy': 1.4}, {'x': 1.032, 'y': -6.159, 'dx': 1.1, 'dy': 1.4}]}, {'name': 'R8', 'value': '10K', 'package': 'R0805', 'pads': [{'x': -1.032, 'y': -3.365, 'dx': 1.1, 'dy': 1.4}, {'x': -3.032, 'y': -3.365, 'dx': 1.1, 'dy': 1.4}]}], 'main': 'Q2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'fet_1': 'Q1', 'fet_2': 'Q2', 'fet_3': 'Q3', 'fet_4': 'Q4'}, anchored=['A1', 'A2', 'A3', 'A4', 'B1', 'B2', 'B3', 'B4', 'GND', 'GND_2', 'HV', 'LV'])
kit.export()
