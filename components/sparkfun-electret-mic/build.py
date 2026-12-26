"""Electret microphone amplifier (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Electret_Microphone_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 10.16, 'holes': [], 'header': [{'x': 8.89, 'y': 2.54, 'id': 'AUD', 'label': 'AUD'}, {'x': 8.89, 'y': 0.0, 'id': 'GND', 'label': 'GND'}, {'x': 8.89, 'y': -2.54, 'id': 'VCC', 'label': 'VCC'}], 'other_th': [(-7.08, -1.27), (-7.08, 1.27)], 'smd': [{'name': 'U1', 'value': 'OPA344', 'package': 'SOT23-5', 'pads': [{'x': 4.158, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 4.158, 'y': -0.0, 'dx': 1.2, 'dy': 0.55}, {'x': 4.158, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 1.557, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 1.557, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C1', 'value': '4.7uF', 'package': '0603-CAP', 'pads': [{'x': -1.485, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': 0.215, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603-RES', 'pads': [{'x': -1.588, 'y': 1.167, 'dx': 1.0, 'dy': 1.1}, {'x': -1.588, 'y': -0.533, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 3.39, 'y': -2.857, 'dx': 1.1, 'dy': 1.0}, {'x': 1.69, 'y': -2.857, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 6.032, 'y': 1.373, 'dx': 1.0, 'dy': 1.1}, {'x': 6.032, 'y': 3.073, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -0.0, 'y': -0.533, 'dx': 1.0, 'dy': 1.1}, {'x': 0.0, 'y': 1.167, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R5', 'value': '820k', 'package': '0603-RES', 'pads': [{'x': 3.39, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': 1.69, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '4.7uF', 'package': '0603-CAP', 'pads': [{'x': 6.032, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}, {'x': 6.032, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -1.485, 'y': -2.857, 'dx': 1.1, 'dy': 1.0}, {'x': 0.215, 'y': -2.857, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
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
# W9 review additions
kit.cyl("electret_can", 4.85, 6.5, -5.0, 0.0, 1.6, kit.mat("steel_can", (0.72, 0.73, 0.75), 1, .35), 40)
kit.cyl("electret_mesh", 4.2, 0.1, -5.0, 0.0, 8.1, kit.palette()["ic"], 40)
kit.export()
