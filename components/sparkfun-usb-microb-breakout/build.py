"""USB micro-B breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Breakout Board for USB microB.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 11.43, 'holes': [{'x': 7.62, 'y': -3.175, 'drill': 3.302}, {'x': -7.62, 'y': -3.175, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': 4.445, 'id': 'VCC', 'label': 'VCC'}, {'x': -2.54, 'y': 4.445, 'id': 'DM', 'label': 'D-'}, {'x': 0.0, 'y': 4.445, 'id': 'DP', 'label': 'D+'}, {'x': 2.54, 'y': 4.445, 'id': 'ID', 'label': 'ID'}, {'x': 5.08, 'y': 4.445, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U$4', 'value': 'MICRO_AB_USB', 'package': 'USB-AB-MICRO-SMD_V03', 'pads': [{'x': 0.0, 'y': -1.364, 'dx': 0.4, 'dy': 1.4}, {'x': -0.65, 'y': -1.364, 'dx': 0.4, 'dy': 1.4}, {'x': -1.3, 'y': -1.364, 'dx': 0.4, 'dy': 1.4}, {'x': 0.65, 'y': -1.364, 'dx': 0.4, 'dy': 1.4}, {'x': 1.3, 'y': -1.364, 'dx': 0.4, 'dy': 1.4}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U$4', parts_at={'chip': 'U$4'})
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
