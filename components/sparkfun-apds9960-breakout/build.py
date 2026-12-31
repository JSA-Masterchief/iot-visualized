"""APDS-9960 RGB and gesture sensor breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_APDS-9960_RGB_and_Gesture_Sensor.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 20.32, 'holes': [{'x': -5.08, 'y': 7.62, 'drill': 3.302}, {'x': 5.08, 'y': 7.62, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': -8.89, 'id': 'VL', 'label': 'VL'}, {'x': -3.81, 'y': -8.89, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -8.89, 'id': 'VCC', 'label': 'VCC'}, {'x': 1.27, 'y': -8.89, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.81, 'y': -8.89, 'id': 'SCL', 'label': 'SCL'}, {'x': 6.35, 'y': -8.89, 'id': 'INT', 'label': 'INT'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'APDS-9960', 'package': 'APDS-9960', 'pads': [{'x': 0.7, 'y': 6.535, 'dx': 0.6, 'dy': 0.72}, {'x': 0.7, 'y': 5.565, 'dx': 0.6, 'dy': 0.72}, {'x': 0.7, 'y': 4.595, 'dx': 0.6, 'dy': 0.72}, {'x': 0.7, 'y': 3.625, 'dx': 0.6, 'dy': 0.72}, {'x': -0.7, 'y': 3.625, 'dx': 0.6, 'dy': 0.72}, {'x': -0.7, 'y': 4.595, 'dx': 0.6, 'dy': 0.72}, {'x': -0.7, 'y': 5.565, 'dx': 0.6, 'dy': 0.72}, {'x': -0.7, 'y': 6.535, 'dx': 0.6, 'dy': 0.72}]}, {'name': 'R1', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': 2.96, 'y': 3.175, 'dx': 1.1, 'dy': 1.0}, {'x': 4.66, 'y': 3.175, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 1.27, 'y': 1.485, 'dx': 1.0, 'dy': 1.1}, {'x': 1.27, 'y': -0.215, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'SJ1', 'value': '', 'package': 'SJ_3_PASTE1&2&3', 'pads': [{'x': 6.35, 'y': 1.448, 'dx': 1.27, 'dy': 0.635}, {'x': 6.35, 'y': 0.635, 'dx': 1.27, 'dy': 0.635}, {'x': 6.35, 'y': -0.178, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'C2', 'value': '1.0uF', 'package': '0603-CAP', 'pads': [{'x': -1.27, 'y': 1.485, 'dx': 1.0, 'dy': 1.1}, {'x': -1.27, 'y': -0.215, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C3', 'value': '1.0uF', 'package': '0603-CAP', 'pads': [{'x': -4.66, 'y': 3.175, 'dx': 1.1, 'dy': 1.0}, {'x': -2.96, 'y': 3.175, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': 'DNP', 'package': '0603-RES', 'pads': [{'x': -3.81, 'y': -0.215, 'dx': 1.0, 'dy': 1.1}, {'x': -3.81, 'y': 1.485, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 3.81, 'y': -0.215, 'dx': 1.0, 'dy': 1.1}, {'x': 3.81, 'y': 1.485, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'SJ2', 'value': 'SOLDERJUMPERNC', 'package': 'SJ_2S', 'pads': [{'x': -6.35, 'y': 0.223, 'dx': 1.27, 'dy': 0.635}, {'x': -6.35, 'y': 1.047, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'C1', 'value': '100uF', 'package': 'EIA7343', 'pads': [{'x': 3.17, 'y': -3.81, 'dx': 2.55, 'dy': 2.7}, {'x': -3.17, 'y': -3.81, 'dx': 2.55, 'dy': 2.7}]}]}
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
