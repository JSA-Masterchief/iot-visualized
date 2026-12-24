"""MAX31856 thermocouple amplifier (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit MAX31856.brd in Adafruit-MAX31856-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted."""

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
g = {'width': 24.13, 'height': 21.59, 'holes': [{'x': -9.525, 'y': 8.382, 'drill': 2.5}, {'x': 9.525, 'y': 8.382, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 10.16, 'y': -8.255, 'id': 'DRDY', 'label': 'DRDY'}, {'x': 7.62, 'y': -8.255, 'id': 'FLT', 'label': 'FLT'}, {'x': 5.08, 'y': -8.255, 'id': 'CS', 'label': 'CS'}, {'x': 2.54, 'y': -8.255, 'id': 'SDI', 'label': 'SDI'}, {'x': 0.0, 'y': -8.255, 'id': 'SDO', 'label': 'SDO'}, {'x': -2.54, 'y': -8.255, 'id': 'SCK', 'label': 'SCK'}, {'x': -5.08, 'y': -8.255, 'id': 'GND', 'label': 'GND'}, {'x': -7.62, 'y': -8.255, 'id': '3Vo', 'label': '3Vo'}, {'x': -10.16, 'y': -8.255, 'id': 'VIN', 'label': 'VIN'}]}], 'other_th': [(-1.8, 6.985), (1.7, 6.985)], 'smd': [{'name': 'U2', 'value': 'MAX31856', 'package': 'TSSOP14', 'pads': [{'x': 1.696, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': 1.046, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': 0.396, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': -0.254, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': -0.904, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': -1.554, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': -2.204, 'y': 0.378, 'dx': 0.305, 'dy': 0.991}, {'x': -2.204, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': -1.554, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': -0.904, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': -0.254, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': 0.396, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': 1.046, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}, {'x': 1.696, 'y': -5.458, 'dx': 0.305, 'dy': 0.991}]}, {'name': 'C1', 'value': '0.01uF', 'package': '0805_10MGAP', 'pads': [{'x': 3.683, 'y': -1.431, 'dx': 1.5, 'dy': 1.2}, {'x': 3.683, 'y': 0.669, 'dx': 1.5, 'dy': 1.2}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 0.95, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}, {'x': -0.95, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C3', 'value': '0.01uF', 'package': '0805-NO', 'pads': [{'x': -4.003, 'y': 0.508, 'dx': 1.3, 'dy': 1.5}, {'x': -5.903, 'y': 0.508, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -4.003, 'y': -4.953, 'dx': 1.3, 'dy': 1.5}, {'x': -5.903, 'y': -4.953, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C5', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': -4.003, 'y': -1.397, 'dx': 1.3, 'dy': 1.5}, {'x': -5.903, 'y': -1.397, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R1', 'value': '100', 'package': '0805-NO', 'pads': [{'x': 4.379, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}, {'x': 2.479, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R2', 'value': '100', 'package': '0805-NO', 'pads': [{'x': -4.379, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}, {'x': -2.479, 'y': 2.413, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'D1', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 10.668, 'y': -4.572, 'dx': 0.8, 'dy': 1.35}, {'x': 10.668, 'y': -2.032, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'D2', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 6.477, 'y': -4.572, 'dx': 0.8, 'dy': 1.35}, {'x': 6.477, 'y': -2.032, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'D3', 'value': '1N4148', 'package': 'SOD-323', 'pads': [{'x': 8.636, 'y': -4.572, 'dx': 0.8, 'dy': 1.35}, {'x': 8.636, 'y': -2.032, 'dx': 0.8, 'dy': 1.35}]}, {'name': 'R3', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 8.636, 'y': 0.701, 'dx': 1.5, 'dy': 1.3}, {'x': 8.636, 'y': 2.601, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R4', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 6.477, 'y': 0.701, 'dx': 1.5, 'dy': 1.3}, {'x': 6.477, 'y': 2.601, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R5', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 10.668, 'y': 0.701, 'dx': 1.5, 'dy': 1.3}, {'x': 10.668, 'y': 2.601, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 3.937, 'y': -4.318, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.668, 'y': 4.953, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U1', 'value': 'mic5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': -10.221, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -9.271, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -8.321, 'y': -2.57, 'dx': 0.55, 'dy': 1.2}, {'x': -8.321, 'y': 0.03, 'dx': 0.55, 'dy': 1.2}, {'x': -10.221, 'y': 0.03, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C6', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.221, 'y': -4.953, 'dx': 1.3, 'dy': 1.5}, {'x': -8.321, 'y': -4.953, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'C7', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.221, 'y': 2.286, 'dx': 1.3, 'dy': 1.5}, {'x': -8.321, 'y': 2.286, 'dx': 1.3, 'dy': 1.5}]}], 'main': 'U2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U2'}, anchored=['3Vo', 'CS', 'DRDY', 'FLT', 'GND', 'SCK', 'SDI', 'SDO', 'VIN'])
kit.export()
