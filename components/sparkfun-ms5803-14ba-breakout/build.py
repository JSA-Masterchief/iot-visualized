"""MS5803-14BA pressure sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_MS5803-14BA_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 17.78, 'holes': [{'x': -7.62, 'y': -1.27, 'drill': 3.048}, {'x': 7.62, 'y': 6.35, 'drill': 3.048}], 'header': [{'x': -7.62, 'y': -7.62, 'id': 'GND', 'label': 'GND'}, {'x': -5.08, 'y': -7.62, 'id': '3V3', 'label': '3.3v'}, {'x': -2.54, 'y': -7.62, 'id': 'SDA', 'label': 'SDA/SDI'}, {'x': 0.0, 'y': -7.62, 'id': 'SCL', 'label': 'SCL/SCLK'}, {'x': 2.54, 'y': -7.62, 'id': 'SDO', 'label': 'SDO'}, {'x': 5.08, 'y': -7.62, 'id': 'CS', 'label': 'AD/CS'}, {'x': 7.62, 'y': -7.62, 'id': 'PS', 'label': 'PS'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MS5803-14BA', 'package': 'MS5803', 'pads': [{'x': 1.9, 'y': 5.215, 'dx': 0.9, 'dy': 2.25}, {'x': 0.65, 'y': 5.215, 'dx': 0.9, 'dy': 2.25}, {'x': -0.65, 'y': 4.94, 'dx': 0.9, 'dy': 2.8}, {'x': -1.9, 'y': 5.215, 'dx': 0.9, 'dy': 2.25}, {'x': -1.9, 'y': -0.135, 'dx': 0.9, 'dy': 2.25}, {'x': -0.65, 'y': -0.135, 'dx': 0.9, 'dy': 2.25}, {'x': 0.65, 'y': -0.135, 'dx': 0.9, 'dy': 2.25}, {'x': 1.9, 'y': -0.135, 'dx': 0.9, 'dy': 2.25}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -1.944, 'y': -2.54, 'dx': 1.1, 'dy': 1.0}, {'x': -3.644, 'y': -2.54, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603-RES', 'pads': [{'x': -4.23, 'y': 4.064, 'dx': 1.1, 'dy': 1.0}, {'x': -5.93, 'y': 4.064, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603-RES', 'pads': [{'x': -4.23, 'y': 2.286, 'dx': 1.1, 'dy': 1.0}, {'x': -5.93, 'y': 2.286, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'SJ1', 'value': '', 'package': 'PAD-JUMPER-3-NC_BY_PASTE_YES_SILK_FULL_BOX', 'pads': [{'x': -8.128, 'y': 2.489, 'dx': 1.27, 'dy': 0.635}, {'x': -8.128, 'y': 3.302, 'dx': 1.27, 'dy': 0.635}, {'x': -8.128, 'y': 4.115, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'R3', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 6.438, 'y': -3.302, 'dx': 1.1, 'dy': 1.0}, {'x': 4.738, 'y': -3.302, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 6.438, 'y': 0.762, 'dx': 1.1, 'dy': 1.0}, {'x': 4.738, 'y': 0.762, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'SJ3', 'value': 'SOLDERJUMPERNO', 'package': 'SJ_2S-NO', 'pads': [{'x': 9.086, 'y': -3.302, 'dx': 0.635, 'dy': 1.27}, {'x': 8.186, 'y': -3.302, 'dx': 0.635, 'dy': 1.27}]}, {'name': 'SJ2', 'value': 'SOLDERJUMPERNO', 'package': 'SJ_2S-NO', 'pads': [{'x': 9.086, 'y': 0.762, 'dx': 0.635, 'dy': 1.27}, {'x': 8.186, 'y': 0.762, 'dx': 0.635, 'dy': 1.27}]}]}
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
