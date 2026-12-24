"""MAX4466 electret microphone amplifier (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file max4466.brd. Components are simplified boxes. Header pins are drawn fitted. The electret capsule is a through-hole element on the bottom, so the model draws the amplifier chip only."""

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
g = {'width': 13.97, 'height': 21.59, 'holes': [{'x': -4.826, 'y': 8.509, 'drill': 2.5}, {'x': 4.826, 'y': 8.509, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -2.413, 'y': -9.271, 'id': 'VCC', 'label': 'VCC'}, {'x': 0.127, 'y': -9.271, 'id': 'GND', 'label': 'GND'}, {'x': 2.667, 'y': -9.271, 'id': 'OUT', 'label': 'OUT'}]}], 'other_th': [(-1.3, 5.302), (1.3, 5.302)], 'smd': [{'name': 'U1', 'value': 'MAX4466EXK+T', 'package': 'SC70-5', 'pads': [{'x': -0.215, 'y': -1.255, 'dx': 1.15, 'dy': 0.35}, {'x': -0.215, 'y': -1.905, 'dx': 1.15, 'dy': 0.35}, {'x': -0.215, 'y': -2.555, 'dx': 1.15, 'dy': 0.35}, {'x': 1.485, 'y': -2.555, 'dx': 1.15, 'dy': 0.35}, {'x': 1.485, 'y': -1.255, 'dx': 1.15, 'dy': 0.35}]}, {'name': 'FB1', 'value': 'FERRITE', 'package': '0805', 'pads': [{'x': -3.429, 'y': -6.03, 'dx': 1.5, 'dy': 1.3}, {'x': -3.429, 'y': -4.13, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'FB2', 'value': 'FERRITE', 'package': '0805', 'pads': [{'x': -5.461, 'y': -4.13, 'dx': 1.5, 'dy': 1.3}, {'x': -5.461, 'y': -6.03, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R1', 'value': '1K', 'package': '0805', 'pads': [{'x': -0.823, 'y': 2.921, 'dx': 1.3, 'dy': 1.5}, {'x': 1.077, 'y': 2.921, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R2', 'value': '1K', 'package': '0805', 'pads': [{'x': 3.683, 'y': 4.252, 'dx': 1.5, 'dy': 1.3}, {'x': 3.683, 'y': 2.352, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C1', 'value': '0.1µF', 'package': '0805', 'pads': [{'x': 1.077, 'y': 0.635, 'dx': 1.3, 'dy': 1.5}, {'x': -0.823, 'y': 0.635, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C2', 'value': '0.01uF', 'package': '0805', 'pads': [{'x': -3.495, 'y': 3.175, 'dx': 1.3, 'dy': 1.5}, {'x': -5.395, 'y': 3.175, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R5', 'value': '1K', 'package': '0805', 'pads': [{'x': 5.522, 'y': -1.905, 'dx': 1.3, 'dy': 1.5}, {'x': 3.622, 'y': -1.905, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R3', 'value': '1M', 'package': '0805', 'pads': [{'x': -3.429, 'y': -1.077, 'dx': 1.5, 'dy': 1.3}, {'x': -3.429, 'y': 0.823, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R4', 'value': '1M', 'package': '0805', 'pads': [{'x': -5.461, 'y': 0.823, 'dx': 1.5, 'dy': 1.3}, {'x': -5.461, 'y': -1.077, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C3', 'value': '100pF', 'package': '0805', 'pads': [{'x': 5.588, 'y': -6.03, 'dx': 1.5, 'dy': 1.3}, {'x': 5.588, 'y': -4.13, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'VR1', 'value': 'TC33X-2-104E (100K)', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'pads': [{'x': 3.736, 'y': -5.334, 'dx': 1.5, 'dy': 1.6}, {'x': 0.486, 'y': -4.334, 'dx': 1.2, 'dy': 1.2}, {'x': 0.486, 'y': -6.334, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R7', 'value': '22K', 'package': '0805', 'pads': [{'x': -1.397, 'y': -4.13, 'dx': 1.5, 'dy': 1.3}, {'x': -1.397, 'y': -6.03, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C4', 'value': '10uF', 'package': '0805', 'pads': [{'x': 5.522, 'y': 0.254, 'dx': 1.3, 'dy': 1.5}, {'x': 3.622, 'y': 0.254, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 5.461, 'y': -8.382, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -5.334, 'y': 5.461, 'dx': 1.0, 'dy': 1.0}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'amp': 'U1'}, anchored=['GND', 'OUT', 'VCC'])
kit.export()
