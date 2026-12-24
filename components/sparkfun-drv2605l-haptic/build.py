"""Haptic motor driver, DRV2605L (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Haptic_Motor_Driver_DRV2605L_v20_1.zip); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 20.32, 'holes': [{'x': -7.62, 'y': 7.62, 'drill': 3.302}, {'x': 7.62, 'y': 7.62, 'drill': 3.302}], 'header': [{'x': -8.89, 'y': 3.81, 'id': 'GND', 'label': 'GND'}, {'x': -8.89, 'y': 1.27, 'id': 'VCC', 'label': 'VCC'}, {'x': -8.89, 'y': -1.27, 'id': 'SDA', 'label': 'SDA'}, {'x': -8.89, 'y': -3.81, 'id': 'SCL', 'label': 'SCL'}, {'x': -8.89, 'y': -6.35, 'id': 'IN', 'label': 'IN'}, {'x': -8.89, 'y': -8.89, 'id': 'EN', 'label': 'EN'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '2.2k', 'package': '0603-RES', 'pads': [{'x': 3.651, 'y': -2.642, 'dx': 1.0, 'dy': 1.1}, {'x': 3.651, 'y': -4.342, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603-RES', 'pads': [{'x': -2.223, 'y': -2.642, 'dx': 1.0, 'dy': 1.1}, {'x': -2.223, 'y': -4.342, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'I2C', 'value': 'JUMPER-PAD-3-NC_BY_PASTE', 'package': 'PAD-JUMPER-3-NC_BY_PASTE_YES_SILK_FULL_BOX', 'pads': [{'x': 1.607, 'y': -3.334, 'dx': 0.635, 'dy': 1.27}, {'x': 0.794, 'y': -3.334, 'dx': 0.635, 'dy': 1.27}, {'x': -0.019, 'y': -3.334, 'dx': 0.635, 'dy': 1.27}]}, {'name': 'U1', 'value': 'DRV2605L', 'package': 'VSSOP-10', 'pads': [{'x': -1.429, 'y': 0.648, 'dx': 1.45, 'dy': 0.3}, {'x': 2.971, 'y': 0.648, 'dx': 1.45, 'dy': 0.3}, {'x': 2.971, 'y': 1.148, 'dx': 1.45, 'dy': 0.3}, {'x': -1.429, 'y': 1.148, 'dx': 1.45, 'dy': 0.3}, {'x': -1.429, 'y': 1.648, 'dx': 1.45, 'dy': 0.3}, {'x': -1.429, 'y': 2.148, 'dx': 1.45, 'dy': 0.3}, {'x': -1.429, 'y': 2.648, 'dx': 1.45, 'dy': 0.3}, {'x': 2.971, 'y': 1.648, 'dx': 1.45, 'dy': 0.3}, {'x': 2.971, 'y': 2.148, 'dx': 1.45, 'dy': 0.3}, {'x': 2.971, 'y': 2.648, 'dx': 1.45, 'dy': 0.3}]}, {'name': 'C3', 'value': '1.0uF', 'package': '0402-CAP', 'pads': [{'x': -2.803, 'y': 4.445, 'dx': 0.85, 'dy': 0.9}, {'x': -1.643, 'y': 4.445, 'dx': 0.85, 'dy': 0.9}]}, {'name': 'C1', 'value': '1.0uF', 'package': '0402-CAP', 'pads': [{'x': 1.801, 'y': 4.445, 'dx': 0.85, 'dy': 0.9}, {'x': 2.961, 'y': 4.445, 'dx': 0.85, 'dy': 0.9}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': 8.89, 'y': -1.27, 'id': 'OM', 'label': 'O-'}, {'x': 8.89, 'y': -3.81, 'id': 'OP', 'label': 'O+'}]]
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
