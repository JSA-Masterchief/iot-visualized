"""SparkFun PIR breakout 170 uA (EKMC4607112K). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_PIR_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 21.59, 'holes': [{'x': 0.0, 'y': 8.255, 'drill': 3.302}], 'header': [{'x': -2.54, 'y': -9.525, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -9.525, 'id': 'OUT', 'label': 'OUT'}, {'x': 2.54, 'y': -9.525, 'id': '3V3', 'label': '3V3'}], 'other_th': [(1.796, -2.431), (1.796, 1.161), (-1.796, 1.161)], 'smd': [{'name': 'R5', 'value': '47k', 'package': '0603', 'pads': [{'x': -4.66, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}, {'x': -2.96, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': '24V', 'package': '0603', 'pads': [{'x': 4.66, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}, {'x': 2.96, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 0.85, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}, {'x': -0.85, 'y': -7.493, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='R5', parts_at={'chip': 'R5'})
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
