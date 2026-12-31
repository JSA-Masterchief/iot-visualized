"""TXB0104 voltage-level translator (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (TXB0104_breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 17.78, 'holes': [], 'header': [{'x': -5.08, 'y': 7.62, 'id': 'OE', 'label': 'OE'}, {'x': -5.08, 'y': 5.08, 'id': 'A1', 'label': 'A1'}, {'x': -5.08, 'y': 2.54, 'id': 'A2', 'label': 'A2'}, {'x': -5.08, 'y': -0.0, 'id': 'A3', 'label': 'A3'}, {'x': -5.08, 'y': -2.54, 'id': 'A4', 'label': 'A4'}, {'x': -5.08, 'y': -5.08, 'id': 'VCCA', 'label': 'VccA'}, {'x': -5.08, 'y': -7.62, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': '', 'package': 'SO14', 'pads': [{'x': -2.8, 'y': 3.81, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': 2.54, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': 1.27, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': 0.0, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -1.27, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -2.54, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -3.81, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -3.81, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -2.54, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -1.27, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -0.0, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': 1.27, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': 2.54, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': 3.81, 'dx': 1.2, 'dy': 0.6}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -2.54, 'y': 5.5, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': 7.2, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'SJ1', 'value': 'SOLDERJUMPERNC2', 'package': 'SJ_2S-NOTRACE', 'pads': [{'x': 0.0, 'y': 8.021, 'dx': 1.27, 'dy': 0.635}, {'x': -0.0, 'y': 7.207, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': 2.54, 'y': 5.5, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': 7.2, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': 5.08, 'y': 7.62, 'id': 'OE_B', 'label': 'OE'}, {'x': 5.08, 'y': 5.08, 'id': 'B1', 'label': 'B1'}, {'x': 5.08, 'y': 2.54, 'id': 'B2', 'label': 'B2'}, {'x': 5.08, 'y': -0.0, 'id': 'B3', 'label': 'B3'}, {'x': 5.08, 'y': -2.54, 'id': 'B4', 'label': 'B4'}, {'x': 5.08, 'y': -5.08, 'id': 'VCCB', 'label': 'VccB'}, {'x': 5.08, 'y': -7.62, 'id': 'GND_B', 'label': 'GND'}]]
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
