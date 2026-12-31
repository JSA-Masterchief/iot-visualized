"""MLX90393 3-axis magnetometer (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Qwiic_MLX90393_Magnetometer.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': 10.16, 'drill': 3.302}], 'header': [{'x': 11.43, 'y': 5.08, 'id': 'TRIG', 'label': 'TRIG'}, {'x': 11.43, 'y': 2.54, 'id': 'INT', 'label': 'INT'}, {'x': 11.43, 'y': 0.0, 'id': 'SCL', 'label': 'SCL'}, {'x': 11.43, 'y': -2.54, 'id': 'SDA', 'label': 'SDA'}, {'x': 11.43, 'y': -5.08, 'id': '3V3', 'label': '3.3V'}, {'x': 11.43, 'y': -7.62, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MLX90393_MAGNETOMETER', 'package': 'QFN-16_WITH_AXIES', 'pads': [{'x': 0.754, 'y': 1.498, 'dx': 0.3, 'dy': 0.85}, {'x': 0.254, 'y': 1.498, 'dx': 0.3, 'dy': 0.85}, {'x': -0.246, 'y': 1.498, 'dx': 0.3, 'dy': 0.85}, {'x': -0.746, 'y': 1.498, 'dx': 0.3, 'dy': 0.85}, {'x': -1.508, 'y': 0.746, 'dx': 0.85, 'dy': 0.3}, {'x': -1.508, 'y': 0.246, 'dx': 0.85, 'dy': 0.3}, {'x': -1.508, 'y': -0.254, 'dx': 0.85, 'dy': 0.3}, {'x': -1.508, 'y': -0.754, 'dx': 0.85, 'dy': 0.3}, {'x': -0.746, 'y': -1.506, 'dx': 0.3, 'dy': 0.85}, {'x': -0.246, 'y': -1.506, 'dx': 0.3, 'dy': 0.85}, {'x': 0.254, 'y': -1.506, 'dx': 0.3, 'dy': 0.85}, {'x': 0.754, 'y': -1.506, 'dx': 0.3, 'dy': 0.85}, {'x': 1.496, 'y': -0.764, 'dx': 0.85, 'dy': 0.3}, {'x': 1.496, 'y': -0.264, 'dx': 0.85, 'dy': 0.3}, {'x': 1.496, 'y': 0.236, 'dx': 0.85, 'dy': 0.3}, {'x': 1.496, 'y': 0.736, 'dx': 0.85, 'dy': 0.3}, {'x': 0.0, 'y': 0.0, 'dx': 1.6, 'dy': 1.6}]}, {'name': 'R1', 'value': '10k', 'package': '0603', 'pads': [{'x': 4.66, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': 2.96, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '10k', 'package': '0603', 'pads': [{'x': -4.66, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': -2.96, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -4.66, 'y': -4.064, 'dx': 1.1, 'dy': 1.0}, {'x': -2.96, 'y': -4.064, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 4.66, 'y': -4.064, 'dx': 1.1, 'dy': 1.0}, {'x': 2.96, 'y': -4.064, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'J3', 'value': '', 'package': '1X04_1MM_RA JST', 'pads': [{'x': -2.8, 'y': -11.295, 'dx': 1.2, 'dy': 2.0}, {'x': 2.8, 'y': -11.295, 'dx': 1.2, 'dy': 2.0}, {'x': -1.5, 'y': -7.62, 'dx': 0.6, 'dy': 1.35}, {'x': -0.5, 'y': -7.62, 'dx': 0.6, 'dy': 1.35}, {'x': 0.5, 'y': -7.62, 'dx': 0.6, 'dy': 1.35}, {'x': 1.5, 'y': -7.62, 'dx': 0.6, 'dy': 1.35}]}, {'name': 'J4', 'value': '', 'package': '1X04_1MM_RA JST', 'pads': [{'x': 2.8, 'y': 11.295, 'dx': 1.2, 'dy': 2.0}, {'x': -2.8, 'y': 11.295, 'dx': 1.2, 'dy': 2.0}, {'x': 1.5, 'y': 7.62, 'dx': 0.6, 'dy': 1.35}, {'x': 0.5, 'y': 7.62, 'dx': 0.6, 'dy': 1.35}, {'x': -0.5, 'y': 7.62, 'dx': 0.6, 'dy': 1.35}, {'x': -1.5, 'y': 7.62, 'dx': 0.6, 'dy': 1.35}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1', 'qwiic': 'J3'})
extra = [[{'x': -11.43, 'y': 5.08, 'id': 'CS', 'label': 'CS'}, {'x': -11.43, 'y': 2.54, 'id': 'MISO', 'label': 'MISO'}, {'x': -11.43, 'y': 0.0, 'id': 'MOSI', 'label': 'MOSI'}, {'x': -11.43, 'y': -2.54, 'id': 'SCLK', 'label': 'SCLK'}, {'x': -11.43, 'y': -5.08, 'id': '3V3_2', 'label': '3.3V'}, {'x': -11.43, 'y': -7.62, 'id': 'GND_2', 'label': 'GND'}]]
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
