"""Bi-directional logic level converter (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Logic_Level_Bidirectional.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 12.7, 'holes': [], 'header': [{'x': -6.35, 'y': -5.08, 'id': 'LV1', 'label': 'LV1'}, {'x': -3.81, 'y': -5.08, 'id': 'LV2', 'label': 'LV2'}, {'x': -1.27, 'y': -5.08, 'id': 'LV', 'label': 'LV'}, {'x': 1.27, 'y': -5.08, 'id': 'GND', 'label': 'GND'}, {'x': 3.81, 'y': -5.08, 'id': 'LV3', 'label': 'LV3'}, {'x': 6.35, 'y': -5.08, 'id': 'LV4', 'label': 'LV4'}], 'other_th': [], 'smd': [{'name': 'Q2', 'value': 'BSS138', 'package': 'SOT23-3', 'pads': [{'x': 5.74, 'y': 1.176, 'dx': 0.8, 'dy': 0.9}, {'x': 6.69, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}, {'x': 4.79, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R6', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 4.789, 'y': -2.642, 'dx': 1.1, 'dy': 1.0}, {'x': 6.489, 'y': -2.642, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R7', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 4.763, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}, {'x': 6.463, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'Q1', 'value': 'BSS138', 'package': 'SOT23-3', 'pads': [{'x': -5.664, 'y': 1.176, 'dx': 0.8, 'dy': 0.9}, {'x': -4.714, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}, {'x': -6.614, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R3', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -6.514, 'y': -2.591, 'dx': 1.1, 'dy': 1.0}, {'x': -4.814, 'y': -2.591, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -4.763, 'y': 2.616, 'dx': 1.1, 'dy': 1.0}, {'x': -6.463, 'y': 2.616, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'Q3', 'value': 'BSS138', 'package': 'SOT23-3', 'pads': [{'x': -1.803, 'y': 1.176, 'dx': 0.8, 'dy': 0.9}, {'x': -0.853, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}, {'x': -2.753, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R2', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -2.628, 'y': -2.616, 'dx': 1.1, 'dy': 1.0}, {'x': -0.928, 'y': -2.616, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R10', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -1.055, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}, {'x': -2.755, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'Q4', 'value': 'BSS138', 'package': 'SOT23-3', 'pads': [{'x': 1.981, 'y': 1.176, 'dx': 0.8, 'dy': 0.9}, {'x': 2.931, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}, {'x': 1.031, 'y': -0.924, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R1', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 1.131, 'y': -2.642, 'dx': 1.1, 'dy': 1.0}, {'x': 2.831, 'y': -2.642, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R5', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 0.953, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}, {'x': 2.653, 'y': 2.642, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='Q2', parts_at={'chip': 'Q2'})
extra = [[{'x': -6.35, 'y': 5.08, 'id': 'HV1', 'label': 'HV1'}, {'x': -3.81, 'y': 5.08, 'id': 'HV2', 'label': 'HV2'}, {'x': -1.27, 'y': 5.08, 'id': 'HV', 'label': 'HV'}, {'x': 1.27, 'y': 5.08, 'id': 'GND_2', 'label': 'GND'}, {'x': 3.81, 'y': 5.08, 'id': 'HV3', 'label': 'HV3'}, {'x': 6.35, 'y': 5.08, 'id': 'HV4', 'label': 'HV4'}]]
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
kit.export()
