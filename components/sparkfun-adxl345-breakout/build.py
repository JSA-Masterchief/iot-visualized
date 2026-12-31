"""ADXL345 accelerometer breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (ADXL345_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 15.24, 'holes': [{'x': -7.62, 'y': 5.08, 'drill': 3.302}, {'x': 7.62, 'y': 5.08, 'drill': 3.302}], 'header': [{'x': -8.89, 'y': -6.35, 'id': 'GND', 'label': 'GND'}, {'x': -6.35, 'y': -6.35, 'id': 'VCC', 'label': 'VCC'}, {'x': -3.81, 'y': -6.35, 'id': 'CS', 'label': 'CS'}, {'x': -1.27, 'y': -6.35, 'id': 'INT1', 'label': 'INT1'}, {'x': 1.27, 'y': -6.35, 'id': 'INT2', 'label': 'INT2'}, {'x': 3.81, 'y': -6.35, 'id': 'SDO', 'label': 'SDO'}, {'x': 6.35, 'y': -6.35, 'id': 'SDA', 'label': 'SDA'}, {'x': 8.89, 'y': -6.35, 'id': 'SCL', 'label': 'SCL'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -3.962, 'y': 3.468, 'dx': 1.0, 'dy': 1.1}, {'x': -3.962, 'y': 5.168, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'CIO', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': 3.937, 'y': 3.468, 'dx': 1.0, 'dy': 1.1}, {'x': 3.937, 'y': 5.168, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C2', 'value': '10uF', 'package': 'EIA3216', 'pads': [{'x': 1.4, 'y': 5.461, 'dx': 1.4, 'dy': 1.6}, {'x': -1.4, 'y': 5.461, 'dx': 1.4, 'dy': 1.6}]}, {'name': 'U2', 'value': 'ADXL345PATRICK', 'package': 'LGA14_1:1_PATRICK', 'pads': [{'x': -1.898, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': -1.098, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': -0.298, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': 0.502, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': 1.302, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': 2.102, 'y': 1.621, 'dx': 0.5, 'dy': 1.124}, {'x': 2.202, 'y': 0.483, 'dx': 1.124, 'dy': 0.5}, {'x': 2.102, 'y': -0.655, 'dx': 0.5, 'dy': 1.124}, {'x': 1.302, 'y': -0.655, 'dx': 0.5, 'dy': 1.124}, {'x': 0.502, 'y': -0.655, 'dx': 0.5, 'dy': 1.124}, {'x': -0.298, 'y': -0.655, 'dx': 0.5, 'dy': 1.124}, {'x': -1.098, 'y': -0.655, 'dx': 0.5, 'dy': 1.124}, {'x': -1.898, 'y': -0.648, 'dx': 0.5, 'dy': 1.124}, {'x': -1.998, 'y': 0.483, 'dx': 1.124, 'dy': 0.5}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U2', parts_at={'chip': 'U2'})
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
