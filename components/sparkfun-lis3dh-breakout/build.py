"""LIS3DH accelerometer breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_LIS3DH-Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 22.86, 'height': 12.7, 'holes': [{'x': -8.89, 'y': 0.0, 'drill': 3.302}, {'x': 8.89, 'y': 0.0, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': 5.08, 'id': 'CS', 'label': '!CS'}, {'x': -2.54, 'y': 5.08, 'id': 'SDO', 'label': 'SDO'}, {'x': 0.0, 'y': 5.08, 'id': 'SCL', 'label': 'SCL'}, {'x': 2.54, 'y': 5.08, 'id': 'SDA', 'label': 'SDA'}, {'x': 5.08, 'y': 5.08, 'id': 'VCC', 'label': 'VCC'}, {'x': 7.62, 'y': 5.08, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0402', 'pads': [{'x': 3.484, 'y': -0.889, 'dx': 0.85, 'dy': 0.9}, {'x': 4.644, 'y': -0.889, 'dx': 0.85, 'dy': 0.9}]}, {'name': 'C2', 'value': '10uF', 'package': '0603', 'pads': [{'x': 3.214, 'y': -2.286, 'dx': 1.1, 'dy': 1.0}, {'x': 4.914, 'y': -2.286, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 3.468, 'y': 0.508, 'dx': 1.1, 'dy': 1.0}, {'x': 5.168, 'y': 0.508, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -1.055, 'y': 2.921, 'dx': 1.1, 'dy': 1.0}, {'x': -2.755, 'y': 2.921, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '10k', 'package': '0603', 'pads': [{'x': 3.468, 'y': 2.794, 'dx': 1.1, 'dy': 1.0}, {'x': 5.168, 'y': 2.794, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': 'LIS3DH', 'package': 'LGA-16-3X3', 'pads': [{'x': -1.4, 'y': 0.5, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': 1.0, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': 0.0, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': -0.5, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': -1.0, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': -0.5, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': -1.0, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': -0.0, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': 0.5, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': 1.0, 'dx': 0.7, 'dy': 0.28}, {'x': -0.5, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -0.0, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 0.5, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 0.5, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 0.0, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -0.5, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}]}, {'name': 'R4', 'value': '10k', 'package': '0603', 'pads': [{'x': -4.572, 'y': 2.501, 'dx': 1.0, 'dy': 1.1}, {'x': -4.572, 'y': 0.801, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -5.08, 'y': -5.08, 'id': 'INT2', 'label': 'I2'}, {'x': -2.54, 'y': -5.08, 'id': 'INT1', 'label': 'I1'}, {'x': 0.0, 'y': -5.08, 'id': 'ADC3', 'label': 'A3'}, {'x': 2.54, 'y': -5.08, 'id': 'ADC2', 'label': 'A2'}, {'x': 5.08, 'y': -5.08, 'id': 'ADC1', 'label': 'A1'}, {'x': 7.62, 'y': -5.08, 'id': 'GND_B', 'label': 'GND'}]]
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
