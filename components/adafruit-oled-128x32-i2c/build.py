"""0.91 in 128x32 I2C OLED (Adafruit). Units: mm. Outline, holes, header pads with their silkscreen labels and the component positions come from Adafruit's Eagle file Adafruit OLED 128x32 Mono I2C.brd. Components are simplified boxes. Header pins are drawn fitted. The OLED panel is the only SMD element in the model; the driver and regulator sit on the bottom side, which the model does not draw."""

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
g = {'width': 34.0, 'height': 20.5, 'holes': [{'x': -15.0, 'y': -8.25, 'drill': 2.5}, {'x': -15.0, 'y': 8.25, 'drill': 2.5}, {'x': 15.0, 'y': 8.25, 'drill': 2.5}, {'x': 15.0, 'y': -8.25, 'drill': 2.5}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': 6.35, 'y': -7.996, 'id': 'VIN', 'label': 'VIN'}, {'x': 3.81, 'y': -7.996, 'id': '3_3V', 'label': '3.3V'}, {'x': 1.27, 'y': -7.996, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -7.996, 'id': 'RST', 'label': 'RST'}, {'x': -3.81, 'y': -7.996, 'id': 'SCL', 'label': 'SCL'}, {'x': -6.35, 'y': -7.996, 'id': 'SDA', 'label': 'SDA'}]}], 'other_th': [], 'smd': [{'name': 'LCD1', 'value': '', 'package': 'UG-2832HSWEG02_WRAPUNDER', 'pads': [{'x': 12.72, 'y': -3.87, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -3.25, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -2.63, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -2.01, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -1.39, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -0.77, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': -0.15, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 0.47, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 1.09, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 1.71, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 2.33, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 2.95, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 3.57, 'dx': 3.2, 'dy': 0.35}, {'x': 12.72, 'y': 4.19, 'dx': 3.2, 'dy': 0.35}]}], 'main': 'LCD1'}
eagle_multi(g, colour=(0.02, 0.02, 0.025), parts_at={'panel': 'LCD1'}, anchored=['3_3V', 'GND', 'RST', 'SCL', 'SDA', 'VIN'])
kit.export()
