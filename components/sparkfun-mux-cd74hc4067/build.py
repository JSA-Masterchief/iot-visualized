"""16-channel analog/digital mux breakout CD74HC4067 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Analog-Digital-Mux-Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 17.78, 'height': 40.64, 'holes': [{'x': 6.35, 'y': 17.78, 'drill': 3.302}, {'x': 6.35, 'y': -17.78, 'drill': 3.302}], 'header': [{'x': -7.62, 'y': 19.05, 'id': 'C15', 'label': 'C15'}, {'x': -7.62, 'y': 16.51, 'id': 'C14', 'label': 'C14'}, {'x': -7.62, 'y': 13.97, 'id': 'C13', 'label': 'C13'}, {'x': -7.62, 'y': 11.43, 'id': 'C12', 'label': 'C12'}, {'x': -7.62, 'y': 8.89, 'id': 'C11', 'label': 'C11'}, {'x': -7.62, 'y': 6.35, 'id': 'C10', 'label': 'C10'}, {'x': -7.62, 'y': 3.81, 'id': 'C9', 'label': 'C9'}, {'x': -7.62, 'y': 1.27, 'id': 'C8', 'label': 'C8'}, {'x': -7.62, 'y': -1.27, 'id': 'C7', 'label': 'C7'}, {'x': -7.62, 'y': -3.81, 'id': 'C6', 'label': 'C6'}, {'x': -7.62, 'y': -6.35, 'id': 'C5', 'label': 'C5'}, {'x': -7.62, 'y': -8.89, 'id': 'C4', 'label': 'C4'}, {'x': -7.62, 'y': -11.43, 'id': 'C3', 'label': 'C3'}, {'x': -7.62, 'y': -13.97, 'id': 'C2', 'label': 'C2'}, {'x': -7.62, 'y': -16.51, 'id': 'C1', 'label': 'C1'}, {'x': -7.62, 'y': -19.05, 'id': 'C0', 'label': 'C0'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MUX-74HC4067', 'package': 'SSOP24', 'pads': [{'x': -3.575, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -2.925, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -2.275, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -0.975, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -1.625, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -0.325, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 0.325, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 0.975, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 1.625, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 2.275, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -3.575, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -2.925, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -2.275, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -1.625, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -0.975, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': -0.325, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 0.325, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 0.975, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 1.625, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 2.275, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 2.925, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 3.575, 'y': -3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 3.575, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}, {'x': 2.925, 'y': 3.656, 'dx': 0.348, 'dy': 1.397}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 2.54, 'y': -8.04, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': -9.74, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '10K', 'package': '0603', 'pads': [{'x': 2.54, 'y': 7.2, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': 5.5, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': 7.62, 'y': 8.89, 'id': 'SIG', 'label': 'SIG'}, {'x': 7.62, 'y': 6.35, 'id': 'S3', 'label': 'S3'}, {'x': 7.62, 'y': 3.81, 'id': 'S2', 'label': 'S2'}, {'x': 7.62, 'y': 1.27, 'id': 'S1', 'label': 'S1'}, {'x': 7.62, 'y': -1.27, 'id': 'S0', 'label': 'S0'}, {'x': 7.62, 'y': -3.81, 'id': 'EN', 'label': 'EN'}, {'x': 7.62, 'y': -6.35, 'id': 'VCC', 'label': 'VCC'}, {'x': 7.62, 'y': -8.89, 'id': 'GND', 'label': 'GND'}]]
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
