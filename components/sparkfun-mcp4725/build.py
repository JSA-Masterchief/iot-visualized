"""MCP4725 12-bit DAC (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (MCP4725_Breakout_v14.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.24, 'height': 15.24, 'holes': [{'x': 5.715, 'y': 5.715, 'drill': 3.302}, {'x': 5.715, 'y': -5.715, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': 6.35, 'id': 'OUT', 'label': 'OUT'}, {'x': -6.35, 'y': 3.81, 'id': 'GND_2', 'label': 'GND'}, {'x': -6.35, 'y': 1.27, 'id': 'SCL', 'label': 'SCL'}, {'x': -6.35, 'y': -1.27, 'id': 'SDA', 'label': 'SDA'}, {'x': -6.35, 'y': -3.81, 'id': 'VCC', 'label': 'VCC'}, {'x': -6.35, 'y': -6.35, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': 1.905, 'y': 3.595, 'dx': 1.0, 'dy': 1.1}, {'x': 1.905, 'y': 5.295, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '4.7k', 'package': '0603-RES', 'pads': [{'x': 0.0, 'y': 5.295, 'dx': 1.0, 'dy': 1.1}, {'x': -0.0, 'y': 3.595, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603-RES', 'pads': [{'x': -1.905, 'y': 3.595, 'dx': 1.0, 'dy': 1.1}, {'x': -1.905, 'y': 5.295, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'MCP4725', 'package': 'SOT23-6', 'pads': [{'x': -1.3, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}, {'x': -1.3, 'y': 0.0, 'dx': 1.2, 'dy': 0.55}, {'x': -1.3, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 1.3, 'y': -0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 1.3, 'y': 0.95, 'dx': 1.2, 'dy': 0.55}, {'x': 1.3, 'y': -0.0, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'SJ2', 'value': 'JUMPER-PAD-3-2OF3_NC_BY_PASTE', 'package': 'PAD-JUMPER-3-2OF3_NC_BY_PASTE_YES_SILK_FULL_BOX', 'pads': [{'x': -0.0, 'y': -5.258, 'dx': 1.27, 'dy': 0.635}, {'x': 0.0, 'y': -4.445, 'dx': 1.27, 'dy': 0.635}, {'x': 0.0, 'y': -3.632, 'dx': 1.27, 'dy': 0.635}]}, {'name': 'R3', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': 1.905, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}, {'x': 1.905, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}]}]}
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
