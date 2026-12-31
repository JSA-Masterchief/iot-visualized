"""Energy harvester breakout LTC3588 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Energy_Harvester_Breakout-LTC3588.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 12.7, 'holes': [], 'header': [{'x': 8.89, 'y': 5.08, 'id': 'GND', 'label': 'GND'}, {'x': 8.89, 'y': 2.54, 'id': 'D0', 'label': 'D0'}, {'x': 8.89, 'y': 0.0, 'id': 'D1', 'label': 'D1'}, {'x': 8.89, 'y': -2.54, 'id': 'EN', 'label': 'EN'}, {'x': 8.89, 'y': -5.08, 'id': 'VCC', 'label': 'VCC'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'LTC3588', 'package': 'MSOP-10-GNDPAD', 'pads': [{'x': 0.0, 'y': 0.0, 'dx': 2.083, 'dy': 2.794}, {'x': 2.11, 'y': -0.0, 'dx': 0.889, 'dy': 0.305}, {'x': 2.11, 'y': -0.5, 'dx': 0.889, 'dy': 0.305}, {'x': 2.11, 'y': -1.0, 'dx': 0.889, 'dy': 0.305}, {'x': 2.11, 'y': 0.5, 'dx': 0.889, 'dy': 0.305}, {'x': 2.11, 'y': 1.0, 'dx': 0.889, 'dy': 0.305}, {'x': -2.11, 'y': 0.0, 'dx': 0.889, 'dy': 0.305}, {'x': -2.11, 'y': -0.5, 'dx': 0.889, 'dy': 0.305}, {'x': -2.11, 'y': -1.0, 'dx': 0.889, 'dy': 0.305}, {'x': -2.11, 'y': 0.5, 'dx': 0.889, 'dy': 0.305}, {'x': -2.11, 'y': 1.0, 'dx': 0.889, 'dy': 0.305}]}, {'name': 'C1', 'value': '4.7uF', 'package': '0402-CAP', 'pads': [{'x': 0.0, 'y': 4.46, 'dx': 0.9, 'dy': 0.7}, {'x': -0.0, 'y': 3.16, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C3', 'value': '1uF', 'package': '0402-CAP', 'pads': [{'x': -6.35, 'y': -1.92, 'dx': 0.9, 'dy': 0.7}, {'x': -6.35, 'y': -0.62, 'dx': 0.9, 'dy': 0.7}]}, {'name': 'C7', 'value': '10uF', 'package': 'EIA3216', 'pads': [{'x': 3.94, 'y': -3.81, 'dx': 1.4, 'dy': 1.6}, {'x': 1.14, 'y': -3.81, 'dx': 1.4, 'dy': 1.6}]}, {'name': 'SJ1', 'value': 'D1', 'package': 'SJ_3_PASTE2&3', 'pads': [{'x': -3.353, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}, {'x': -2.54, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}, {'x': -1.727, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}]}, {'name': 'SJ2', 'value': 'D0', 'package': 'SJ_3_PASTE1&2', 'pads': [{'x': 3.353, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}, {'x': 2.54, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}, {'x': 1.727, 'y': 5.08, 'dx': 0.635, 'dy': 1.27}]}, {'name': 'U2', 'value': '10uH', 'package': 'CDRH3D28', 'pads': [{'x': -5.659, 'y': -3.803, 'dx': 1.4, 'dy': 1.5}, {'x': -1.86, 'y': -3.803, 'dx': 1.4, 'dy': 1.5}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -8.89, 'y': 5.08, 'id': 'GND_C', 'label': 'GND'}, {'x': -8.89, 'y': 2.54, 'id': 'GND_B', 'label': 'GND'}, {'x': -8.89, 'y': 0.0, 'id': 'PZ1', 'label': 'PZ1'}, {'x': -8.89, 'y': -2.54, 'id': 'PZ2', 'label': 'PZ2'}, {'x': -8.89, 'y': -5.08, 'id': 'VIN', 'label': 'VIN'}]]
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
