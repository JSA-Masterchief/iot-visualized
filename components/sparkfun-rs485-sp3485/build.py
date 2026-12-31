"""RS-485 transceiver breakout SP3485 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (RS485_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 22.86, 'height': 27.94, 'holes': [{'x': 8.89, 'y': -5.715, 'drill': 3.2}, {'x': 8.89, 'y': 5.715, 'drill': 3.2}, {'x': -8.89, 'y': 11.43, 'drill': 3.302}, {'x': -8.89, 'y': -11.43, 'drill': 3.302}, {'x': 8.89, 'y': 11.43, 'drill': 3.302}, {'x': 8.89, 'y': -11.43, 'drill': 3.302}], 'header': [{'x': -8.89, 'y': 5.08, 'id': 'VCC', 'label': '3-5V'}, {'x': -8.89, 'y': 2.54, 'id': 'RX_I', 'label': 'RX-I'}, {'x': -8.89, 'y': 0.0, 'id': 'TX_O', 'label': 'TX-O'}, {'x': -8.89, 'y': -2.54, 'id': 'RTS', 'label': 'RTS'}, {'x': -8.89, 'y': -5.08, 'id': 'GND', 'label': 'GND'}], 'other_th': [(0.0, 4.445), (2.54, 3.175), (0.0, 1.905), (0.0, -0.635), (0.0, -3.175), (2.54, 0.635), (2.54, -1.905), (2.54, -4.445), (6.35, -3.429), (6.35, 0.071), (6.35, 3.571), (-3.81, -12.7), (-1.27, -12.7), (1.27, -12.7), (3.81, -12.7)], 'smd': [{'name': 'U2', 'value': 'RS485SOIC', 'package': 'SO08', 'pads': [{'x': -5.715, 'y': -2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -4.445, 'y': -2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -3.175, 'y': -2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -1.905, 'y': -2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -1.905, 'y': 2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -3.175, 'y': 2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -4.445, 'y': 2.616, 'dx': 0.61, 'dy': 2.21}, {'x': -5.715, 'y': 2.616, 'dx': 0.61, 'dy': 2.21}]}, {'name': 'R3', 'value': '330', 'package': '0603-RES', 'pads': [{'x': -4.66, 'y': -6.35, 'dx': 1.1, 'dy': 1.0}, {'x': -2.96, 'y': -6.35, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'LED3', 'value': 'Green', 'package': 'LED-0603', 'pads': [{'x': -2.933, 'y': -7.874, 'dx': 1.0, 'dy': 1.0}, {'x': -4.687, 'y': -7.874, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'C3', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -6.477, 'y': 4.611, 'dx': 1.0, 'dy': 1.1}, {'x': -6.477, 'y': 6.311, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '220', 'package': '0603-RES', 'pads': [{'x': -3.214, 'y': 5.08, 'dx': 1.1, 'dy': 1.0}, {'x': -4.914, 'y': 5.08, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U2', parts_at={'chip': 'U2'})
extra = [[{'x': 10.16, 'y': 2.54, 'id': 'B', 'label': 'B'}, {'x': 10.16, 'y': -0.0, 'id': 'A', 'label': 'A'}, {'x': 10.16, 'y': -2.54, 'id': 'G', 'label': 'G'}]]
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
