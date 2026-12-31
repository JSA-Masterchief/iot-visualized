"""VM2020 analog MEMS microphone breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Analog_MEMS_Microphone_Breakout_VM2020.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 13.97, 'height': 10.16, 'holes': [{'x': -4.433, 'y': 0.0, 'drill': 0.4572}], 'header': [{'x': 5.715, 'y': 3.81, 'id': 'OUT_N', 'label': 'OUT-'}, {'x': 5.715, 'y': 1.27, 'id': 'OUT_P', 'label': 'OUT+'}, {'x': 5.715, 'y': -1.27, 'id': 'VCC', 'label': 'VCC'}, {'x': 5.715, 'y': -3.81, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -4.101, 'y': -2.769, 'dx': 1.1, 'dy': 1.0}, {'x': -2.401, 'y': -2.769, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': 'VM2020', 'package': 'VM2020', 'pads': [{'x': -2.333, 'y': 0.965, 'dx': 0.65, 'dy': 0.65}, {'x': -2.333, 'y': 0.0, 'dx': 0.6, 'dy': 0.6}, {'x': -2.333, 'y': -0.965, 'dx': 0.65, 'dy': 0.65}, {'x': -3.433, 'y': 1.015, 'dx': 0.46, 'dy': 0.46}, {'x': -5.063, 'y': 0.0, 'dx': 0.25, 'dy': 0.25}, {'x': -5.073, 'y': 1.015, 'dx': 0.46, 'dy': 0.46}, {'x': -5.073, 'y': -1.015, 'dx': 0.46, 'dy': 0.46}, {'x': -3.433, 'y': -1.015, 'dx': 0.46, 'dy': 0.46}]}]}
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
