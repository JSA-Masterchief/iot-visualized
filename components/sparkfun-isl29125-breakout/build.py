"""ISL29125 RGB light sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_ISL29125_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 17.78, 'height': 16.51, 'holes': [{'x': -6.35, 'y': 5.715, 'drill': 3.302}, {'x': 6.35, 'y': 5.715, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': -6.985, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -6.985, 'id': '3V3', 'label': '3.3V'}, {'x': 0.0, 'y': -6.985, 'id': 'SDA', 'label': 'SDA'}, {'x': 2.54, 'y': -6.985, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.08, 'y': -6.985, 'id': 'INT', 'label': '!INT'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'ISL29125', 'package': 'ODFN-LD-6', 'pads': [{'x': 0.72, 'y': 0.135, 'dx': 0.6, 'dy': 0.25}, {'x': 0.72, 'y': 1.135, 'dx': 0.6, 'dy': 0.25}, {'x': 0.72, 'y': 0.635, 'dx': 0.6, 'dy': 0.25}, {'x': -0.72, 'y': 0.135, 'dx': 0.6, 'dy': 0.25}, {'x': -0.72, 'y': 0.635, 'dx': 0.6, 'dy': 0.25}, {'x': -0.645, 'y': 1.135, 'dx': 0.75, 'dy': 0.25}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -5.93, 'y': 0.0, 'dx': 1.1, 'dy': 1.0}, {'x': -4.23, 'y': 0.0, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '1.0uF', 'package': '0603-CAP', 'pads': [{'x': -5.93, 'y': 1.905, 'dx': 1.1, 'dy': 1.0}, {'x': -4.23, 'y': 1.905, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '100', 'package': '0603-RES', 'pads': [{'x': -5.93, 'y': -1.905, 'dx': 1.1, 'dy': 1.0}, {'x': -4.23, 'y': -1.905, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 4.23, 'y': -1.905, 'dx': 1.1, 'dy': 1.0}, {'x': 5.93, 'y': -1.905, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 4.23, 'y': 0.0, 'dx': 1.1, 'dy': 1.0}, {'x': 5.93, 'y': 0.0, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 4.23, 'y': 1.905, 'dx': 1.1, 'dy': 1.0}, {'x': 5.93, 'y': 1.905, 'dx': 1.1, 'dy': 1.0}]}]}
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
