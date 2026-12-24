"""AS7262 6-channel visible light sensor (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels, and component positions come from Adafruit's Eagle file Adafruit AS7262.brd in Adafruit-AS7262-Breakout-PCB. Chips and connectors are simplified boxes. Header pins are drawn fitted. The INT pad and the FTDI-friend header are drawn and not listed."""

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
g = {'width': 27.94, 'height': 25.4, 'holes': [{'x': 11.43, 'y': -10.16, 'drill': 2.5}, {'x': -11.43, 'y': -10.16, 'drill': 2.5}, {'x': 11.43, 'y': 10.16, 'drill': 2.5}, {'x': -11.43, 'y': 10.16, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -7.62, 'y': -10.16, 'id': 'VIN', 'label': 'VIN'}, {'x': -5.08, 'y': -10.16, 'id': '3V3', 'label': '3V3'}, {'x': -2.54, 'y': -10.16, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -10.16, 'id': 'SCL', 'label': 'SCL'}, {'x': 2.54, 'y': -10.16, 'id': 'SDA', 'label': 'SDA'}, {'x': 5.08, 'y': -10.16, 'id': 'RST', 'label': 'RST'}]}], 'other_th': [(7.62, -10.16), (7.62, -1.27), (7.62, 1.27), (-7.62, 10.16), (-5.08, 10.16), (-2.54, 10.16), (0.0, 10.16), (2.54, 10.16), (5.08, 10.16), (7.62, 10.16)], 'smd': [{'name': 'U2', 'value': 'AS7262-BLGT', 'package': 'AS726X_LGA20', 'pads': [{'x': 2.2, 'y': -1.3, 'dx': 1.1, 'dy': 0.3}, {'x': 2.2, 'y': -0.65, 'dx': 1.1, 'dy': 0.3}, {'x': 2.2, 'y': -0.0, 'dx': 1.1, 'dy': 0.3}, {'x': 2.2, 'y': 0.65, 'dx': 1.1, 'dy': 0.3}, {'x': 2.2, 'y': 1.3, 'dx': 1.1, 'dy': 0.3}, {'x': 1.3, 'y': 2.3, 'dx': 0.3, 'dy': 1.1}, {'x': 0.65, 'y': 2.3, 'dx': 0.3, 'dy': 1.1}, {'x': 0.0, 'y': 2.3, 'dx': 0.3, 'dy': 1.1}, {'x': -0.65, 'y': 2.3, 'dx': 0.3, 'dy': 1.1}, {'x': -1.3, 'y': 2.3, 'dx': 0.3, 'dy': 1.1}, {'x': -2.2, 'y': 1.3, 'dx': 1.1, 'dy': 0.3}, {'x': -2.2, 'y': 0.65, 'dx': 1.1, 'dy': 0.3}, {'x': -2.2, 'y': 0.0, 'dx': 1.1, 'dy': 0.3}, {'x': -2.2, 'y': -0.65, 'dx': 1.1, 'dy': 0.3}, {'x': -2.2, 'y': -1.3, 'dx': 1.1, 'dy': 0.3}, {'x': -1.3, 'y': -2.3, 'dx': 0.3, 'dy': 1.1}, {'x': -0.65, 'y': -2.3, 'dx': 0.3, 'dy': 1.1}, {'x': -0.0, 'y': -2.3, 'dx': 0.3, 'dy': 1.1}, {'x': 0.65, 'y': -2.3, 'dx': 0.3, 'dy': 1.1}, {'x': 1.3, 'y': -2.3, 'dx': 0.3, 'dy': 1.1}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -10.795, 'y': -6.858, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID3', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 11.684, 'y': 4.064, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U1', 'value': 'AT25SF041-SSHD-B', 'package': 'SOIC8_150MIL', 'pads': [{'x': -2.6, 'y': 6.604, 'dx': 2.2, 'dy': 0.6}, {'x': 2.6, 'y': 6.604, 'dx': 2.2, 'dy': 0.6}, {'x': -2.6, 'y': 7.874, 'dx': 2.2, 'dy': 0.6}, {'x': -2.6, 'y': 5.334, 'dx': 2.2, 'dy': 0.6}, {'x': -2.6, 'y': 4.064, 'dx': 2.2, 'dy': 0.6}, {'x': 2.6, 'y': 7.874, 'dx': 2.2, 'dy': 0.6}, {'x': 2.6, 'y': 5.334, 'dx': 2.2, 'dy': 0.6}, {'x': 2.6, 'y': 4.064, 'dx': 2.2, 'dy': 0.6}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.983, 'y': 1.016, 'dx': 1.24, 'dy': 1.5}, {'x': -9.083, 'y': 1.016, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 11.176, 'y': -0.95, 'dx': 1.5, 'dy': 1.24}, {'x': 11.176, 'y': 0.95, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'D1', 'value': 'L130-5780001400001', 'package': 'EVERLIGHT_45-21', 'pads': [{'x': -5.334, 'y': -1.45, 'dx': 1.4, 'dy': 1.4}, {'x': -5.334, 'y': 1.45, 'dx': 1.4, 'dy': 1.4}]}, {'name': 'R2', 'value': '10K', 'package': '0805-NO', 'pads': [{'x': 5.08, 'y': 7.681, 'dx': 1.5, 'dy': 1.24}, {'x': 5.08, 'y': 5.781, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'UART', 'value': '', 'package': 'SOLDERJUMPER_ARROW_NOPASTE', 'pads': [{'x': 7.239, 'y': 5.588, 'dx': 1.524, 'dy': 0.762}, {'x': 7.239, 'y': 7.62, 'dx': 1.524, 'dy': 0.762}]}, {'name': 'U3', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': -11.11, 'y': -4.094, 'dx': 0.55, 'dy': 1.2}, {'x': -10.16, 'y': -4.094, 'dx': 0.55, 'dy': 1.2}, {'x': -9.21, 'y': -4.094, 'dx': 0.55, 'dy': 1.2}, {'x': -9.21, 'y': -1.494, 'dx': 0.55, 'dy': 1.2}, {'x': -11.11, 'y': -1.494, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -7.366, 'y': -4.511, 'dx': 1.5, 'dy': 1.24}, {'x': -7.366, 'y': -6.411, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'D3', 'value': 'IN4148', 'package': 'SOD-323', 'pads': [{'x': 4.064, 'y': -7.112, 'dx': 1.35, 'dy': 0.8}, {'x': 6.604, 'y': -7.112, 'dx': 1.35, 'dy': 0.8}]}, {'name': 'R7', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 5.93, 'y': -5.715, 'dx': 1.1, 'dy': 1.0}, {'x': 4.23, 'y': -5.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT363', 'pads': [{'x': 1.155, 'y': -6.869, 'dx': 0.5, 'dy': 0.5}, {'x': 1.905, 'y': -6.869, 'dx': 0.4, 'dy': 0.5}, {'x': 2.655, 'y': -6.869, 'dx': 0.5, 'dy': 0.5}, {'x': 2.655, 'y': -5.069, 'dx': 0.5, 'dy': 0.5}, {'x': 1.905, 'y': -5.069, 'dx': 0.4, 'dy': 0.5}, {'x': 1.155, 'y': -5.069, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'R8', 'value': '10k', 'package': 'RESPACK_4X0603_NO', 'pads': [{'x': -1.621, 'y': -6.819, 'dx': 0.45, 'dy': 0.9}, {'x': -1.621, 'y': -5.119, 'dx': 0.45, 'dy': 0.9}, {'x': -2.521, 'y': -6.819, 'dx': 0.45, 'dy': 0.9}, {'x': -3.321, 'y': -6.819, 'dx': 0.45, 'dy': 0.9}, {'x': -4.221, 'y': -6.819, 'dx': 0.45, 'dy': 0.9}, {'x': -4.221, 'y': -5.119, 'dx': 0.45, 'dy': 0.9}, {'x': -2.521, 'y': -5.119, 'dx': 0.45, 'dy': 0.9}, {'x': -3.321, 'y': -5.119, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'D2', 'value': 'GREEN', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': 8.636, 'y': -4.665, 'dx': 1.2, 'dy': 1.2}, {'x': 8.636, 'y': -6.765, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -7.493, 'y': -1.104, 'dx': 1.0, 'dy': 1.1}, {'x': -7.493, 'y': 0.596, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C5', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 4.23, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}, {'x': 5.93, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}]}], 'main': 'U2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'U2', 'reg': 'U3'}, anchored=['3V3', 'GND', 'RST', 'SCL', 'SDA', 'VIN'])
kit.export()
