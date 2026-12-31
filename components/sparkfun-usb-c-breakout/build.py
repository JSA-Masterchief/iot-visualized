"""USB-C breakout, horizontal (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (USB-C-Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 21.59, 'holes': [{'x': -3.81, 'y': 8.255, 'drill': 3.302}, {'x': -3.81, 'y': -8.255, 'drill': 3.302}], 'header': [{'x': 5.08, 'y': 6.35, 'id': 'VBUS', 'label': 'VBUS'}, {'x': 5.08, 'y': 3.81, 'id': 'GND', 'label': 'GND'}, {'x': 5.08, 'y': 1.27, 'id': 'CC1', 'label': 'CC1'}, {'x': 5.08, 'y': -1.27, 'id': 'DM', 'label': 'D-'}, {'x': 5.08, 'y': -3.81, 'id': 'DP', 'label': 'D+'}, {'x': 5.08, 'y': -6.35, 'id': 'CC2', 'label': 'CC2'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '5.1k', 'package': '0603', 'pads': [{'x': 0.42, 'y': -8.255, 'dx': 1.1, 'dy': 1.0}, {'x': 2.12, 'y': -8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '5.1k', 'package': '0603', 'pads': [{'x': 2.12, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}, {'x': 0.42, 'y': 8.255, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'J2', 'value': '', 'package': 'USB-C-16P', 'pads': [{'x': -0.0, 'y': -0.75, 'dx': 1.45, 'dy': 0.3}, {'x': -0.0, 'y': -0.25, 'dx': 1.45, 'dy': 0.3}, {'x': -0.0, 'y': -3.225, 'dx': 1.45, 'dy': 0.6}, {'x': -0.0, 'y': -2.45, 'dx': 1.45, 'dy': 0.55}, {'x': -0.0, 'y': -1.75, 'dx': 1.45, 'dy': 0.3}, {'x': -0.0, 'y': -1.25, 'dx': 1.45, 'dy': 0.3}, {'x': 0.0, 'y': 0.75, 'dx': 1.45, 'dy': 0.3}, {'x': 0.0, 'y': 0.25, 'dx': 1.45, 'dy': 0.3}, {'x': 0.0, 'y': 3.225, 'dx': 1.45, 'dy': 0.6}, {'x': 0.0, 'y': 2.45, 'dx': 1.45, 'dy': 0.55}, {'x': 0.0, 'y': 1.75, 'dx': 1.45, 'dy': 0.3}, {'x': 0.0, 'y': 1.25, 'dx': 1.45, 'dy': 0.3}, {'x': -0.915, 'y': 4.32, 'dx': 2.1, 'dy': 1.0}, {'x': -0.915, 'y': -4.32, 'dx': 2.1, 'dy': 1.0}, {'x': -0.915, 'y': 4.32, 'dx': 2.1, 'dy': 1.0}, {'x': -0.915, 'y': -4.32, 'dx': 2.1, 'dy': 1.0}, {'x': -5.095, 'y': 4.32, 'dx': 1.6, 'dy': 1.0}, {'x': -5.095, 'y': 4.32, 'dx': 1.6, 'dy': 1.0}, {'x': -5.095, 'y': -4.32, 'dx': 1.6, 'dy': 1.0}, {'x': -5.095, 'y': -4.32, 'dx': 1.6, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='J2', parts_at={'chip': 'J2'})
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
