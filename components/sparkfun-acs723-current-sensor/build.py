"""ACS723 current sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_ACS723_Current_Sensor_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 24.13, 'height': 15.24, 'holes': [{'x': 9.525, 'y': -5.08, 'drill': 3.048}], 'header': [{'x': 10.795, 'y': 3.81, 'id': 'VCC', 'label': 'VCC'}, {'x': 10.795, 'y': 1.27, 'id': 'VOUT', 'label': 'VOUT'}, {'x': 10.795, 'y': -1.27, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'ACS723', 'package': 'SO08', 'pads': [{'x': -1.981, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}, {'x': -1.981, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -1.981, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': -1.981, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}, {'x': 3.251, 'y': -1.905, 'dx': 2.21, 'dy': 0.61}, {'x': 3.251, 'y': -0.635, 'dx': 2.21, 'dy': 0.61}, {'x': 3.251, 'y': 0.635, 'dx': 2.21, 'dy': 0.61}, {'x': 3.251, 'y': 1.905, 'dx': 2.21, 'dy': 0.61}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 3.644, 'y': 3.429, 'dx': 1.1, 'dy': 1.0}, {'x': 1.944, 'y': 3.429, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 1.944, 'y': 4.953, 'dx': 1.1, 'dy': 1.0}, {'x': 3.644, 'y': 4.953, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '1nF', 'package': '0603', 'pads': [{'x': 3.644, 'y': -3.429, 'dx': 1.1, 'dy': 1.0}, {'x': 1.944, 'y': -3.429, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -4.445, 'y': 1.27, 'id': 'IP_P', 'label': 'IP+'}, {'x': -4.445, 'y': -1.27, 'id': 'IP_N', 'label': 'IP-'}]]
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
