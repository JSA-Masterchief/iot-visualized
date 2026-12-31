"""ADXL362 accelerometer breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (ADXL362_BOB.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 10.16, 'holes': [], 'header': [{'x': -5.08, 'y': 3.81, 'id': 'SCK', 'label': 'SCK'}, {'x': -5.08, 'y': 1.27, 'id': 'MOSI', 'label': 'MOSI'}, {'x': -5.08, 'y': -1.27, 'id': 'MISO', 'label': 'MISO'}, {'x': -5.08, 'y': -3.81, 'id': 'CS', 'label': '!CS'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': '', 'package': 'ADXL362-1:1', 'pads': [{'x': -1.426, 'y': 1.0, 'dx': 0.952, 'dy': 0.3}, {'x': -1.426, 'y': 0.5, 'dx': 0.952, 'dy': 0.3}, {'x': -1.426, 'y': 0.0, 'dx': 0.952, 'dy': 0.3}, {'x': -1.426, 'y': -0.5, 'dx': 0.952, 'dy': 0.3}, {'x': -1.426, 'y': -1.0, 'dx': 0.952, 'dy': 0.3}, {'x': -0.5, 'y': -1.402, 'dx': 0.3, 'dy': 0.851}, {'x': 0.0, 'y': -1.402, 'dx': 0.3, 'dy': 0.851}, {'x': 0.5, 'y': -1.402, 'dx': 0.3, 'dy': 0.851}, {'x': 1.426, 'y': -1.0, 'dx': 0.952, 'dy': 0.3}, {'x': 1.426, 'y': -0.5, 'dx': 0.952, 'dy': 0.3}, {'x': 1.426, 'y': 0.0, 'dx': 0.952, 'dy': 0.3}, {'x': 1.426, 'y': 0.5, 'dx': 0.952, 'dy': 0.3}, {'x': 1.426, 'y': 1.0, 'dx': 0.952, 'dy': 0.3}, {'x': 0.5, 'y': 1.402, 'dx': 0.3, 'dy': 0.851}, {'x': 0.0, 'y': 1.402, 'dx': 0.3, 'dy': 0.851}, {'x': -0.5, 'y': 1.402, 'dx': 0.3, 'dy': 0.851}]}, {'name': 'C1', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': -0.85, 'y': 2.794, 'dx': 1.1, 'dy': 1.0}, {'x': 0.85, 'y': 2.794, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': 5.08, 'y': 3.81, 'id': 'VPLUS', 'label': 'V+'}, {'x': 5.08, 'y': 1.27, 'id': 'GND', 'label': 'GND'}, {'x': 5.08, 'y': -1.27, 'id': 'INT1', 'label': 'INT1'}, {'x': 5.08, 'y': -3.81, 'id': 'INT2', 'label': 'INT2'}]]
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
