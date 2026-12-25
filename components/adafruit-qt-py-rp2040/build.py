"""QT Py RP2040 (Adafruit). Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit QT Py RP2040.brd in Adafruit-QT-Py-RP2040-PCB. Header pad names come from Adafruit's pin diagram or photo (see sources).  Chip and connectors are simplified boxes sized to their pads."""

import math
import kit, fam


def eagle_multi(g, colour, parts_at, anchored, t=1.6):
    """Breakout from Eagle geometry with one or more header rows.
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
        x, y = cx.get(ename, (0.0, 0.0))
        kit.part_anchor(pid, x, y, t + 2.2)


kit.start()
g = {'width': 17.78, 'height': 20.701, 'holes': [{'x': 0.0, 'y': 7.569, 'drill': 0.65}, {'x': 0.0, 'y': 7.569, 'drill': 0.65}], 'headers': [{'horiz': False, 'out': -1, 'pins': [{'x': -7.62, 'y': 7.62, 'id': 'A0', 'label': 'A0'}, {'x': -7.62, 'y': 5.08, 'id': 'A1', 'label': 'A1'}, {'x': -7.62, 'y': 2.54, 'id': 'A2', 'label': 'A2'}, {'x': -7.62, 'y': 0.0, 'id': 'A3', 'label': 'A3'}, {'x': -7.62, 'y': -2.54, 'id': 'SDA', 'label': 'SDA'}, {'x': -7.62, 'y': -5.08, 'id': 'SCL', 'label': 'SCL'}, {'x': -7.62, 'y': -7.62, 'id': 'TX', 'label': 'TX'}]}, {'horiz': False, 'out': 1, 'pins': [{'x': 7.62, 'y': 7.62, 'id': '5V', 'label': '5V'}, {'x': 7.62, 'y': 5.08, 'id': 'GND', 'label': 'GND'}, {'x': 7.62, 'y': 2.54, 'id': '3V', 'label': '3V'}, {'x': 7.62, 'y': 0.0, 'id': 'MO', 'label': 'MO'}, {'x': 7.62, 'y': -2.54, 'id': 'MI', 'label': 'MI'}, {'x': 7.62, 'y': -5.08, 'id': 'SCK', 'label': 'SCK'}, {'x': 7.62, 'y': -7.62, 'id': 'RX', 'label': 'RX'}]}], 'other_th': [(4.32, 8.779), (-4.32, 8.779), (-4.32, 4.599), (4.32, 4.599)], 'smd': [{'name': 'C8', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -1.128, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}, {'x': 0.772, 'y': -3.302, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': 4.394, 'y': 0.65, 'dx': 1.5, 'dy': 1.24}, {'x': 4.394, 'y': 2.55, 'dx': 1.5, 'dy': 1.24}]}, {'name': 'CONN1', 'value': 'STEMMA_I2C_QTSKINNY', 'package': 'JST_SH4_SKINNY', 'pads': [{'x': -2.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -1.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -3.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -0.38, 'y': -5.449, 'dx': 0.5, 'dy': 1.55}, {'x': -4.68, 'y': -9.349, 'dx': 1.2, 'dy': 1.8}, {'x': 0.92, 'y': -9.349, 'dx': 1.2, 'dy': 1.8}]}, {'name': 'U1', 'value': 'AP2112K-3.3', 'package': 'SOT23-5', 'pads': [{'x': 1.249, 'y': -1.623, 'dx': 1.2, 'dy': 0.55}, {'x': 1.249, 'y': -0.673, 'dx': 1.2, 'dy': 0.55}, {'x': 1.249, 'y': 0.277, 'dx': 1.2, 'dy': 0.55}, {'x': -1.351, 'y': 0.277, 'dx': 1.2, 'dy': 0.55}, {'x': -1.351, 'y': -1.623, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'LED1', 'value': 'WS2812B_SK6805_1515', 'package': 'SK6805_1515', 'pads': [{'x': 4.908, 'y': -3.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.008, 'y': -3.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.008, 'y': -4.45, 'dx': 0.5, 'dy': 0.5}, {'x': 4.908, 'y': -4.45, 'dx': 0.5, 'dy': 0.5}]}, {'name': 'D1', 'value': '  NSR0320', 'package': 'SOD-323_MINI', 'pads': [{'x': 2.832, 'y': 0.467, 'dx': 0.8, 'dy': 0.9}, {'x': 2.832, 'y': 2.607, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'U$8', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 0.0, 'y': 7.43, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'X2', 'value': 'USB Type C', 'package': 'USB_C_CUSB31-CFM2AX-01-X', 'pads': [{'x': 3.2, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': 2.4, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': 1.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 1.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 0.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': 0.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -0.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -0.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -1.25, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -1.75, 'y': 4.024, 'dx': 0.275, 'dy': 1.15}, {'x': -2.4, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}, {'x': -3.2, 'y': 4.024, 'dx': 0.575, 'dy': 1.15}]}, {'name': 'R12', 'value': '5.1K', 'package': '_0402NO', 'pads': [{'x': -3.848, 'y': 2.565, 'dx': 0.6, 'dy': 0.6}, {'x': -2.832, 'y': 2.565, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R13', 'value': '5.1K', 'package': '_0402NO', 'pads': [{'x': 1.537, 'y': 1.753, 'dx': 0.6, 'dy': 0.6}, {'x': 1.537, 'y': 2.769, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R9', 'value': '10K', 'package': '_0402NO', 'pads': [{'x': 2.603, 'y': -3.137, 'dx': 0.6, 'dy': 0.6}, {'x': 2.603, 'y': -4.153, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C16', 'value': '0.1uF', 'package': '_0402NO', 'pads': [{'x': 2.603, 'y': -2.032, 'dx': 0.6, 'dy': 0.6}, {'x': 2.603, 'y': -1.016, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R14', 'value': '27', 'package': '_0402NO', 'pads': [{'x': 0.419, 'y': 2.769, 'dx': 0.6, 'dy': 0.6}, {'x': 0.419, 'y': 1.753, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R15', 'value': '27', 'package': '_0402NO', 'pads': [{'x': -1.613, 'y': 2.642, 'dx': 0.6, 'dy': 0.6}, {'x': -1.613, 'y': 1.626, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -4.534, 'y': 1.097, 'dx': 0.9, 'dy': 0.9}, {'x': -2.934, 'y': 1.097, 'dx': 0.9, 'dy': 0.9}, {'x': -2.934, 'y': -3.003, 'dx': 0.9, 'dy': 0.9}, {'x': -4.534, 'y': -3.003, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': 2.819, 'y': -5.506, 'dx': 0.9, 'dy': 0.9}, {'x': 4.419, 'y': -5.506, 'dx': 0.9, 'dy': 0.9}, {'x': 4.419, 'y': -9.607, 'dx': 0.9, 'dy': 0.9}, {'x': 2.819, 'y': -9.607, 'dx': 0.9, 'dy': 0.9}]}], 'main': 'IC2'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'chip': 'IC2', 'usb': 'X2'}, anchored=['3V', '5V', 'A0', 'A1', 'A2', 'A3', 'GND', 'MI', 'MO', 'RX', 'SCK', 'SCL', 'SDA', 'TX'])
kit.export()
