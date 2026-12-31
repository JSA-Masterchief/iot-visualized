"""H3LIS331DL high-g accelerometer breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Tri_Axis_Accel_Breakout-H3LIS331DL.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 20.32, 'holes': [{'x': -7.62, 'y': 7.62, 'drill': 3.302}, {'x': 7.62, 'y': 7.62, 'drill': 3.302}, {'x': 7.62, 'y': -7.62, 'drill': 3.302}, {'x': -7.62, 'y': -7.62, 'drill': 3.302}], 'header': [{'x': -3.81, 'y': -8.89, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -8.89, 'id': '3V3', 'label': '3.3V'}, {'x': 1.27, 'y': -8.89, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.81, 'y': -8.89, 'id': 'SCL', 'label': 'SCL'}], 'other_th': [], 'smd': [{'name': 'C2', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -6.35, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}, {'x': -6.35, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'H3LIS331DL', 'package': 'LGA-16-3X3', 'pads': [{'x': 0.5, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 1.0, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 0.0, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -0.5, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -1.0, 'y': 1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -0.5, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -1.0, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -0.0, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 0.5, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': 1.0, 'y': -1.4, 'dx': 0.28, 'dy': 0.7}, {'x': -1.4, 'y': 0.5, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': 0.0, 'dx': 0.7, 'dy': 0.28}, {'x': -1.4, 'y': -0.5, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': -0.5, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': -0.0, 'dx': 0.7, 'dy': 0.28}, {'x': 1.4, 'y': 0.5, 'dx': 0.7, 'dy': 0.28}]}, {'name': 'C1', 'value': '10uF', 'package': 'EIA3216', 'pads': [{'x': -3.81, 'y': 1.4, 'dx': 1.6, 'dy': 1.4}, {'x': -3.81, 'y': -1.4, 'dx': 1.6, 'dy': 1.4}]}, {'name': 'R4', 'value': '10k', 'package': '0603', 'pads': [{'x': 3.81, 'y': 2.96, 'dx': 1.0, 'dy': 1.1}, {'x': 3.81, 'y': 4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'JP2', 'value': 'JUMPER-SMT_2_NO_NO-SILK', 'package': 'SMT-JUMPER_2_NO_NO-SILK', 'pads': [{'x': 6.248, 'y': 3.048, 'dx': 0.635, 'dy': 1.27}, {'x': 5.436, 'y': 3.048, 'dx': 0.635, 'dy': 1.27}]}, {'name': 'JP1', 'value': 'JUMPER-SMT_3_2-NC_PASTE_NO-SILK', 'package': 'SMT-JUMPER_3_2-NC_PASTE_NO-SILK', 'pads': [{'x': -2.54, 'y': -5.893, 'dx': 1.27, 'dy': 0.635}, {'x': -2.54, 'y': -5.08, 'dx': 1.27, 'dy': 0.635}, {'x': -2.54, 'y': -4.267, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 0.039, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}, {'x': 1.739, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 0.039, 'y': -5.969, 'dx': 1.1, 'dy': 1.0}, {'x': 1.739, 'y': -5.969, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R1', 'value': '10k', 'package': '0603', 'pads': [{'x': 5.08, 'y': -4.533, 'dx': 1.0, 'dy': 1.1}, {'x': 5.08, 'y': -2.833, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'JP3', 'value': 'JUMPER-SMT_2_NC_PASTE_NO-SILK', 'package': 'SMT-JUMPER_2_NC_PASTE_NO-SILK', 'pads': [{'x': 6.706, 'y': -3.048, 'dx': 0.635, 'dy': 1.27}, {'x': 7.518, 'y': -3.048, 'dx': 0.635, 'dy': 1.27}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -3.81, 'y': 8.89, 'id': 'INT1', 'label': 'INT1'}, {'x': -1.27, 'y': 8.89, 'id': 'INT2', 'label': 'INT2'}, {'x': 1.27, 'y': 8.89, 'id': 'SA0', 'label': 'SA0'}, {'x': 3.81, 'y': 8.89, 'id': 'CS', 'label': 'CS'}]]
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
