"""OpAmp breakout LMV358 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_OpAmp_Breakout-LMV358.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 24.13, 'holes': [], 'header': [{'x': -3.81, 'y': -10.541, 'id': 'VCC', 'label': 'VCC'}, {'x': -1.27, 'y': -10.541, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -10.541, 'id': 'Out', 'label': 'Out'}, {'x': 3.81, 'y': -10.541, 'id': 'In', 'label': 'In'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '100K', 'package': '0402-RES', 'pads': [{'x': -1.89, 'y': -4.445, 'dx': 0.7, 'dy': 0.9}, {'x': -3.19, 'y': -4.445, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'R2', 'value': '10K', 'package': '0402-RES', 'pads': [{'x': -0.0, 'y': -5.095, 'dx': 0.9, 'dy': 0.7}, {'x': 0.0, 'y': -3.795, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R3', 'value': '10K', 'package': '0402-RES', 'pads': [{'x': 3.81, 'y': -2.555, 'dx': 0.9, 'dy': 0.7}, {'x': 3.81, 'y': -1.255, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R4', 'value': '100K', 'package': '0402-RES', 'pads': [{'x': 3.81, 'y': 7.635, 'dx': 0.9, 'dy': 0.7}, {'x': 3.81, 'y': 6.335, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R5', 'value': '10K', 'package': '0402-RES', 'pads': [{'x': 4.46, 'y': 4.445, 'dx': 0.7, 'dy': 0.9}, {'x': 3.16, 'y': 4.445, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'R6', 'value': '10K', 'package': '0402-RES', 'pads': [{'x': 3.81, 'y': 1.255, 'dx': 0.9, 'dy': 0.7}, {'x': 3.81, 'y': 2.555, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C1', 'value': '100pF', 'package': '0402-CAP', 'pads': [{'x': -1.89, 'y': -5.715, 'dx': 0.7, 'dy': 0.9}, {'x': -3.19, 'y': -5.715, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0402-CAP', 'pads': [{'x': -3.81, 'y': 2.525, 'dx': 0.9, 'dy': 0.7}, {'x': -3.81, 'y': 3.825, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C3', 'value': '100pF', 'package': '0402-CAP', 'pads': [{'x': 2.54, 'y': 6.335, 'dx': 0.9, 'dy': 0.7}, {'x': 2.54, 'y': 7.635, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C5', 'value': '1uF', 'package': '0402-CAP', 'pads': [{'x': 3.19, 'y': -5.715, 'dx': 0.7, 'dy': 0.9}, {'x': 1.89, 'y': -5.715, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'C6', 'value': '1uF', 'package': '0402-CAP', 'pads': [{'x': 4.46, 'y': 9.525, 'dx': 0.7, 'dy': 0.9}, {'x': 3.16, 'y': 9.525, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'IC1', 'value': 'LMV358', 'package': 'SO08', 'pads': [{'x': -1.905, 'y': -1.981, 'dx': 0.61, 'dy': 2.21}, {'x': -0.635, 'y': -1.981, 'dx': 0.61, 'dy': 2.21}, {'x': 0.635, 'y': -1.981, 'dx': 0.61, 'dy': 2.21}, {'x': 1.905, 'y': -1.981, 'dx': 0.61, 'dy': 2.21}, {'x': 1.905, 'y': 3.251, 'dx': 0.61, 'dy': 2.21}, {'x': 0.635, 'y': 3.251, 'dx': 0.61, 'dy': 2.21}, {'x': -0.635, 'y': 3.251, 'dx': 0.61, 'dy': 2.21}, {'x': -1.905, 'y': 3.251, 'dx': 0.61, 'dy': 2.21}]}, {'name': 'R7', 'value': '100K', 'package': 'TRIMPOT-3MM', 'pads': [{'x': -3.99, 'y': 10.375, 'dx': 0.9, 'dy': 1.0}, {'x': -3.99, 'y': 8.675, 'dx': 0.9, 'dy': 1.0}, {'x': -1.09, 'y': 9.525, 'dx': 0.9, 'dy': 1.1}]}, {'name': 'R8', 'value': '10K', 'package': 'C0402', 'pads': [{'x': 5.08, 'y': -2.555, 'dx': 0.9, 'dy': 0.7}, {'x': 5.08, 'y': -1.255, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R9', 'value': '10K', 'package': 'C0402', 'pads': [{'x': 5.08, 'y': 1.255, 'dx': 0.9, 'dy': 0.7}, {'x': 5.08, 'y': 2.555, 'dx': 0.9, 'dy': 0.7}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='IC1', parts_at={'chip': 'IC1'})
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
