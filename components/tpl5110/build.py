"""TPL5110 low power timer breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the surface-mount positions come from Adafruit's Eagle file Adafruit TPL5110.brd. Components are simplified boxes. The trimpot (Eagle file VR1) is drawn but not a listed part: the guide says it is the delay control and can be replaced by a resistor."""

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
g = {'width': 17.78, 'height': 19.05, 'holes': [{'x': 6.35, 'y': 6.985, 'drill': 2.5}, {'x': -6.35, 'y': 6.985, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -5.08, 'y': -6.985, 'id': 'VDD', 'label': 'VDD'}, {'x': -2.54, 'y': -6.985, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -6.985, 'id': 'Delay', 'label': 'Delay'}, {'x': 2.54, 'y': -6.985, 'id': 'DRV', 'label': 'DRV'}, {'x': 5.08, 'y': -6.985, 'id': 'Done', 'label': 'Done'}]}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 0.0, 'y': 5.08, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 7.747, 'y': -7.366, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U2', 'value': 'TPL5110', 'package': 'SOT23-6', 'pads': [{'x': -1.554, 'y': -1.463, 'dx': 1.2, 'dy': 0.55}, {'x': -1.554, 'y': -2.413, 'dx': 1.2, 'dy': 0.55}, {'x': -1.554, 'y': -3.363, 'dx': 1.2, 'dy': 0.55}, {'x': 1.046, 'y': -3.363, 'dx': 1.2, 'dy': 0.55}, {'x': 1.046, 'y': -2.413, 'dx': 1.2, 'dy': 0.55}, {'x': 1.046, 'y': -1.463, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'VR1', 'value': '200k', 'package': 'TRIMPOT_BOURNS_TC33X-2', 'pads': [{'x': -4.572, 'y': -0.899, 'dx': 1.6, 'dy': 1.5}, {'x': -5.572, 'y': -4.149, 'dx': 1.2, 'dy': 1.2}, {'x': -3.572, 'y': -4.149, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'SW1', 'value': 'EVQQ', 'package': 'EVQ-Q2_SMALLER', 'pads': [{'x': 2.0, 'y': 8.18, 'dx': 1.2, 'dy': 2.0}, {'x': 2.0, 'y': 1.98, 'dx': 1.2, 'dy': 2.0}, {'x': -2.0, 'y': 1.98, 'dx': 1.2, 'dy': 2.0}, {'x': -2.0, 'y': 8.18, 'dx': 1.2, 'dy': 2.0}]}, {'name': 'Q1', 'value': 'DMG3415', 'package': 'SOT23-WIDE', 'pads': [{'x': 4.572, 'y': -3.286, 'dx': 1.0, 'dy': 1.2}, {'x': 3.622, 'y': -1.286, 'dx': 1.0, 'dy': 1.2}, {'x': 5.522, 'y': -1.286, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'D1', 'value': 'GREEN', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 7.4, 'y': 1.778, 'dx': 1.2, 'dy': 1.2}, {'x': 5.3, 'y': 1.778, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': 5.273, 'y': 3.556, 'dx': 1.24, 'dy': 1.5}, {'x': 7.173, 'y': 3.556, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R2', 'value': '1M', 'package': '0805-NO', 'pads': [{'x': 7.493, 'y': -1.844, 'dx': 1.5, 'dy': 1.24}, {'x': 7.493, 'y': -3.744, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C1', 'value': '1uF', 'package': '0805-NO', 'pads': [{'x': -7.493, 'y': -3.871, 'dx': 1.5, 'dy': 1.24}, {'x': -7.493, 'y': -1.971, 'dx': 1.5, 'dy': 1.24}]}]}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U2', 'power_fet': 'Q1', 'button': 'SW1'}, anchored=['DRV', 'Delay', 'Done', 'GND', 'VDD'])
kit.export()
