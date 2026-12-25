"""Micro-Lipo charger for LiPoly battery, USB-C jack (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit USB C microlipo charger.brd. Components are simplified boxes. Header pins are drawn fitted. The 5-pin header is the only one on the board and it is fully labelled. The battery JST connector is drawn but not listed as a header pin."""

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
g = {'width': 22.86, 'height': 19.05, 'holes': [{'x': 8.89, 'y': -6.985, 'drill': 2.5}, {'x': 8.89, 'y': 6.985, 'drill': 2.5}, {'x': -8.89, 'y': -6.985, 'drill': 2.5}, {'x': -8.89, 'y': 6.985, 'drill': 2.5}, {'x': -12.573, 'y': 0.0, 'drill': 0.65}, {'x': -12.573, 'y': 0.0, 'drill': 0.65}], 'headers': [{'horiz': True, 'out': 1, 'pins': [{'x': -5.08, 'y': 6.985, 'id': '5V', 'label': '5V'}, {'x': -2.54, 'y': 6.985, 'id': 'DM', 'label': 'D-'}, {'x': 0.0, 'y': 6.985, 'id': 'DP', 'label': 'D+'}, {'x': 2.54, 'y': 6.985, 'id': 'GND', 'label': 'GND'}, {'x': 5.08, 'y': 6.985, 'id': 'BAT', 'label': 'BAT'}]}], 'other_th': [(-9.973, 4.32), (-9.973, -4.32), (-5.793, -4.32), (-5.793, 4.32)], 'smd': [{'name': 'U1', 'value': 'MCP73831T-2ACI/OT', 'package': 'SOT23-5', 'pads': [{'x': 0.157, 'y': -0.569, 'dx': 1.2, 'dy': 0.55}, {'x': 0.157, 'y': 0.381, 'dx': 1.2, 'dy': 0.55}, {'x': 0.157, 'y': 1.331, 'dx': 1.2, 'dy': 0.55}, {'x': -2.443, 'y': 1.331, 'dx': 1.2, 'dy': 0.55}, {'x': -2.443, 'y': -0.569, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'LED1', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 5.715, 'y': -8.226, 'dx': 1.2, 'dy': 1.2}, {'x': 5.715, 'y': -6.126, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'LED2', 'value': 'GREEN', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 3.048, 'y': -8.226, 'dx': 1.2, 'dy': 1.2}, {'x': 3.048, 'y': -6.126, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'R1', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 2.286, 'y': -4.47, 'dx': 1.0, 'dy': 1.075}, {'x': 2.286, 'y': -2.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '470', 'package': '0603-NO', 'pads': [{'x': 0.762, 'y': -4.47, 'dx': 1.0, 'dy': 1.075}, {'x': 0.762, 'y': -2.77, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'CN2', 'value': 'JSTPH', 'package': 'JSTPH2', 'pads': [{'x': 4.174, 'y': 1.0, 'dx': 4.6, 'dy': 1.0}, {'x': 4.174, 'y': -1.0, 'dx': 4.6, 'dy': 1.0}, {'x': 9.374, 'y': 3.4, 'dx': 3.4, 'dy': 1.6}, {'x': 9.374, 'y': -3.4, 'dx': 3.4, 'dy': 1.6}]}, {'name': 'C1', 'value': '10µF', 'package': '0805-NO@1', 'pads': [{'x': -2.286, 'y': 2.923, 'dx': 1.5, 'dy': 1.3}, {'x': -2.286, 'y': 4.824, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'C2', 'value': '10µF', 'package': '0805-NO@1', 'pads': [{'x': -0.127, 'y': 2.923, 'dx': 1.5, 'dy': 1.3}, {'x': -0.127, 'y': 4.824, 'dx': 1.5, 'dy': 1.3}]}, {'name': 'R3', 'value': '10K\\', 'package': '0603-NO', 'pads': [{'x': -2.438, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}, {'x': -0.738, 'y': -2.032, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -6.223, 'y': -8.572, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R4', 'value': '2.2K', 'package': '0603-NO', 'pads': [{'x': -4.445, 'y': -8.343, 'dx': 1.0, 'dy': 1.075}, {'x': -4.445, 'y': -6.643, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'SJ1', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': -2.667, 'y': -8.382, 'dx': 0.762, 'dy': 1.524}, {'x': -0.635, 'y': -8.382, 'dx': 0.762, 'dy': 1.524}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 6.35, 'y': 5.08, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'X2', 'value': '', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': -5.218, 'y': 3.2, 'dx': 1.15, 'dy': 0.575}, {'x': -5.218, 'y': 2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -5.218, 'y': 1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': 1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': 0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': 0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': -0.25, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': -0.75, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': -1.25, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': -1.75, 'dx': 1.15, 'dy': 0.275}, {'x': -5.218, 'y': -2.4, 'dx': 1.15, 'dy': 0.575}, {'x': -5.218, 'y': -3.2, 'dx': 1.15, 'dy': 0.575}]}, {'name': 'R5', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -1.055, 'y': -3.81, 'dx': 1.075, 'dy': 1.0}, {'x': -2.755, 'y': -3.81, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R6', 'value': '5.1K', 'package': '0603-NO', 'pads': [{'x': -1.055, 'y': -5.334, 'dx': 1.075, 'dy': 1.0}, {'x': -2.755, 'y': -5.334, 'dx': 1.075, 'dy': 1.0}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'charger': 'U1', 'usb_c': 'X2', 'status_leds': 'LED1'}, anchored=['5V', 'BAT', 'DM', 'DP', 'GND'])
kit.export()
