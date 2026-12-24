"""Ultimate GPS breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit Ultimate GPS.brd in Adafruit-Ultimate-GPS. Components are simplified boxes. Header pins are drawn fitted."""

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
g = {'width': 25.4, 'height': 34.29, 'holes': [{'x': -0.508, 'y': 0.381, 'drill': 3.0}, {'x': -10.16, 'y': 14.605, 'drill': 2.5}, {'x': 10.16, 'y': 14.605, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 10.16, 'y': -15.113, 'id': 'PPS', 'label': 'PPS'}, {'x': 7.62, 'y': -15.113, 'id': 'VIN', 'label': 'VIN'}, {'x': 5.08, 'y': -15.113, 'id': 'GND', 'label': 'GND'}, {'x': 2.54, 'y': -15.113, 'id': 'RX', 'label': 'RX'}, {'x': 0.0, 'y': -15.113, 'id': 'TX', 'label': 'TX'}, {'x': -2.54, 'y': -15.113, 'id': 'FIX', 'label': 'FIX'}, {'x': -5.08, 'y': -15.113, 'id': 'VBAT', 'label': 'VBAT'}, {'x': -7.62, 'y': -15.113, 'id': 'EN', 'label': 'EN'}, {'x': -10.16, 'y': -15.113, 'id': '3_3V', 'label': '3.3V'}]}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'FGPMMOPA6H', 'package': 'FGPMMOPA6H', 'pads': [{'x': -7.258, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': -5.758, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': -4.258, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': -2.758, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': -1.258, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 0.242, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 1.742, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 3.242, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 4.742, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 6.242, 'y': -7.619, 'dx': 1.0, 'dy': 2.0}, {'x': 6.242, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': 4.742, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': 3.242, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': 1.742, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': 0.242, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': -1.258, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': -2.758, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': -4.258, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': -5.758, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}, {'x': -7.258, 'y': 8.381, 'dx': 1.0, 'dy': 2.0}]}, {'name': 'U2', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': 8.987, 'y': 0.799, 'dx': 1.2, 'dy': 0.55}, {'x': 8.987, 'y': -0.151, 'dx': 1.2, 'dy': 0.55}, {'x': 8.987, 'y': -1.101, 'dx': 1.2, 'dy': 0.55}, {'x': 11.587, 'y': -1.101, 'dx': 1.2, 'dy': 0.55}, {'x': 11.587, 'y': 0.799, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'LED1', 'value': 'RED', 'package': 'CHIPLED_0805', 'pads': [{'x': -10.517, 'y': 3.776, 'dx': 1.2, 'dy': 1.2}, {'x': -10.517, 'y': 5.876, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '1K', 'package': '0805-NO', 'pads': [{'x': -10.565, 'y': -0.188, 'dx': 1.5, 'dy': 1.24}, {'x': -10.565, 'y': 1.712, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 9.271, 'y': 6.821, 'dx': 1.5, 'dy': 1.24}, {'x': 9.271, 'y': 8.721, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R2', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 9.271, 'y': 4.609, 'dx': 1.5, 'dy': 1.24}, {'x': 9.271, 'y': 2.709, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 11.303, 'y': 6.773, 'dx': 1.5, 'dy': 1.24}, {'x': 11.303, 'y': 8.673, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'FB1', 'value': 'Ferrite', 'package': '0805-NO', 'pads': [{'x': 11.303, 'y': 2.709, 'dx': 1.5, 'dy': 1.24}, {'x': 11.303, 'y': 4.609, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 9.337, 'y': -2.818, 'dx': 1.24, 'dy': 1.5}, {'x': 11.237, 'y': -2.818, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 9.144, 'y': -7.62, 'dx': 0.8, 'dy': 1.35}, {'x': 9.144, 'y': -5.08, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'R3', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 11.025, 'y': -7.681, 'dx': 1.5, 'dy': 1.24}, {'x': 11.025, 'y': -5.781, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 11.43, 'y': 11.62, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.645, 'y': -7.511, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U$20', 'value': 'U.FL', 'package': 'U.FL', 'pads': [{'x': 7.598, 'y': 11.811, 'dx': 0.85, 'dy': 2.2}, {'x': 4.848, 'y': 11.811, 'dx': 0.85, 'dy': 2.2}, {'x': 6.223, 'y': 10.286, 'dx': 1.0, 'dy': 1.05}, {'x': 6.223, 'y': 13.336, 'dx': 1.0, 'dy': 1.05}]}, {'name': 'D2', 'value': 'CUS520', 'package': 'SOD-323', 'pads': [{'x': -10.287, 'y': -5.461, 'dx': 0.8, 'dy': 1.35}, {'x': -10.287, 'y': -2.921, 'dx': 0.8, 'dy': 1.35}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'gps': 'U1'}, anchored=['3_3V', 'EN', 'FIX', 'GND', 'PPS', 'RX', 'TX', 'VIN'])
kit.export()
