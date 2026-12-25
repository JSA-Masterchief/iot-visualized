"""Qwiic fuel gauge, MAX17048 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Qwiic_Fuel_Gauge_-_MAX17048.zip (.brd id 17715)); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 31.75, 'height': 31.75, 'holes': [{'x': -13.335, 'y': -13.335, 'drill': 3.302}, {'x': 13.335, 'y': -13.335, 'drill': 3.302}, {'x': 13.335, 'y': 13.335, 'drill': 3.302}, {'x': -13.335, 'y': 13.335, 'drill': 3.302}], 'header': [{'x': -4.445, 'y': 14.605, 'id': 'GND', 'label': 'GND'}, {'x': -1.905, 'y': 14.605, 'id': 'VCC', 'label': '3V3'}, {'x': 0.635, 'y': 14.605, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.175, 'y': 14.605, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.715, 'y': 14.605, 'id': 'ALERT', 'label': 'ALERT'}], 'other_th': [(1.397, -2.921), (-1.143, -2.921)], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 7.151, 'y': -2.921, 'dx': 1.1, 'dy': 1.0}, {'x': 8.851, 'y': -2.921, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -7.378, 'y': 6.223, 'dx': 1.0, 'dy': 1.0}, {'x': -9.132, 'y': 6.223, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'J1', 'value': 'Qwiic', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 14.47, 'y': -2.165, 'dx': 2.0, 'dy': 1.2}, {'x': 14.47, 'y': 3.435, 'dx': 2.0, 'dy': 1.2}, {'x': 10.795, 'y': -0.865, 'dx': 1.35, 'dy': 0.6}, {'x': 10.795, 'y': 0.135, 'dx': 1.35, 'dy': 0.6}, {'x': 10.795, 'y': 1.135, 'dx': 1.35, 'dy': 0.6}, {'x': 10.795, 'y': 2.135, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J2', 'value': 'Qwiic', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -14.47, 'y': 3.435, 'dx': 2.0, 'dy': 1.2}, {'x': -14.47, 'y': -2.165, 'dx': 2.0, 'dy': 1.2}, {'x': -10.795, 'y': 2.135, 'dx': 1.35, 'dy': 0.6}, {'x': -10.795, 'y': 1.135, 'dx': 1.35, 'dy': 0.6}, {'x': -10.795, 'y': 0.135, 'dx': 1.35, 'dy': 0.6}, {'x': -10.795, 'y': -0.865, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J4', 'value': '', 'package': 'JST-2-SMD JST', 'pads': [{'x': -4.715, 'y': -8.365, 'dx': 1.0, 'dy': 4.6}, {'x': -6.715, 'y': -8.365, 'dx': 1.0, 'dy': 4.6}, {'x': -2.315, 'y': -13.565, 'dx': 1.6, 'dy': 3.4}, {'x': -9.115, 'y': -13.565, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'J5', 'value': '', 'package': 'JST-2-SMD JST', 'pads': [{'x': 6.715, 'y': -8.365, 'dx': 1.0, 'dy': 4.6}, {'x': 4.715, 'y': -8.365, 'dx': 1.0, 'dy': 4.6}, {'x': 9.115, 'y': -13.565, 'dx': 1.6, 'dy': 3.4}, {'x': 2.315, 'y': -13.565, 'dx': 1.6, 'dy': 3.4}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -1.993, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}, {'x': -0.293, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 3.263, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}, {'x': 1.563, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '10k', 'package': '0603', 'pads': [{'x': 11.137, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}, {'x': 9.437, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R5', 'value': '1k', 'package': '0603', 'pads': [{'x': -9.105, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}, {'x': -7.405, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': 'MAX17048', 'package': 'DFN-8', 'pads': [{'x': -0.75, 'y': 0.915, 'dx': 0.3, 'dy': 0.7}, {'x': -0.25, 'y': 0.915, 'dx': 0.3, 'dy': 0.7}, {'x': 0.25, 'y': 0.915, 'dx': 0.3, 'dy': 0.7}, {'x': 0.75, 'y': 0.915, 'dx': 0.3, 'dy': 0.7}, {'x': 0.75, 'y': 2.895, 'dx': 0.3, 'dy': 0.7}, {'x': 0.25, 'y': 2.895, 'dx': 0.3, 'dy': 0.7}, {'x': -0.25, 'y': 2.895, 'dx': 0.3, 'dy': 0.7}, {'x': -0.75, 'y': 2.895, 'dx': 0.3, 'dy': 0.7}, {'x': 0.0, 'y': 1.905, 'dx': 1.38, 'dy': 0.8}]}]}
fam.eagle_board(g, colour=(0.02, 0.02, 0.025), main='U1', parts_at={'chip': 'U1', 'qwiic': 'J1'})
extra = []
P = fam._p()
for r, row in enumerate(extra):
    horiz = (max(h["x"] for h in row) - min(h["x"] for h in row)) >= (max(h["y"] for h in row) - min(h["y"] for h in row))
    edge = sum(h["y"] if horiz else h["x"] for h in row) / len(row)
    out = -1 if edge < 0 else 1
    for i, h in enumerate(row):
        kit.cyl("pad", 0.85, 0.04, h["x"], h["y"], 1.6, P["gold"], 20)
        kit.male_pin(f"r{r}h{i}", h["x"], h["y"], 1.6, P["gold"], P["plastic"])
        st = 3.0 if i % 2 == 0 else 6.2
        if horiz:
            kit.pin_anchor(h["id"], h["x"], h["y"] + out * st, 2.4)
        else:
            kit.pin_anchor(h["id"], h["x"] + out * st, h["y"], 2.4)
# W9 colour
kit.export()
