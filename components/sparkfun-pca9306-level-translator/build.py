"""PCA9306 I2C level translator breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Level_Translator_PCA9306.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 19.05, 'height': 12.7, 'holes': [], 'header': [{'x': 8.255, 'y': 5.08, 'id': 'EN', 'label': 'EN'}, {'x': 8.255, 'y': 2.54, 'id': 'SCL2', 'label': 'SCL2'}, {'x': 8.255, 'y': 0.0, 'id': 'SDA2', 'label': 'SDA2'}, {'x': 8.255, 'y': -2.54, 'id': 'VREF2', 'label': 'VREF2'}, {'x': 8.255, 'y': -5.08, 'id': 'GND_2', 'label': 'GND 2'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'PCA9306', 'package': 'VSSOP_8PIN', 'pads': [{'x': -0.935, 'y': 0.734, 'dx': 0.8, 'dy': 0.3}, {'x': -0.935, 'y': 0.234, 'dx': 0.8, 'dy': 0.3}, {'x': -0.935, 'y': -0.266, 'dx': 0.8, 'dy': 0.3}, {'x': -0.935, 'y': -0.766, 'dx': 0.8, 'dy': 0.3}, {'x': 2.165, 'y': -0.766, 'dx': 0.8, 'dy': 0.3}, {'x': 2.165, 'y': -0.266, 'dx': 0.8, 'dy': 0.3}, {'x': 2.165, 'y': 0.234, 'dx': 0.8, 'dy': 0.3}, {'x': 2.165, 'y': 0.734, 'dx': 0.8, 'dy': 0.3}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -1.905, 'y': -2.436, 'dx': 1.0, 'dy': 1.1}, {'x': -1.905, 'y': -4.136, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -0.381, 'y': -2.452, 'dx': 1.0, 'dy': 1.1}, {'x': -0.381, 'y': -4.152, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '200k', 'package': '0603', 'pads': [{'x': 1.626, 'y': 2.198, 'dx': 1.0, 'dy': 1.1}, {'x': 1.626, 'y': 3.898, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 0.127, 'y': 2.198, 'dx': 1.0, 'dy': 1.1}, {'x': 0.127, 'y': 3.898, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R5', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -1.651, 'y': 2.214, 'dx': 1.0, 'dy': 1.1}, {'x': -1.651, 'y': 3.914, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '100pF', 'package': '0603', 'pads': [{'x': 3.099, 'y': 2.198, 'dx': 1.0, 'dy': 1.1}, {'x': 3.099, 'y': 3.898, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -8.255, 'y': 2.54, 'id': 'SCL1', 'label': 'SCL1'}, {'x': -8.255, 'y': 0.0, 'id': 'SDA1', 'label': 'SDA1'}, {'x': -8.255, 'y': -2.54, 'id': 'VREF1', 'label': 'VREF1'}, {'x': -8.255, 'y': -5.08, 'id': 'GND', 'label': 'GND'}]]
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
