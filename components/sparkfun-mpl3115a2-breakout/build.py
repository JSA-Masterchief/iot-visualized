"""MPL3115A2 altitude and pressure breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (MPL3115A2_breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 17.78, 'holes': [{'x': 5.08, 'y': 6.35, 'drill': 3.302}, {'x': -5.08, 'y': 6.35, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': -7.62, 'id': 'INT2', 'label': 'INT2'}, {'x': -3.81, 'y': -7.62, 'id': 'INT1', 'label': 'INT1'}, {'x': -1.27, 'y': -7.62, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -7.62, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -7.62, 'id': 'VCC', 'label': 'VCC'}, {'x': 6.35, 'y': -7.62, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MPL3115A2LGA8', 'package': 'LGA8', 'pads': [{'x': 1.2, 'y': 3.205, 'dx': 1.2, 'dy': 0.5}, {'x': 1.2, 'y': 4.455, 'dx': 1.2, 'dy': 0.5}, {'x': 1.2, 'y': 5.705, 'dx': 1.2, 'dy': 0.5}, {'x': 1.2, 'y': 6.955, 'dx': 1.2, 'dy': 0.5}, {'x': -1.2, 'y': 3.205, 'dx': 1.2, 'dy': 0.5}, {'x': -1.2, 'y': 4.455, 'dx': 1.2, 'dy': 0.5}, {'x': -1.2, 'y': 5.705, 'dx': 1.2, 'dy': 0.5}, {'x': -1.2, 'y': 6.955, 'dx': 1.2, 'dy': 0.5}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0402-CAP', 'pads': [{'x': 1.27, 'y': 0.65, 'dx': 0.9, 'dy': 0.7}, {'x': 1.27, 'y': -0.65, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R1', 'value': '1k', 'package': '0402-RES', 'pads': [{'x': -1.27, 'y': 0.65, 'dx': 0.9, 'dy': 0.7}, {'x': -1.27, 'y': -0.65, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'R2', 'value': '1k', 'package': '0402-RES', 'pads': [{'x': -2.54, 'y': 0.65, 'dx': 0.9, 'dy': 0.7}, {'x': -2.54, 'y': -0.65, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C2', 'value': '10uF', 'package': 'EIA3216', 'pads': [{'x': 5.08, 'y': -0.13, 'dx': 1.6, 'dy': 1.4}, {'x': 5.08, 'y': 2.67, 'dx': 1.6, 'dy': 1.4}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0402-CAP', 'pads': [{'x': 0.0, 'y': 0.65, 'dx': 0.9, 'dy': 0.7}, {'x': -0.0, 'y': -0.65, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C4', 'value': '1uF', 'package': '0402-CAP', 'pads': [{'x': 2.54, 'y': 0.65, 'dx': 0.9, 'dy': 0.7}, {'x': 2.54, 'y': -0.65, 'dx': 0.9, 'dy': 0.7}]}]}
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
