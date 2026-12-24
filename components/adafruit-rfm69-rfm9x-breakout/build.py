"""RFM69HCW / RFM95 LoRa radio breakout (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit RFM+LoRa Breakout.brd. Components are simplified boxes. Header pins are drawn fitted. The Eagle file names the header rows JP3 (VIN to RST, G0) and JP1 (G1 to G5)."""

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
g = {'width': 25.4, 'height': 29.21, 'holes': [], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -10.414, 'y': -12.065, 'id': 'VIN', 'label': 'VIN'}, {'x': -7.874, 'y': -12.065, 'id': 'GND', 'label': 'GND'}, {'x': -5.334, 'y': -12.065, 'id': 'EN', 'label': 'EN'}, {'x': -2.794, 'y': -12.065, 'id': 'G0', 'label': 'G0'}, {'x': -0.254, 'y': -12.065, 'id': 'SCK', 'label': 'SCK'}, {'x': 2.286, 'y': -12.065, 'id': 'MISO', 'label': 'MISO'}, {'x': 4.826, 'y': -12.065, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 7.366, 'y': -12.065, 'id': 'CS', 'label': 'CS'}, {'x': 9.906, 'y': -12.065, 'id': 'RST', 'label': 'RST'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -10.414, 'y': 13.335, 'id': 'G1', 'label': 'G1'}, {'x': -7.874, 'y': 13.335, 'id': 'G2', 'label': 'G2'}, {'x': -5.334, 'y': 13.335, 'id': 'G3', 'label': 'G3'}, {'x': -2.794, 'y': 13.335, 'id': 'G4', 'label': 'G4'}, {'x': -0.254, 'y': 13.335, 'id': 'G5', 'label': 'G5'}]}], 'other_th': [(8.636, 9.906)], 'smd': [{'name': 'U1', 'value': 'RFM69HCW', 'package': 'RFMHCW_SMT', 'pads': [{'x': 8.778, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': 6.778, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': 4.778, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': 2.778, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': 0.778, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': -1.222, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': -3.222, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': -5.222, 'y': 8.227, 'dx': 0.8, 'dy': 2.0}, {'x': -5.222, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': -3.222, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': -1.222, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': 0.778, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': 2.778, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': 4.778, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': 6.778, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}, {'x': 8.778, 'y': -7.973, 'dx': 0.8, 'dy': 2.0}]}, {'name': 'U2', 'value': '74HC4050D', 'package': 'TSSOP16', 'pads': [{'x': -7.377, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -8.027, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -8.677, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -9.327, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -9.977, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -10.627, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -11.277, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -11.927, 'y': 6.855, 'dx': 0.305, 'dy': 0.991}, {'x': -11.927, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -11.277, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -10.627, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -9.977, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -9.327, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -8.677, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -8.027, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}, {'x': -7.377, 'y': 1.019, 'dx': 0.305, 'dy': 0.991}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 2.54, 'y': 11.369, 'dx': 1.5, 'dy': 1.24}, {'x': 2.54, 'y': 13.269, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'U3', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': -11.364, 'y': -6.888, 'dx': 0.55, 'dy': 1.2}, {'x': -10.414, 'y': -6.888, 'dx': 0.55, 'dy': 1.2}, {'x': -9.464, 'y': -6.888, 'dx': 0.55, 'dy': 1.2}, {'x': -9.464, 'y': -4.288, 'dx': 0.55, 'dy': 1.2}, {'x': -11.364, 'y': -4.288, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -11.491, 'y': -9.017, 'dx': 1.24, 'dy': 1.5}, {'x': -9.591, 'y': -9.017, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -10.922, 'y': -0.447, 'dx': 1.5, 'dy': 1.24}, {'x': -10.922, 'y': -2.347, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'FID1', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 8.255, 'y': -5.461, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL""', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -5.207, 'y': 1.143, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R1', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -7.62, 'y': -7.051, 'dx': 1.5, 'dy': 1.24}, {'x': -7.62, 'y': -8.951, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'X1', 'value': 'uFL/SMA', 'package': 'SMA_EDGELAUNCH_UFL', 'pads': [{'x': 11.176, 'y': 12.446, 'dx': 1.524, 'dy': 4.064}, {'x': 6.096, 'y': 12.446, 'dx': 1.524, 'dy': 4.064}, {'x': 8.636, 'y': 11.43, 'dx': 1.016, 'dy': 2.032}, {'x': 11.176, 'y': 12.446, 'dx': 1.524, 'dy': 4.064}, {'x': 6.096, 'y': 12.446, 'dx': 1.524, 'dy': 4.064}]}, {'name': 'R2', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -7.62, 'y': -3.622, 'dx': 1.5, 'dy': 1.24}, {'x': -7.62, 'y': -5.522, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'R3', 'value': '100K', 'package': '0805-NO', 'pads': [{'x': -7.305, 'y': -2.032, 'dx': 1.24, 'dy': 1.5}, {'x': -9.205, 'y': -2.032, 'dx': 1.24, 'dy': 1.5}]}], 'main': 'U1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'radio': 'U1', 'shifter': 'U2', 'regulator': 'U3'}, anchored=['CS', 'EN', 'G0', 'G1', 'G2', 'G3', 'G4', 'G5', 'GND', 'MISO', 'MOSI', 'RST', 'SCK', 'VIN'])
kit.export()
