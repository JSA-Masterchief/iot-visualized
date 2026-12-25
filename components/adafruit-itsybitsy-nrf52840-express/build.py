"""ItsyBitsy nRF52840 Express. Units: mm. Outline, holes and header pads come from Adafruit's Eagle file Adafruit ItsyBitsy nRF52840 Express.brd (Adafruit-ItsyBitsy-nRF52840-Express-PCB). Header pads have no names in that file: each is named by its position, matched to Adafruit's pinout drawing (sources). The chip is a simplified box placed by eye. The USB connector is a simplified box at the X1 connector."""

import math
import kit, fam


def eagle_rows(g, colour, anchored, t=1.6):
    """Breakout from Eagle geometry: outline, holes, SMD parts (boxes sized to pads), header pads.
    Each header row gets its own outward direction; pin anchors only for the ids in `anchored`."""
    p = kit.palette()
    fam.board(g["width"], g["height"], t, colour, [(h["x"], h["y"]) for h in g["holes"]],
              hole_r=max(0.6, g["holes"][0]["drill"] / 2) if g["holes"] else 1.25)
    for e in g["smd"]:
        pads = e["pads"]
        xs = [q["x"] for q in pads]
        ys = [q["y"] for q in pads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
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
            kit.pin_anchor(h["id"], h["x"], h["y"] + row["out"] * st, t + 0.8)


kit.start()
g = {'width': 35.56, 'height': 17.78, 'holes': [{'x': -13.335, 'y': 0.0, 'drill': 0.7}, {'x': -13.335, 'y': 0.0, 'drill': 0.7}], 'headers': [{'horiz': True, 'out': -1, 'pins': [{'x': -16.51, 'y': -7.62, 'id': 'RST', 'label': 'RST'}, {'x': -13.97, 'y': -7.62, 'id': '3V', 'label': '3V'}, {'x': -11.43, 'y': -7.62, 'id': 'EN', 'label': 'EN'}, {'x': -8.89, 'y': -7.62, 'id': 'VHI', 'label': 'VHI'}, {'x': -6.35, 'y': -7.62, 'id': 'A0', 'label': 'A0'}, {'x': -3.81, 'y': -7.62, 'id': 'A1', 'label': 'A1'}, {'x': -1.27, 'y': -7.62, 'id': 'A2', 'label': 'A2'}, {'x': 1.27, 'y': -7.62, 'id': 'A3', 'label': 'A3'}, {'x': 3.81, 'y': -7.62, 'id': 'A4', 'label': 'A4'}, {'x': 6.35, 'y': -7.62, 'id': 'A5', 'label': 'A5'}, {'x': 8.89, 'y': -7.62, 'id': 'SCK', 'label': 'SCK'}, {'x': 11.43, 'y': -7.62, 'id': 'MOSI', 'label': 'MOSI'}, {'x': 13.97, 'y': -7.62, 'id': 'MISO', 'label': 'MISO'}, {'x': 16.51, 'y': -7.62, 'id': 'D2', 'label': 'D2'}]}, {'horiz': True, 'out': 1, 'pins': [{'x': -16.51, 'y': 7.62, 'id': 'VBAT', 'label': 'VBAT'}, {'x': -13.97, 'y': 7.62, 'id': 'GND', 'label': 'GND'}, {'x': -11.43, 'y': 7.62, 'id': 'VBUS', 'label': 'VBUS'}, {'x': -8.89, 'y': 7.62, 'id': 'D13', 'label': 'D13'}, {'x': -6.35, 'y': 7.62, 'id': 'D12', 'label': 'D12'}, {'x': -3.81, 'y': 7.62, 'id': 'D11', 'label': 'D11'}, {'x': -1.27, 'y': 7.62, 'id': 'D10', 'label': 'D10'}, {'x': 1.27, 'y': 7.62, 'id': 'D9', 'label': 'D9'}, {'x': 3.81, 'y': 7.62, 'id': 'D7', 'label': 'D7'}, {'x': 6.35, 'y': 7.62, 'id': 'D5', 'label': 'D5'}, {'x': 8.89, 'y': 7.62, 'id': 'SCL', 'label': 'SCL'}, {'x': 11.43, 'y': 7.62, 'id': 'SDA', 'label': 'SDA'}, {'x': 13.97, 'y': 7.62, 'id': 'TX', 'label': 'TX'}, {'x': 16.51, 'y': 7.62, 'id': 'RX', 'label': 'RX'}]}], 'other_th': [(-15.235, -3.6), (-15.235, 3.6), (-12.435, 3.3), (-12.435, -3.3)], 'smd': [{'name': 'SW1', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -6.789, 'y': -2.502, 'dx': 0.9, 'dy': 0.9}, {'x': -6.789, 'y': -4.102, 'dx': 0.9, 'dy': 0.9}, {'x': -10.889, 'y': -4.102, 'dx': 0.9, 'dy': 0.9}, {'x': -10.889, 'y': -2.502, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'X1', 'value': '4u20329', 'package': '4UCONN_20329_V2', 'pads': [{'x': -12.56, 'y': 1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -12.56, 'y': 0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -12.56, 'y': -0.0, 'dx': 1.35, 'dy': 0.4}, {'x': -12.56, 'y': -0.65, 'dx': 1.35, 'dy': 0.4}, {'x': -12.56, 'y': -1.3, 'dx': 1.35, 'dy': 0.4}, {'x': -15.335, 'y': 0.75, 'dx': 2.0, 'dy': 1.0}, {'x': -15.335, 'y': -0.75, 'dx': 2.0, 'dy': 1.0}]}, {'name': 'D2', 'value': 'RED', 'package': 'CHIPLED_0805_NOOUTLINE', 'pads': [{'x': -6.257, 'y': 0.025, 'dx': 1.2, 'dy': 1.2}, {'x': -4.157, 'y': 0.025, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'MDBT1', 'value': 'MDBT50', 'package': 'MDBT50', 'pads': [{'x': 13.656, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 11.756, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 10.156, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.756, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 8.956, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 8.156, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 7.756, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 7.356, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 6.956, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 6.556, 'y': 3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 6.156, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 8.556, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 2.756, 'y': 4.8, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 2.756, 'y': 4.0, 'dx': 0.6, 'dy': 0.4}, {'x': 12.556, 'y': 4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 2.756, 'y': 3.2, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': 2.4, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': 1.6, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': 0.8, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': 0.0, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -0.8, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -1.6, 'dx': 0.6, 'dy': 0.4}, {'x': 3.656, 'y': 1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 3.656, 'y': 0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 3.656, 'y': -0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 3.656, 'y': -1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 3.656, 'y': -2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -4.0, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -2.4, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -3.2, 'dx': 0.6, 'dy': 0.4}, {'x': 2.756, 'y': -4.8, 'dx': 0.6, 'dy': 0.4}, {'x': 3.756, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 4.556, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 5.356, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 5.756, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 6.556, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 6.156, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 4.956, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 3.656, 'y': 2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 6.956, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 7.356, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 8.156, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 8.556, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 8.956, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 9.356, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.756, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 10.156, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 10.556, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 11.356, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 11.756, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 12.156, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 12.556, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 12.956, 'y': -3.75, 'dx': 0.4, 'dy': 0.6}, {'x': 13.656, 'y': -4.65, 'dx': 0.4, 'dy': 0.6}, {'x': 9.356, 'y': 2.0, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': 1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': 0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': -0.4, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': -1.2, 'dx': 0.6, 'dy': 0.4}, {'x': 9.356, 'y': -2.0, 'dx': 0.6, 'dy': 0.4}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': -1.054, 'y': 0.063, 'dx': 1.0, 'dy': 1.075}, {'x': -1.054, 'y': -1.637, 'dx': 1.0, 'dy': 1.075}]}, {'name': 'R2', 'value': '1K', 'package': '0603-NO', 'pads': [{'x': -6.298, 'y': 1.499, 'dx': 1.075, 'dy': 1.0}, {'x': -4.598, 'y': 1.499, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R10', 'value': '22', 'package': '0603-NO', 'pads': [{'x': -9.867, 'y': 1.016, 'dx': 1.075, 'dy': 1.0}, {'x': -8.167, 'y': 1.016, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'R11', 'value': '22', 'package': '0603-NO', 'pads': [{'x': -10.185, 'y': -0.699, 'dx': 1.075, 'dy': 1.0}, {'x': -8.485, 'y': -0.699, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -15.469, 'y': -5.817, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 16.154, 'y': 4.356, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'L2', 'value': 'AP102-2020', 'package': 'APA102_2020', 'pads': [{'x': 1.512, 'y': 0.251, 'dx': 0.35, 'dy': 0.7}, {'x': 0.762, 'y': 0.251, 'dx': 0.35, 'dy': 0.7}, {'x': 0.012, 'y': 0.251, 'dx': 0.35, 'dy': 0.7}, {'x': 0.012, 'y': -1.649, 'dx': 0.35, 'dy': 0.7}, {'x': 0.762, 'y': -1.649, 'dx': 0.35, 'dy': 0.7}, {'x': 1.512, 'y': -1.649, 'dx': 0.35, 'dy': 0.7}]}, {'name': 'SW2', 'value': 'KMR2', 'package': 'BTN_KMR2_4.6X2.8', 'pads': [{'x': -10.94, 'y': 2.883, 'dx': 0.9, 'dy': 0.9}, {'x': -10.94, 'y': 4.483, 'dx': 0.9, 'dy': 0.9}, {'x': -6.84, 'y': 4.483, 'dx': 0.9, 'dy': 0.9}, {'x': -6.84, 'y': 2.883, 'dx': 0.9, 'dy': 0.9}]}, {'name': 'Y2', 'value': '32.768', 'package': 'XTAL3215', 'pads': [{'x': 0.305, 'y': 4.731, 'dx': 1.9, 'dy': 1.1}, {'x': 0.305, 'y': 2.331, 'dx': 1.9, 'dy': 1.1}]}, {'name': 'C1', 'value': '22pF', 'package': '_0603MP', 'pads': [{'x': -1.372, 'y': 4.216, 'dx': 0.8, 'dy': 0.8}, {'x': -1.372, 'y': 2.692, 'dx': 0.8, 'dy': 0.8}]}, {'name': 'C2', 'value': '22pF', 'package': '_0603MP', 'pads': [{'x': -2.54, 'y': 2.68, 'dx': 0.8, 'dy': 0.8}, {'x': -2.54, 'y': 4.204, 'dx': 0.8, 'dy': 0.8}]}], 'main': None}
T = 1.6
eagle_rows(g, colour=(0.02, 0.02, 0.025), anchored=['3V', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'D10', 'D11', 'D12', 'D13', 'D2', 'D5', 'D7', 'D9', 'EN', 'GND', 'MISO', 'MOSI', 'RST', 'RX', 'SCK', 'SCL', 'SDA', 'TX', 'VBAT', 'VBUS', 'VHI'])
P = kit.palette()
CX, CY = 0.0, 0.0
UX, UY = -13.835, 0.0
kit.box("chip", 8.0, 8.0, 0.9, CX, CY, T, P["ic"], 0.05)
fam.chip_text("nRF52840", 0.9, CX, CY, T + 0.92)
kit.part_anchor("chip", CX, CY, T + 2.2)
kit.box("usb_c", 8.0, 6.0, 3.0, UX, UY, T, P["steel"], 0.8)
kit.part_anchor("usb", UX, UY, T + 1.8)
kit.export()
