"""INA260 current and power sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit INA260.brd in Adafruit-INA260-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted. The A0 and A1 jumper labels are not header pads and are not listed. The eight header labels alternate above and below the row; each was matched by row and order and checked against the guide's names."""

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
g = {'width': 22.86, 'height': 22.86, 'holes': [{'x': 8.89, 'y': 8.89, 'drill': 2.5}, {'x': -8.89, 'y': 8.89, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -8.89, 'y': -8.89, 'id': 'Vcc', 'label': 'Vcc'}, {'x': -6.35, 'y': -8.89, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -8.89, 'id': 'SCL', 'label': 'SCL'}, {'x': -1.27, 'y': -8.89, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -8.89, 'id': 'Alert', 'label': 'Alert'}, {'x': 3.81, 'y': -8.89, 'id': 'VBus', 'label': 'VBus'}, {'x': 6.35, 'y': -8.89, 'id': 'VinP', 'label': 'Vin+'}, {'x': 8.89, 'y': -8.89, 'id': 'VinM', 'label': 'Vin-'}]}], 'other_th': [(-2.54, 7.62), (2.54, 7.62)], 'smd': [{'name': 'C1', 'value': '1uF', 'package': '0603-NO', 'pads': [{'x': 4.331, 'y': -3.925, 'dx': 1.0, 'dy': 1.075}, {'x': 4.331, 'y': -5.625, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R1', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -2.35, 'y': -5.277, 'dx': 1.075, 'dy': 1.0}, {'x': -4.05, 'y': -5.277, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 1.169, 'y': -4.896, 'dx': 1.075, 'dy': 1.0}, {'x': 2.869, 'y': -4.896, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -7.077, 'y': -4.007, 'dx': 1.075, 'dy': 1.0}, {'x': -8.777, 'y': -4.007, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R4', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': -7.077, 'y': -2.489, 'dx': 1.075, 'dy': 1.0}, {'x': -8.777, 'y': -2.489, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'FID3', 'value': 'MICROBUILDER_FIDUCIAL""', 'package': 'MICROBUILDER_FIDUCIAL_1MM', 'pads': [{'x': 8.89, 'y': -5.944, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID4', 'value': 'MICROBUILDER_FIDUCIAL""', 'package': 'MICROBUILDER_FIDUCIAL_1MM', 'pads': [{'x': -10.211, 'y': 6.02, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'SJ3', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -8.89, 'y': -5.645, 'dx': 0.762, 'dy': 1.524}, {'x': -6.858, 'y': -5.645, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'SJ4', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -8.89, 'y': -0.813, 'dx': 0.762, 'dy': 1.524}, {'x': -6.858, 'y': -0.813, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'IC1', 'value': 'INA260', 'package': 'TSSOP16', 'pads': [{'x': -2.918, 'y': 1.005, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': 0.355, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -0.295, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -0.945, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -1.595, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -2.245, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -2.895, 'dx': 0.991, 'dy': 0.305}, {'x': -2.918, 'y': -3.545, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -3.545, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -2.895, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -2.245, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -1.595, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -0.945, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': -0.295, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': 0.355, 'dx': 0.991, 'dy': 0.305}, {'x': 2.918, 'y': 1.005, 'dx': 0.991, 'dy': 0.305}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_CLOSEDWIRE', 'pads': [{'x': 6.096, 'y': -3.81, 'dx': 1.6, 'dy': 1.168}, {'x': 6.096, 'y': -2.286, 'dx': 1.6, 'dy': 1.168}, {'x': 6.096, 'y': -3.048, 'dx': 0.203, 'dy': 0.635}]}], 'main': 'IC1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC1'}, anchored=['Alert', 'GND', 'SCL', 'SDA', 'VBus', 'Vcc', 'VinM', 'VinP'])
kit.export()
