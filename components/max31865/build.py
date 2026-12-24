"""MAX31865 RTD amplifier (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit MAX31865.brd in Adafruit-MAX31865-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted. The RTD+, RTD-, F+ and F- pads are on the terminal blocks and are drawn, not listed."""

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
g = {'width': 25.4, 'height': 27.94, 'holes': [{'x': -10.16, 'y': 11.43, 'drill': 2.5}, {'x': 10.16, 'y': 11.43, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -11.303, 'id': 'VIN', 'label': 'VIN'}, {'x': -6.35, 'y': -11.303, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -11.303, 'id': '3V3', 'label': '3V3'}, {'x': -1.27, 'y': -11.303, 'id': 'CLK', 'label': 'CLK'}, {'x': 1.27, 'y': -11.303, 'id': 'SDO', 'label': 'SDO'}, {'x': 3.81, 'y': -11.303, 'id': 'SDI', 'label': 'SDI'}, {'x': 6.35, 'y': -11.303, 'id': 'CS', 'label': 'CS'}, {'x': 8.89, 'y': -11.303, 'id': 'RDY', 'label': 'RDY'}]}], 'other_th': [(1.756, 10.287), (5.256, 10.287), (-5.229, 10.287), (-1.729, 10.287)], 'smd': [{'name': 'U1', 'value': 'MAX31865', 'package': 'QFN20_4MM_0.65MM', 'pads': [{'x': -1.808, 'y': -4.499, 'dx': 0.35, 'dy': 0.95}, {'x': -1.158, 'y': -4.499, 'dx': 0.35, 'dy': 0.95}, {'x': -0.508, 'y': -4.499, 'dx': 0.35, 'dy': 0.95}, {'x': 0.142, 'y': -4.499, 'dx': 0.35, 'dy': 0.95}, {'x': 0.792, 'y': -4.499, 'dx': 0.35, 'dy': 0.95}, {'x': 1.832, 'y': -3.459, 'dx': 0.95, 'dy': 0.35}, {'x': 1.832, 'y': -2.809, 'dx': 0.95, 'dy': 0.35}, {'x': 1.832, 'y': -2.159, 'dx': 0.95, 'dy': 0.35}, {'x': 1.832, 'y': -1.509, 'dx': 0.95, 'dy': 0.35}, {'x': 1.832, 'y': -0.859, 'dx': 0.95, 'dy': 0.35}, {'x': 0.792, 'y': 0.181, 'dx': 0.35, 'dy': 0.95}, {'x': 0.142, 'y': 0.181, 'dx': 0.35, 'dy': 0.95}, {'x': -0.508, 'y': 0.181, 'dx': 0.35, 'dy': 0.95}, {'x': -1.158, 'y': 0.181, 'dx': 0.35, 'dy': 0.95}, {'x': -1.808, 'y': 0.181, 'dx': 0.35, 'dy': 0.95}, {'x': -2.848, 'y': -0.859, 'dx': 0.95, 'dy': 0.35}, {'x': -2.848, 'y': -1.509, 'dx': 0.95, 'dy': 0.35}, {'x': -2.848, 'y': -2.159, 'dx': 0.95, 'dy': 0.35}, {'x': -2.848, 'y': -2.809, 'dx': 0.95, 'dy': 0.35}, {'x': -2.848, 'y': -3.459, 'dx': 0.95, 'dy': 0.35}, {'x': -0.508, 'y': -2.159, 'dx': 3.25, 'dy': 3.25}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -9.078, 'y': 0.889, 'dx': 1.24, 'dy': 1.5}, {'x': -7.178, 'y': 0.889, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 3.622, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}, {'x': 5.522, 'y': -4.191, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R1', 'value': '430Ω / 4300Ω 0.1%', 'package': '0805-NO', 'pads': [{'x': 5.776, 'y': -2.032, 'dx': 1.24, 'dy': 1.5}, {'x': 3.876, 'y': -2.032, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C3', 'value': '100nF', 'package': '0805-NO', 'pads': [{'x': 0.95, 'y': 2.286, 'dx': 1.24, 'dy': 1.5}, {'x': -0.95, 'y': 2.286, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_2WAY_OPEN_NOPASTE', 'pads': [{'x': 4.191, 'y': 2.032, 'dx': 1.168, 'dy': 1.6}, {'x': 6.985, 'y': 2.032, 'dx': 1.168, 'dy': 1.6}, {'x': 5.588, 'y': 2.032, 'dx': 1.168, 'dy': 1.6}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 2.667, 'y': 5.08, 'dx': 0.762, 'dy': 1.524}, {'x': 4.699, 'y': 5.08, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ4', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -4.572, 'y': 5.08, 'dx': 0.762, 'dy': 1.524}, {'x': -2.54, 'y': 5.08, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 11.049, 'y': 7.747, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -11.43, 'y': -10.414, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U3', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': -9.078, 'y': -5.999, 'dx': 0.55, 'dy': 1.2}, {'x': -8.128, 'y': -5.999, 'dx': 0.55, 'dy': 1.2}, {'x': -7.178, 'y': -5.999, 'dx': 0.55, 'dy': 1.2}, {'x': -7.178, 'y': -3.399, 'dx': 0.55, 'dy': 1.2}, {'x': -9.078, 'y': -3.399, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C4', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.078, 'y': -8.001, 'dx': 1.24, 'dy': 1.5}, {'x': -7.178, 'y': -8.001, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C5', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -9.078, 'y': -1.397, 'dx': 1.24, 'dy': 1.5}, {'x': -7.178, 'y': -1.397, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R6', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 5.842, 'y': -6.416, 'dx': 1.5, 'dy': 1.24}, {'x': 5.842, 'y': -8.316, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R7', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 9.906, 'y': -6.162, 'dx': 1.5, 'dy': 1.24}, {'x': 9.906, 'y': -8.062, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R8', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -5.461, 'y': -6.289, 'dx': 1.5, 'dy': 1.24}, {'x': -5.461, 'y': -8.189, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 3.81, 'y': -8.636, 'dx': 0.8, 'dy': 1.35}, {'x': 3.81, 'y': -6.096, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'D2', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': -1.143, 'y': -8.001, 'dx': 1.35, 'dy': 0.8}, {'x': -3.683, 'y': -8.001, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'D3', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 7.874, 'y': -8.382, 'dx': 0.8, 'dy': 1.35}, {'x': 7.874, 'y': -5.842, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'FB1', 'value': '', 'package': '0805-NO', 'pads': [{'x': 1.143, 'y': -6.416, 'dx': 1.5, 'dy': 1.24}, {'x': 1.143, 'y': -8.316, 'dx': 1.5, 'dy': 1.24}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'reg': 'U3'}, anchored=['3V3', 'CLK', 'CS', 'GND', 'RDY', 'SDI', 'SDO', 'VIN'])
kit.export()
