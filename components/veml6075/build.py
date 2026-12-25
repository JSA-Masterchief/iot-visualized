"""VEML6075 UVA and UVB sensor (Adafruit). Units: mm. Board outline, holes, header pads and labels, and component positions come from
Adafruit's Eagle file (Adafruit-VEML6075-UV-Sensor-PCB / Adafruit VEML6075.brd); component bodies are simplified boxes. """
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 16.51, 'holes': [{'x': -5.08, 'y': 5.715, 'drill': 2.5}, {'x': 5.08, 'y': 5.715, 'drill': 2.5}], 'header': [{'x': -5.08, 'y': -5.715, 'id': 'VIN', 'label': 'VIN'}, {'x': -2.54, 'y': -5.715, 'id': '3Vo', 'label': '3Vo'}, {'x': 0.0, 'y': -5.715, 'id': 'GND', 'label': 'GND'}, {'x': 2.54, 'y': -5.715, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.08, 'y': -5.715, 'id': 'SDA', 'label': 'SDA'}], 'other_th': [], 'smd': [{'name': 'FID1', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': 1.27, 'y': 2.667, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'FID2', 'value': 'FIDUCIAL_1MM', 'package': 'FIDUCIAL_1MM', 'pads': [{'x': -1.905, 'y': -2.794, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C2', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -5.522, 'y': -2.54, 'dx': 1.24, 'dy': 1.5}, {'x': -3.622, 'y': -2.54, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'U2', 'value': 'MIC5225-3.3', 'package': 'SOT23-5', 'pads': [{'x': -5.745, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}, {'x': -5.745, 'y': 0.0, 'dx': 1.2, 'dy': 0.55}, {'x': -5.745, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}, {'x': -3.145, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}, {'x': -3.145, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C3', 'value': '10uF', 'package': '0805-NO', 'pads': [{'x': -3.622, 'y': 2.54, 'dx': 1.24, 'dy': 1.5}, {'x': -5.522, 'y': 2.54, 'dx': 1.24, 'dy': 1.5}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-NO', 'pads': [{'x': 0.85, 'y': 1.016, 'dx': 1.075, 'dy': 1.0}, {'x': -0.85, 'y': 1.016, 'dx': 1.075, 'dy': 1.0}]}, {'name': 'U$12', 'value': 'VEML6075', 'package': 'VEML6075', 'pads': [{'x': -1.0, 'y': -0.285, 'dx': 1.0, 'dy': 0.35}, {'x': -1.0, 'y': -0.985, 'dx': 1.0, 'dy': 0.35}, {'x': 1.0, 'y': -0.985, 'dx': 1.0, 'dy': 0.35}, {'x': 1.0, 'y': -0.285, 'dx': 1.0, 'dy': 0.35}]}, {'name': 'R3', 'value': '10K', 'package': 'RESPACK_4X0603', 'pads': [{'x': 5.618, 'y': 0.674, 'dx': 0.45, 'dy': 0.9}, {'x': 5.618, 'y': 2.374, 'dx': 0.45, 'dy': 0.9}, {'x': 4.718, 'y': 0.674, 'dx': 0.45, 'dy': 0.9}, {'x': 3.918, 'y': 0.674, 'dx': 0.45, 'dy': 0.9}, {'x': 3.018, 'y': 0.674, 'dx': 0.45, 'dy': 0.9}, {'x': 3.018, 'y': 2.374, 'dx': 0.45, 'dy': 0.9}, {'x': 4.718, 'y': 2.374, 'dx': 0.45, 'dy': 0.9}, {'x': 3.918, 'y': 2.374, 'dx': 0.45, 'dy': 0.9}]}, {'name': 'Q2', 'value': '2N7002D', 'package': 'SOT363', 'pads': [{'x': 4.71, 'y': -2.528, 'dx': 0.5, 'dy': 0.5}, {'x': 4.71, 'y': -1.778, 'dx': 0.5, 'dy': 0.4}, {'x': 4.71, 'y': -1.028, 'dx': 0.5, 'dy': 0.5}, {'x': 2.91, 'y': -1.028, 'dx': 0.5, 'dy': 0.5}, {'x': 2.91, 'y': -1.778, 'dx': 0.5, 'dy': 0.4}, {'x': 2.91, 'y': -2.528, 'dx': 0.5, 'dy': 0.5}]}]}
rows = []
fam.eagle_board(g, colour=(0.002, 0.10, 0.46), main=None, parts_at={'chip': 'R3', 'regulator': 'U2'})
p = fam._p()
for r in rows:
    # extra header rows: pads are drawn by eagle_board (as other_th); add the pins here
    cx = sum(h["x"] for h in r) / len(r)
    out = 1 if cx > 0 else -1
    for i, h in enumerate(r):
        kit.male_pin("hx_" + h["id"], h["x"], h["y"], 1.6, p["gold"], p["plastic"])
        st = 3.0 if i % 2 == 0 else 6.2
        kit.pin_anchor(h["id"], h["x"] + out * st, h["y"], 1.6 + 0.8)
# W9 colour
kit.export()
