"""ACS723 low current sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (ACS723_Low_Current_Sensor.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 31.75, 'height': 15.24, 'holes': [{'x': 13.335, 'y': -5.08, 'drill': 3.048}], 'header': [{'x': 14.605, 'y': 3.81, 'id': 'VCC', 'label': 'VCC'}, {'x': 14.605, 'y': 1.27, 'id': 'VO', 'label': 'VO'}, {'x': 14.605, 'y': -1.27, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '22k', 'package': '0603', 'pads': [{'x': 8.597, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}, {'x': 6.897, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '1k', 'package': '0603', 'pads': [{'x': 2.667, 'y': -1.675, 'dx': 1.0, 'dy': 1.1}, {'x': 2.667, 'y': 0.025, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '100pF', 'package': '0603', 'pads': [{'x': 8.597, 'y': -5.715, 'dx': 1.1, 'dy': 1.0}, {'x': 6.897, 'y': -5.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 6.897, 'y': 1.715, 'dx': 1.1, 'dy': 1.0}, {'x': 8.597, 'y': 1.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 1.016, 'y': 4.103, 'dx': 1.0, 'dy': 1.1}, {'x': 1.016, 'y': 5.803, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -0.508, 'y': 5.803, 'dx': 1.0, 'dy': 1.1}, {'x': -0.508, 'y': 4.103, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'ACS723', 'package': 'SO08', 'pads': [{'x': -5.791, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -5.791, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -5.791, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -5.791, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -0.559, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -0.559, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -0.559, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -0.559, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}]}, {'name': 'R5', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 4.191, 'y': -1.675, 'dx': 1.0, 'dy': 1.1}, {'x': 4.191, 'y': 0.025, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'VR1', 'value': '10k', 'package': 'TRIMPOT-SMD-TC33X', 'pads': [{'x': 1.604, 'y': -3.953, 'dx': 1.2, 'dy': 1.2}, {'x': 4.929, 'y': -4.953, 'dx': 1.6, 'dy': 1.5}, {'x': 1.604, 'y': -5.953, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'VR2', 'value': '10k', 'package': 'TRIMPOT-SMD-TC33X', 'pads': [{'x': 2.747, 'y': 5.953, 'dx': 1.2, 'dy': 1.2}, {'x': 6.072, 'y': 4.953, 'dx': 1.6, 'dy': 1.5}, {'x': 2.747, 'y': 3.953, 'dx': 1.2, 'dy': 1.2}]}, {'name': 'U2', 'value': 'OPA344', 'package': 'SOT23-5', 'pads': [{'x': 9.047, 'y': -2.03, 'dx': 1.2, 'dy': 0.55}, {'x': 9.047, 'y': -1.08, 'dx': 1.2, 'dy': 0.55}, {'x': 9.047, 'y': -0.13, 'dx': 1.2, 'dy': 0.55}, {'x': 6.447, 'y': -0.13, 'dx': 1.2, 'dy': 0.55}, {'x': 6.447, 'y': -2.03, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C5', 'value': '1nF', 'package': '0603', 'pads': [{'x': 2.706, 'y': 1.715, 'dx': 1.1, 'dy': 1.0}, {'x': 4.406, 'y': 1.715, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -8.255, 'y': 1.27, 'id': 'IP_P', 'label': 'IP+'}, {'x': -8.255, 'y': -1.27, 'id': 'IP_N', 'label': 'IP-'}]]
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
