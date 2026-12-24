"""TMP102 temperature sensor (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Digital_Temperature_Sensor_Breakout_-_TMP102.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 15.24, 'holes': [{'x': -5.08, 'y': 5.08, 'drill': 3.048}, {'x': 5.08, 'y': 5.08, 'drill': 3.048}], 'header': [{'x': -6.35, 'y': -6.35, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -6.35, 'id': 'VCC', 'label': '1.4-3.6V'}, {'x': -1.27, 'y': -6.35, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -6.35, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -6.35, 'id': 'ALT', 'label': 'ALT'}, {'x': 6.35, 'y': -6.35, 'id': 'ADD0', 'label': 'ADD0'}], 'other_th': [], 'smd': [{'name': 'R2', 'value': '4.7K', 'package': '0603-RES', 'pads': [{'x': -2.54, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '4.7K', 'package': '0603-RES', 'pads': [{'x': -0.0, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}, {'x': 0.0, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 2.54, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -5.08, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}, {'x': -5.08, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'TMP1021:1', 'package': 'SOT563-2', 'pads': [{'x': -0.776, 'y': 1.267, 'dx': 0.508, 'dy': 0.249}, {'x': 0.8, 'y': 1.267, 'dx': 0.508, 'dy': 0.249}, {'x': 0.8, 'y': 1.776, 'dx': 0.508, 'dy': 0.249}, {'x': 0.8, 'y': 0.772, 'dx': 0.508, 'dy': 0.249}, {'x': -0.776, 'y': 1.776, 'dx': 0.508, 'dy': 0.249}, {'x': -0.776, 'y': 0.772, 'dx': 0.508, 'dy': 0.249}]}, {'name': 'R4', 'value': '10K', 'package': '0603-RES', 'pads': [{'x': 5.08, 'y': -1.69, 'dx': 1.0, 'dy': 1.1}, {'x': 5.08, 'y': -3.39, 'dx': 1.0, 'dy': 1.1}]}]}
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
