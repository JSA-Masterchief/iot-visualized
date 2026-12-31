"""RFM69HCW 915 MHz wireless transceiver breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (RFM69HCW_BOB.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 27.94, 'height': 20.32, 'holes': [], 'header': [{'x': 12.7, 'y': 8.89, 'id': 'DIO1', 'label': '1'}, {'x': 12.7, 'y': 6.35, 'id': 'DIO2', 'label': '2'}, {'x': 12.7, 'y': 3.81, 'id': 'DIO3', 'label': '3'}, {'x': 12.7, 'y': 1.27, 'id': 'DIO4', 'label': '4'}, {'x': 12.7, 'y': -1.27, 'id': 'DIO5', 'label': '5'}, {'x': 12.7, 'y': -3.81, 'id': 'GND_B', 'label': 'G'}, {'x': 12.7, 'y': -6.35, 'id': 'ANT', 'label': 'A'}, {'x': 12.7, 'y': -8.89, 'id': 'GND_C', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'RFM69HCW', 'package': 'RFM69HCW-XXXS2', 'pads': [{'x': -7.5, 'y': 2.27, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': 4.27, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': 6.27, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': 8.27, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': 0.27, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': -1.73, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': -3.73, 'dx': 3.0, 'dy': 1.2}, {'x': -7.5, 'y': -5.73, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': -5.73, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': -3.73, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': -1.73, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': 0.27, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': 2.27, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': 4.27, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': 6.27, 'dx': 3.0, 'dy': 1.2}, {'x': 7.5, 'y': 8.27, 'dx': 3.0, 'dy': 1.2}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -1.69, 'y': -8.89, 'dx': 1.1, 'dy': 1.0}, {'x': -3.39, 'y': -8.89, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C1', 'value': '10uF', 'package': '1210', 'pads': [{'x': 2.21, 'y': -8.572, 'dx': 1.2, 'dy': 2.0}, {'x': 5.41, 'y': -8.572, 'dx': 1.2, 'dy': 2.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -12.7, 'y': 8.89, 'id': 'MISO', 'label': 'O'}, {'x': -12.7, 'y': 6.35, 'id': 'MOSI', 'label': 'I'}, {'x': -12.7, 'y': 3.81, 'id': 'SCK', 'label': 'C'}, {'x': -12.7, 'y': 1.27, 'id': 'NSS', 'label': 'S'}, {'x': -12.7, 'y': -1.27, 'id': 'RESET', 'label': 'R'}, {'x': -12.7, 'y': -6.35, 'id': 'GND', 'label': 'G'}, {'x': -12.7, 'y': -8.89, 'id': '3V3', 'label': '3.3V'}], [{'x': -12.7, 'y': -3.81, 'id': 'DIO0', 'label': 'DIO0'}]]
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
