"""1.14 inch 240x135 colour TFT with microSD (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit 1.14-inch 240x135 Color TFT.brd in Adafruit-1.14-inch-240x135-TFT-PCB. Components are simplified boxes. Header pins are drawn fitted."""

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
g = {'width': 31.75, 'height': 27.813, 'holes': [{'x': -11.557, 'y': 8.826, 'drill': 0.6}, {'x': -12.446, 'y': 8.826, 'drill': 0.6}, {'x': -13.335, 'y': 8.826, 'drill': 0.6}, {'x': -14.224, 'y': 8.826, 'drill': 0.6}, {'x': -15.113, 'y': 8.826, 'drill': 0.6}, {'x': 15.113, 'y': 8.826, 'drill': 0.6}, {'x': 14.224, 'y': 8.826, 'drill': 0.6}, {'x': 13.335, 'y': 8.826, 'drill': 0.6}, {'x': 12.446, 'y': 8.826, 'drill': 0.6}, {'x': 11.557, 'y': 8.826, 'drill': 0.6}, {'x': -13.335, 'y': 11.367, 'drill': 2.5}, {'x': 13.335, 'y': 11.367, 'drill': 2.5}, {'x': -15.367, 'y': -0.318, 'drill': 1.0}, {'x': -15.367, 'y': -0.318, 'drill': 1.0}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 12.7, 'y': -11.494, 'id': 'Vin', 'label': 'Vin'}, {'x': 10.16, 'y': -11.494, 'id': '3V', 'label': '3V'}, {'x': 7.62, 'y': -11.494, 'id': 'GND', 'label': 'GND'}, {'x': 5.08, 'y': -11.494, 'id': 'SCK', 'label': 'SCK'}, {'x': 2.54, 'y': -11.494, 'id': 'MISO', 'label': 'MISO'}, {'x': 0.0, 'y': -11.494, 'id': 'MOSI', 'label': 'MOSI'}, {'x': -2.54, 'y': -11.494, 'id': 'TFTCS', 'label': 'TFTCS'}, {'x': -5.08, 'y': -11.494, 'id': 'RST', 'label': 'RST'}, {'x': -7.62, 'y': -11.493, 'id': 'DC', 'label': 'DC'}, {'x': -10.16, 'y': -11.493, 'id': 'SDCS', 'label': 'SDCS'}, {'x': -12.7, 'y': -11.493, 'id': 'LIT', 'label': 'LIT'}]}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -14.351, 'y': -5.144, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -3.302, 'y': 2.603, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'IC5', 'value': 'APX803', 'package': 'SOT23', 'pads': [{'x': 9.609, 'y': -6.921, 'dx': 1.4, 'dy': 1.0}, {'x': 7.409, 'y': -7.871, 'dx': 1.4, 'dy': 1.0}, {'x': 7.409, 'y': -5.971, 'dx': 1.4, 'dy': 1.0}]}, {'name': 'R2', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 5.715, 'y': -7.596, 'dx': 1.0, 'dy': 1.075}, {'x': 5.715, 'y': -9.296, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'CN1', 'value': '', 'package': 'MICROSD', 'pads': [{'x': -13.54, 'y': 5.76, 'dx': 1.9, 'dy': 1.4}, {'x': -14.44, 'y': -7.44, 'dx': 1.9, 'dy': 1.4}, {'x': -0.44, 'y': 4.16, 'dx': 1.4, 'dy': 1.8}, {'x': -0.44, 'y': -1.84, 'dx': 1.4, 'dy': 1.8}, {'x': -10.64, 'y': 4.86, 'dx': 1.5, 'dy': 0.7}, {'x': -10.64, 'y': 3.76, 'dx': 1.5, 'dy': 0.7}, {'x': -11.04, 'y': 2.66, 'dx': 1.5, 'dy': 0.7}, {'x': -10.64, 'y': 1.56, 'dx': 1.5, 'dy': 0.7}, {'x': -11.04, 'y': 0.46, 'dx': 1.5, 'dy': 0.7}, {'x': -10.64, 'y': -0.64, 'dx': 1.5, 'dy': 0.7}, {'x': -10.24, 'y': -1.74, 'dx': 1.5, 'dy': 0.7}, {'x': -10.64, 'y': -2.84, 'dx': 1.5, 'dy': 0.7}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0805-NO', 'pads': [{'x': 4.511, 'y': 6.032, 'dx': 1.24, 'dy': 1.5}, {'x': 6.411, 'y': 6.032, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U3', 'value': '74HC4050D', 'package': 'SOIC16', 'pads': [{'x': 3.115, 'y': 2.857, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': 0.317, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': 4.128, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': 1.587, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': 0.317, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': 1.587, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': -0.953, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': -2.223, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': -2.223, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': -4.763, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': -0.953, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': -3.493, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': -3.493, 'dx': 2.2, 'dy': 0.6}, {'x': 3.115, 'y': -4.763, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': 2.857, 'dx': 2.2, 'dy': 0.6}, {'x': 8.315, 'y': 4.127, 'dx': 2.2, 'dy': 0.6}]}, {'name': 'U2', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': 11.115, 'y': -6.19, 'dx': 0.55, 'dy': 1.2}, {'x': 12.065, 'y': -6.19, 'dx': 0.55, 'dy': 1.2}, {'x': 13.015, 'y': -6.19, 'dx': 0.55, 'dy': 1.2}, {'x': 13.015, 'y': -3.589, 'dx': 0.55, 'dy': 1.2}, {'x': 11.115, 'y': -3.589, 'dx': 0.55, 'dy': 1.2}]}, {'name': 'C1', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 10.861, 'y': -1.842, 'dx': 1.24, 'dy': 1.5}, {'x': 12.761, 'y': -1.842, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C2', 'value': '10µF', 'package': '0805-NO', 'pads': [{'x': 13.777, 'y': -8.319, 'dx': 1.24, 'dy': 1.5}, {'x': 11.877, 'y': -8.319, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'R5', 'value': '22', 'package': '0603-NO', 'pads': [{'x': 10.287, 'y': 0.737, 'dx': 1.0, 'dy': 1.075}, {'x': 10.287, 'y': 2.437, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'Q1', 'value': 'MMBT2222', 'package': 'SOT23-WIDE', 'pads': [{'x': 12.827, 'y': 0.587, 'dx': 1.0, 'dy': 1.2}, {'x': 11.877, 'y': 2.587, 'dx': 1.0, 'dy': 1.2}, {'x': 13.777, 'y': 2.587, 'dx': 1.0, 'dy': 1.2}]}, {'name': 'R7', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': 12.231, 'y': 4.508, 'dx': 1.075, 'dy': 1.0}, {'x': 13.931, 'y': 4.508, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R8', 'value': '10K', 'package': '0603-NO', 'pads': [{'x': 10.795, 'y': 4.294, 'dx': 1.0, 'dy': 1.075}, {'x': 10.795, 'y': 5.994, 'dx': 1.0, 'dy': 1.075}]}], 'main': 'U3'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'tft': 'U3', 'sd': 'CN1'}, anchored=['3V', 'DC', 'GND', 'LIT', 'MISO', 'MOSI', 'RST', 'SCK', 'SDCS', 'TFTCS', 'Vin'])
kit.export()
