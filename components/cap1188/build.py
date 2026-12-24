"""CAP1188 8-key touch sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit CAP1188.brd in Adafruit-CAP1188-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted. The chip's regulator value in the Eagle file is MIC5225-3; the guide calls the output 3V."""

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
g = {'width': 17.78, 'height': 41.91, 'holes': [{'x': -6.35, 'y': -18.415, 'drill': 2.2}, {'x': 6.35, 'y': -18.415, 'drill': 2.2}, {'x': -6.35, 'y': 18.415, 'drill': 2.2}, {'x': 6.35, 'y': 18.415, 'drill': 2.2}], 'headers': [{'horiz': False, 'out': 1, 'pins': [{'x': 7.62, 'y': 15.24, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 7.62, 'y': 12.7, 'id': 'CS', 'label': 'CS'}, {'x': 7.62, 'y': 10.16, 'id': 'RST', 'label': 'RST'}, {'x': 7.62, 'y': 7.62, 'id': '3Vo', 'label': '3Vo'}, {'x': 7.62, 'y': 5.08, 'id': 'C1', 'label': 'C1'}, {'x': 7.62, 'y': 2.54, 'id': 'C2', 'label': 'C2'}, {'x': 7.62, 'y': 0.0, 'id': 'C3', 'label': 'C3'}, {'x': 7.62, 'y': -2.54, 'id': 'C4', 'label': 'C4'}, {'x': 7.62, 'y': -5.08, 'id': 'C5', 'label': 'C5'}, {'x': 7.62, 'y': -7.62, 'id': 'C6', 'label': 'C6'}, {'x': 7.62, 'y': -10.16, 'id': 'C7', 'label': 'C7'}, {'x': 7.62, 'y': -12.7, 'id': 'C8', 'label': 'C8'}, {'x': 7.62, 'y': -15.24, 'id': 'AD', 'label': 'AD'}]}, {'horiz': False, 'out': -1, 'pins': [{'x': -7.62, 'y': 15.24, 'id': 'SDA_MISO', 'label': 'SDA/MISO'}, {'x': -7.62, 'y': 12.7, 'id': 'SCK', 'label': 'SCK'}, {'x': -7.62, 'y': 10.16, 'id': 'VIN', 'label': 'VIN'}, {'x': -7.62, 'y': 7.62, 'id': 'GND', 'label': 'GND'}, {'x': -7.62, 'y': 5.08, 'id': 'L1', 'label': 'L1'}, {'x': -7.62, 'y': 2.54, 'id': 'L2', 'label': 'L2'}, {'x': -7.62, 'y': 0.0, 'id': 'L3', 'label': 'L3'}, {'x': -7.62, 'y': -2.54, 'id': 'L4', 'label': 'L4'}, {'x': -7.62, 'y': -5.08, 'id': 'L5', 'label': 'L5'}, {'x': -7.62, 'y': -7.62, 'id': 'L6', 'label': 'L6'}, {'x': -7.62, 'y': -10.16, 'id': 'L7', 'label': 'L7'}, {'x': -7.62, 'y': -12.7, 'id': 'L8', 'label': 'L8'}, {'x': -7.62, 'y': -15.24, 'id': 'IRQ', 'label': 'IRQ'}]}], 'other_th': [], 'smd': [{'name': 'U1', 'value': '', 'package': 'QFN24_4MM_SMSC', 'pads': [{'x': 2.01, 'y': -1.512, 'dx': 0.28, 'dy': 0.8}, {'x': 1.656, 'y': -1.865, 'dx': 0.28, 'dy': 0.8}, {'x': 1.303, 'y': -2.219, 'dx': 0.28, 'dy': 0.8}, {'x': 0.949, 'y': -2.573, 'dx': 0.28, 'dy': 0.8}, {'x': 0.595, 'y': -2.926, 'dx': 0.28, 'dy': 0.8}, {'x': 0.242, 'y': -3.28, 'dx': 0.28, 'dy': 0.8}, {'x': 0.242, 'y': -4.34, 'dx': 0.28, 'dy': 0.8}, {'x': 0.595, 'y': -4.694, 'dx': 0.28, 'dy': 0.8}, {'x': 0.949, 'y': -5.047, 'dx': 0.28, 'dy': 0.8}, {'x': 1.303, 'y': -5.401, 'dx': 0.28, 'dy': 0.8}, {'x': 1.656, 'y': -5.755, 'dx': 0.28, 'dy': 0.8}, {'x': 2.01, 'y': -6.108, 'dx': 0.28, 'dy': 0.8}, {'x': 3.07, 'y': -6.108, 'dx': 0.28, 'dy': 0.8}, {'x': 3.424, 'y': -5.755, 'dx': 0.28, 'dy': 0.8}, {'x': 3.777, 'y': -5.401, 'dx': 0.28, 'dy': 0.8}, {'x': 4.131, 'y': -5.047, 'dx': 0.28, 'dy': 0.8}, {'x': 4.485, 'y': -4.694, 'dx': 0.28, 'dy': 0.8}, {'x': 4.838, 'y': -4.34, 'dx': 0.28, 'dy': 0.8}, {'x': 4.838, 'y': -3.28, 'dx': 0.28, 'dy': 0.8}, {'x': 4.485, 'y': -2.926, 'dx': 0.28, 'dy': 0.8}, {'x': 4.131, 'y': -2.573, 'dx': 0.28, 'dy': 0.8}, {'x': 3.777, 'y': -2.219, 'dx': 0.28, 'dy': 0.8}, {'x': 3.424, 'y': -1.865, 'dx': 0.28, 'dy': 0.8}, {'x': 3.07, 'y': -1.512, 'dx': 0.28, 'dy': 0.8}, {'x': 2.54, 'y': -3.81, 'dx': 2.5, 'dy': 2.5}]}, {'name': 'R9', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -2.214, 'y': 15.06, 'dx': 1.3, 'dy': 1.5}, {'x': -0.314, 'y': 15.06, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R10', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -2.222, 'y': 13.195, 'dx': 1.3, 'dy': 1.5}, {'x': -0.322, 'y': 13.195, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R11', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': -3.084, 'y': -15.098, 'dx': 1.3, 'dy': 1.5}, {'x': -1.184, 'y': -15.098, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R12', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 1.692, 'y': 13.4, 'dx': 1.3, 'dy': 1.5}, {'x': 3.592, 'y': 13.4, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'R13', 'value': '150K', 'package': '_0805MP', 'pads': [{'x': 1.651, 'y': -15.113, 'dx': 1.2, 'dy': 1.3}, {'x': 3.683, 'y': -15.113, 'dx': 1.2, 'dy': 1.3}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 5.327, 'y': -14.136, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -3.282, 'y': 11.389, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U2', 'value': 'MIC5225-3', 'package': 'SOT23-5', 'pads': [{'x': 1.006, 'y': 10.537, 'dx': 0.55, 'dy': 1.2}, {'x': 0.056, 'y': 10.537, 'dx': 0.55, 'dy': 1.2}, {'x': -0.894, 'y': 10.537, 'dx': 0.55, 'dy': 1.2}, {'x': -0.894, 'y': 7.937, 'dx': 0.55, 'dy': 1.2}, {'x': 1.006, 'y': 7.937, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -2.852, 'y': 9.646, 'dx': 1.5, 'dy': 1.3}, {'x': -2.852, 'y': 7.746, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 1.364, 'y': 6.315, 'dx': 1.3, 'dy': 1.5}, {'x': -0.536, 'y': 6.315, 'dx': 1.3, 'dy': 1.5}]}, {'name': 'LED1', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': 5.08, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': 5.08, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED2', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': 2.54, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': 2.54, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED3', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': 0.0, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -0.0, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED4', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': -2.54, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -2.54, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED5', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': -5.08, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -5.08, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED6', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': -7.62, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -7.62, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED7', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': -10.16, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -10.16, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED8', 'value': '', 'package': 'CHIPLED_0805', 'pads': [{'x': -4.352, 'y': -12.7, 'dx': 1.2, 'dy': 1.2}, {'x': -2.252, 'y': -12.7, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '470', 'package': 'RESPACK_4X0603', 'pads': [{'x': 1.284, 'y': 4.761, 'dx': 0.9, 'dy': 0.45}, {'x': -0.416, 'y': 4.761, 'dx': 0.9, 'dy': 0.45}, {'x': 1.284, 'y': 3.861, 'dx': 0.9, 'dy': 0.45}, {'x': 1.284, 'y': 3.061, 'dx': 0.9, 'dy': 0.45}, {'x': 1.284, 'y': 2.161, 'dx': 0.9, 'dy': 0.45}, {'x': -0.416, 'y': 2.161, 'dx': 0.9, 'dy': 0.45}, {'x': -0.416, 'y': 3.861, 'dx': 0.9, 'dy': 0.45}, {'x': -0.416, 'y': 3.061, 'dx': 0.9, 'dy': 0.45}]}, {'name': 'R2', 'value': '470', 'package': 'RESPACK_4X0603', 'pads': [{'x': 3.062, 'y': -10.134, 'dx': 0.9, 'dy': 0.45}, {'x': 1.362, 'y': -10.134, 'dx': 0.9, 'dy': 0.45}, {'x': 3.062, 'y': -11.034, 'dx': 0.9, 'dy': 0.45}, {'x': 3.062, 'y': -11.834, 'dx': 0.9, 'dy': 0.45}, {'x': 3.062, 'y': -12.734, 'dx': 0.9, 'dy': 0.45}, {'x': 1.362, 'y': -12.734, 'dx': 0.9, 'dy': 0.45}, {'x': 1.362, 'y': -11.034, 'dx': 0.9, 'dy': 0.45}, {'x': 1.362, 'y': -11.834, 'dx': 0.9, 'dy': 0.45}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U1', 'reg': 'U2'}, anchored=['3Vo', 'AD', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'CS', 'GND', 'IRQ', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'MOSI', 'RST', 'SCK', 'SDA_MISO', 'VIN'])
kit.export()
