"""Opto-isolator breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Opto_Isolator_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 12.7, 'holes': [], 'header': [{'x': 6.35, 'y': 3.81, 'id': 'OUT1', 'label': 'OUT1'}, {'x': 6.35, 'y': 1.27, 'id': 'HV', 'label': 'HV'}, {'x': 6.35, 'y': -1.27, 'id': 'OUT2', 'label': 'OUT2'}, {'x': 6.35, 'y': -3.81, 'id': 'HVG', 'label': 'HVG'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'ILD213T-IDL213T', 'package': 'SO08', 'pads': [{'x': -2.8, 'y': -1.016, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -2.286, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -3.556, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -4.826, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -4.826, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -3.556, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -2.286, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -1.016, 'dx': 1.2, 'dy': 0.6}]}, {'name': 'R3', 'value': '10k', 'package': '0603', 'pads': [{'x': 4.343, 'y': 1.18, 'dx': 1.0, 'dy': 1.1}, {'x': 4.343, 'y': -0.52, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '10k', 'package': '0603', 'pads': [{'x': 4.318, 'y': -4.025, 'dx': 1.0, 'dy': 1.1}, {'x': 4.318, 'y': -2.325, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'Q1', 'value': 'NPN', 'package': 'SOT23-3', 'pads': [{'x': -4.252, 'y': 2.81, 'dx': 0.8, 'dy': 0.9}, {'x': -2.352, 'y': 2.81, 'dx': 0.8, 'dy': 0.9}, {'x': -3.302, 'y': 4.91, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R5', 'value': '10k', 'package': '0603', 'pads': [{'x': -0.762, 'y': 4.66, 'dx': 1.0, 'dy': 1.1}, {'x': -0.762, 'y': 2.96, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'Q2', 'value': 'NPN', 'package': 'SOT23-3', 'pads': [{'x': 0.955, 'y': 2.81, 'dx': 0.8, 'dy': 0.9}, {'x': 2.855, 'y': 2.81, 'dx': 0.8, 'dy': 0.9}, {'x': 1.905, 'y': 4.91, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R6', 'value': '10k', 'package': '0603', 'pads': [{'x': 4.191, 'y': 4.66, 'dx': 1.0, 'dy': 1.1}, {'x': 4.191, 'y': 2.96, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '220', 'package': '0603', 'pads': [{'x': -4.318, 'y': 1.231, 'dx': 1.0, 'dy': 1.1}, {'x': -4.318, 'y': -0.469, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '220', 'package': '0603', 'pads': [{'x': -4.318, 'y': -2.071, 'dx': 1.0, 'dy': 1.1}, {'x': -4.318, 'y': -3.771, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -6.35, 'y': 3.81, 'id': 'NC', 'label': 'NC'}, {'x': -6.35, 'y': 1.27, 'id': 'IN1', 'label': 'IN1'}, {'x': -6.35, 'y': -1.27, 'id': 'IN2', 'label': 'IN2'}, {'x': -6.35, 'y': -3.81, 'id': 'GND', 'label': 'GND'}]]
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
