"""INA169 current sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (INA169_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}, {'x': -10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -11.43, 'id': 'VIN_P', 'label': 'VIN+'}, {'x': 0.0, 'y': -11.43, 'id': 'VIN_N', 'label': 'VIN-'}, {'x': 2.54, 'y': -11.43, 'id': 'VOUT', 'label': 'VOUT'}, {'x': 5.08, 'y': -11.43, 'id': 'VCC', 'label': 'VCC'}], 'other_th': [(-10.16, -2.54), (10.16, -2.54), (-10.16, 5.08), (0.0, 5.08)], 'smd': [{'name': 'U1', 'value': 'INA169', 'package': 'SOT23-5', 'pads': [{'x': 5.05, 'y': 6.03, 'dx': 1.2, 'dy': 0.55}, {'x': 5.05, 'y': 5.08, 'dx': 1.2, 'dy': 0.55}, {'x': 5.05, 'y': 4.13, 'dx': 1.2, 'dy': 0.55}, {'x': 7.65, 'y': 4.13, 'dx': 1.2, 'dy': 0.55}, {'x': 7.65, 'y': 6.03, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': 10.16, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}, {'x': 10.16, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': -5.93, 'y': 7.62, 'dx': 1.1, 'dy': 1.0}, {'x': -4.23, 'y': 7.62, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '10', 'package': '1206', 'pads': [{'x': -1.4, 'y': 1.27, 'dx': 1.6, 'dy': 1.8}, {'x': 1.4, 'y': 1.27, 'dx': 1.6, 'dy': 1.8}]}]}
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
