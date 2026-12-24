"""PAM8302 mono audio amplifier (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit PAM8302.brd in Adafruit-PAM8302-Mono-Amplifier-PCB. Components are simplified boxes. Header pins are drawn fitted."""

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
        if "TERMBLOCK" in pk:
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
            if e["name"] == g["main"] and e.get("value"):
                fam.chip_text(e["value"][:10], min(bw, bh) * 0.2 + 0.25, mx, my, t + 0.92)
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
g = {'width': 24.13, 'height': 15.24, 'holes': [{'x': 9.525, 'y': 5.334, 'drill': 2.2}, {'x': 9.525, 'y': -5.334, 'drill': 2.2}], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -9.017, 'y': -5.08, 'id': 'Gnd', 'label': 'Gnd'}, {'x': -9.017, 'y': -2.54, 'id': 'Vin', 'label': 'Vin'}, {'x': -9.017, 'y': 0.0, 'id': 'SD', 'label': 'SD'}, {'x': -9.017, 'y': 2.54, 'id': 'AM', 'label': 'A-'}, {'x': -9.017, 'y': 5.08, 'id': 'AP', 'label': 'A+'}]}], 'other_th': [(8.382, 1.673), (8.382, -1.827)], 'smd': [{'name': 'U1', 'value': 'PAM8302AASCR', 'package': 'MSOP8_0.65MM', 'pads': [{'x': -0.295, 'y': -0.34, 'dx': 0.4, 'dy': 1.4}, {'x': -0.945, 'y': -0.34, 'dx': 0.4, 'dy': 1.4}, {'x': -1.595, 'y': -0.34, 'dx': 0.4, 'dy': 1.4}, {'x': -2.245, 'y': -0.34, 'dx': 0.4, 'dy': 1.4}, {'x': -2.245, 'y': -4.74, 'dx': 0.4, 'dy': 1.4}, {'x': -1.595, 'y': -4.74, 'dx': 0.4, 'dy': 1.4}, {'x': -0.945, 'y': -4.74, 'dx': 0.4, 'dy': 1.4}, {'x': -0.295, 'y': -4.74, 'dx': 0.4, 'dy': 1.4}]}, {'name': 'R2', 'value': '100', 'package': '0805-NO', 'pads': [{'x': -5.268, 'y': 0.0, 'dx': 1.3, 'dy': 1.5}, {'x': -3.368, 'y': 0.0, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C1', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': 0.823, 'y': 5.08, 'dx': 1.3, 'dy': 1.5}, {'x': -1.077, 'y': 5.08, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C2', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': -4.257, 'y': 2.032, 'dx': 1.3, 'dy': 1.5}, {'x': -6.157, 'y': 2.032, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -3.937, 'y': -4.76, 'dx': 1.5, 'dy': 1.3}, {'x': -3.937, 'y': -2.86, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 6.223, 'y': -0.381, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.922, 'y': -2.032, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FB1', 'value': 'Ferrite', 'package': '_0805', 'pads': [{'x': 1.524, 'y': -1.143, 'dx': 1.2, 'dy': 1.3}, {'x': 3.556, 'y': -1.143, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'FB2', 'value': 'Ferrite', 'package': '_0805', 'pads': [{'x': 1.524, 'y': -3.302, 'dx': 1.2, 'dy': 1.3}, {'x': 3.556, 'y': -3.302, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'C4', 'value': '220pF', 'package': '0805-NO', 'pads': [{'x': 3.363, 'y': -5.08, 'dx': 1.3, 'dy': 1.5}, {'x': 1.463, 'y': -5.08, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C5', 'value': '220pF', 'package': '0805-NO', 'pads': [{'x': 3.49, 'y': 0.889, 'dx': 1.3, 'dy': 1.5}, {'x': 1.59, 'y': 0.889, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'VR1', 'value': '10K trim', 'package': 'TRIMPOT_BOURNS_3303W', 'pads': [{'x': -2.795, 'y': 5.08, 'dx': 1.5, 'dy': 1.6}, {'x': -6.045, 'y': 6.08, 'dx': 1.2, 'dy': 1.2}, {'x': -6.045, 'y': 4.08, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '100', 'package': '0805-NO', 'pads': [{'x': -0.889, 'y': 3.363, 'dx': 1.5, 'dy': 1.3}, {'x': -0.889, 'y': 1.463, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -5.715, 'y': -3.998, 'dx': 1.5, 'dy': 1.3}, {'x': -5.715, 'y': -2.098, 'dx': 1.5, 'dy': 1.3}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'amp': 'U1'}, anchored=['AM', 'AP', 'Gnd', 'SD', 'Vin'])
kit.export()
