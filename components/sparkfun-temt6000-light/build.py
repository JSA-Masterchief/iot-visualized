"""TEMT6000 ambient light sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_TEMT6000_Breakout-v12.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 10.16, 'height': 10.16, 'holes': [], 'header': [{'x': -3.81, 'y': 2.54, 'id': 'SIG', 'label': 'SIG'}, {'x': -3.81, 'y': 0.0, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -2.54, 'id': 'VCC', 'label': 'VCC'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '10K', 'package': '0402-RES', 'pads': [{'x': 1.382, 'y': 3.302, 'dx': 0.7, 'dy': 0.9}, {'x': 2.682, 'y': 3.302, 'dx': 0.7, 'dy': 0.9}]}, {'name': 'U1', 'value': 'TEMT6000', 'package': 'TEMT6000-SEN', 'pads': [{'x': 2.682, 'y': 1.108, 'dx': 0.8, 'dy': 1.1}, {'x': 1.382, 'y': 1.108, 'dx': 0.8, 'dy': 1.1}, {'x': 2.042, 'y': -2.622, 'dx': 1.0, 'dy': 1.1}]}]}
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
