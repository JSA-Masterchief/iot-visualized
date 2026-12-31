"""MPR121 capacitive touch sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (MPR121-Breakout-v13.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 30.48, 'holes': [], 'header': [{'x': 8.89, 'y': 13.97, 'id': 'E11', 'label': 'E11'}, {'x': 8.89, 'y': 11.43, 'id': 'E10', 'label': 'E10'}, {'x': 8.89, 'y': 8.89, 'id': 'E9', 'label': 'E9'}, {'x': 8.89, 'y': 6.35, 'id': 'E8', 'label': 'E8'}, {'x': 8.89, 'y': 3.81, 'id': 'E7', 'label': 'E7'}, {'x': 8.89, 'y': 1.27, 'id': 'E6', 'label': 'E6'}, {'x': 8.89, 'y': -1.27, 'id': 'E5', 'label': 'E5'}, {'x': 8.89, 'y': -3.81, 'id': 'E4', 'label': 'E4'}, {'x': 8.89, 'y': -6.35, 'id': 'E3', 'label': 'E3'}, {'x': 8.89, 'y': -8.89, 'id': 'E2', 'label': 'E2'}, {'x': 8.89, 'y': -11.43, 'id': 'E1', 'label': 'E1'}, {'x': 8.89, 'y': -13.97, 'id': 'E0', 'label': 'E0'}], 'other_th': [], 'smd': [{'name': 'IC1', 'value': 'MPR121', 'package': 'QFN-20-0.4MM-V2', 'pads': [{'x': 2.55, 'y': 1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 1.75, 'y': 1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 3.35, 'y': 1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 2.15, 'y': 1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 2.95, 'y': 1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 1.173, 'y': 0.0, 'dx': 0.75, 'dy': 0.195}, {'x': 1.173, 'y': -0.8, 'dx': 0.75, 'dy': 0.195}, {'x': 1.173, 'y': 0.8, 'dx': 0.75, 'dy': 0.195}, {'x': 1.173, 'y': -0.4, 'dx': 0.75, 'dy': 0.195}, {'x': 1.173, 'y': 0.4, 'dx': 0.75, 'dy': 0.195}, {'x': 3.915, 'y': 0.0, 'dx': 0.75, 'dy': 0.195}, {'x': 3.915, 'y': 0.8, 'dx': 0.75, 'dy': 0.195}, {'x': 3.915, 'y': -0.8, 'dx': 0.75, 'dy': 0.195}, {'x': 3.915, 'y': 0.4, 'dx': 0.75, 'dy': 0.195}, {'x': 3.915, 'y': -0.4, 'dx': 0.75, 'dy': 0.195}, {'x': 2.545, 'y': -1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 3.345, 'y': -1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 1.745, 'y': -1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 2.945, 'y': -1.372, 'dx': 0.195, 'dy': 0.75}, {'x': 2.145, 'y': -1.372, 'dx': 0.195, 'dy': 0.75}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': 0.0, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}, {'x': -0.0, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '75k', 'package': '0603-RES', 'pads': [{'x': 1.27, 'y': -9.74, 'dx': 1.0, 'dy': 1.1}, {'x': 1.27, 'y': -8.04, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -0.0, 'y': 2.96, 'dx': 1.0, 'dy': 1.1}, {'x': 0.0, 'y': 4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': 1.27, 'y': 11.01, 'dx': 1.0, 'dy': 1.1}, {'x': 1.27, 'y': 9.31, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': 0.0, 'y': 11.01, 'dx': 1.0, 'dy': 1.1}, {'x': -0.0, 'y': 9.31, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': -1.27, 'y': 11.01, 'dx': 1.0, 'dy': 1.1}, {'x': -1.27, 'y': 9.31, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='IC1', parts_at={'chip': 'IC1'})
extra = [[{'x': -8.89, 'y': 3.81, 'id': 'IRQ', 'label': 'IRQ'}, {'x': -8.89, 'y': 1.27, 'id': 'SCL', 'label': 'SCL'}, {'x': -8.89, 'y': -1.27, 'id': 'SDA', 'label': 'SDA'}], [{'x': -8.89, 'y': 6.35, 'id': '3V3', 'label': '3V3'}], [{'x': -8.89, 'y': -6.35, 'id': 'GND', 'label': 'GND'}], [{'x': -8.89, 'y': -3.81, 'id': 'ADDR', 'label': 'ADDR'}]]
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
