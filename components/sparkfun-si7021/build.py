"""Si7021 humidity and temperature sensor (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Si7021_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 15.24, 'holes': [{'x': 5.08, 'y': -5.08, 'drill': 3.302}, {'x': 5.08, 'y': 5.08, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': 3.81, 'id': 'GND', 'label': '-'}, {'x': -6.35, 'y': 1.27, 'id': 'VCC', 'label': '+'}, {'x': -6.35, 'y': -1.27, 'id': 'SDA', 'label': 'DA'}, {'x': -6.35, 'y': -3.81, 'id': 'SCL', 'label': 'CL'}], 'other_th': [], 'smd': [{'name': 'SJ1', 'value': '', 'package': 'SJ_3_PASTE1&2&3', 'pads': [{'x': -2.54, 'y': -0.813, 'dx': 1.27, 'dy': 0.635}, {'x': -2.54, 'y': 0.0, 'dx': 1.27, 'dy': 0.635}, {'x': -2.54, 'y': 0.813, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'U1', 'value': 'SI7021', 'package': 'SI7021', 'pads': [{'x': 1.54, 'y': 1.5, 'dx': 0.5, 'dy': 0.8}, {'x': 2.54, 'y': 1.5, 'dx': 0.5, 'dy': 0.8}, {'x': 3.54, 'y': 1.5, 'dx': 0.5, 'dy': 0.8}, {'x': 3.54, 'y': -1.5, 'dx': 0.5, 'dy': 0.8}, {'x': 2.54, 'y': -1.5, 'dx': 0.5, 'dy': 0.8}, {'x': 1.54, 'y': -1.5, 'dx': 0.5, 'dy': 0.8}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -0.0, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}, {'x': 0.0, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '4.7K', 'package': '0603-RES', 'pads': [{'x': -2.54, 'y': 4.66, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': 2.96, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '4.7K', 'package': '0603-RES', 'pads': [{'x': -2.54, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}]}]}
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
