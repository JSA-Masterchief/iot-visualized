"""MAX31855K thermocouple breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Thermocouple_Breakout_v10.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 29.972, 'height': 19.812, 'holes': [{'x': -8.128, 'y': 9.906, 'drill': 3.302}, {'x': -8.128, 'y': -9.906, 'drill': 3.302}], 'header': [{'x': -13.716, 'y': 6.35, 'id': 'GND', 'label': 'GND'}, {'x': -13.716, 'y': 3.81, 'id': 'VCC', 'label': 'VCC'}, {'x': -13.716, 'y': 1.27, 'id': 'SCK', 'label': 'SCK'}, {'x': -13.716, 'y': -1.27, 'id': 'SO', 'label': 'SO'}, {'x': -13.716, 'y': -3.81, 'id': 'NC', 'label': 'NC'}, {'x': -13.716, 'y': -6.35, 'id': 'CS_N', 'label': '!CS'}], 'other_th': [(-0.508, -6.858), (-0.508, 6.858), (12.954, -7.874), (12.954, 7.874), (1.27, 5.334), (1.27, -5.334)], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -3.136, 'y': 3.556, 'dx': 1.1, 'dy': 1.0}, {'x': -1.436, 'y': 3.556, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': 'MAX31855K', 'package': 'SOIC8', 'pads': [{'x': -2.464, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -2.464, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -2.464, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -2.464, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -7.696, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -7.696, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -7.696, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -7.696, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}]}, {'name': 'R1', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': -5.08, 'y': 3.468, 'dx': 1.0, 'dy': 1.1}, {'x': -5.08, 'y': 5.168, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'L1', 'value': '470OHM', 'package': '0603', 'pads': [{'x': 0.254, 'y': -2.452, 'dx': 1.0, 'dy': 1.1}, {'x': 0.254, 'y': -4.152, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'L2', 'value': '470OHM', 'package': '0603', 'pads': [{'x': 0.254, 'y': 2.452, 'dx': 1.0, 'dy': 1.1}, {'x': 0.254, 'y': 4.152, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C2', 'value': '10nF', 'package': '0603-CAP', 'pads': [{'x': 0.254, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}, {'x': 0.254, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}]}]}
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
kit.export()
