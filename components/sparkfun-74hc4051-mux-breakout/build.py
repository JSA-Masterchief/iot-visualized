"""74HC4051 8-channel multiplexer breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun-74HC4051-8-Channel-Mux-Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 12.7, 'height': 27.94, 'holes': [{'x': 0.0, 'y': 11.43, 'drill': 3.302}, {'x': 0.0, 'y': -11.43, 'drill': 3.302}], 'header': [{'x': 5.08, 'y': 12.7, 'id': 'VEE_B', 'label': 'VEE'}, {'x': 5.08, 'y': 10.16, 'id': 'VCC_B', 'label': 'VCC'}, {'x': 5.08, 'y': 7.62, 'id': 'GND_B', 'label': 'GND'}, {'x': 5.08, 'y': 5.08, 'id': 'Y0', 'label': 'Y0'}, {'x': 5.08, 'y': 2.54, 'id': 'Y1', 'label': 'Y1'}, {'x': 5.08, 'y': -0.0, 'id': 'Y2', 'label': 'Y2'}, {'x': 5.08, 'y': -2.54, 'id': 'Y3', 'label': 'Y3'}, {'x': 5.08, 'y': -5.08, 'id': 'Y4', 'label': 'Y4'}, {'x': 5.08, 'y': -7.62, 'id': 'Y5', 'label': 'Y5'}, {'x': 5.08, 'y': -10.16, 'id': 'Y6', 'label': 'Y6'}, {'x': 5.08, 'y': -12.7, 'id': 'Y7', 'label': 'Y7'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 0.85, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': -0.85, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': '', 'package': 'DHVQFN-16-2.5X3.5MM', 'pads': [{'x': -0.25, 'y': 1.8, 'dx': 0.24, 'dy': 0.9}, {'x': -1.3, 'y': 1.25, 'dx': 0.9, 'dy': 0.24}, {'x': -1.3, 'y': 0.75, 'dx': 0.9, 'dy': 0.24}, {'x': -1.3, 'y': 0.25, 'dx': 0.9, 'dy': 0.24}, {'x': -1.3, 'y': -0.25, 'dx': 0.9, 'dy': 0.24}, {'x': -1.3, 'y': -0.75, 'dx': 0.9, 'dy': 0.24}, {'x': -1.3, 'y': -1.25, 'dx': 0.9, 'dy': 0.24}, {'x': -0.25, 'y': -1.8, 'dx': 0.24, 'dy': 0.9}, {'x': 0.25, 'y': -1.8, 'dx': 0.24, 'dy': 0.9}, {'x': 1.3, 'y': -1.25, 'dx': 0.9, 'dy': 0.24}, {'x': 1.3, 'y': -0.75, 'dx': 0.9, 'dy': 0.24}, {'x': 1.3, 'y': -0.25, 'dx': 0.9, 'dy': 0.24}, {'x': 1.3, 'y': 0.25, 'dx': 0.9, 'dy': 0.24}, {'x': 1.3, 'y': 0.75, 'dx': 0.9, 'dy': 0.24}, {'x': 1.3, 'y': 1.25, 'dx': 0.9, 'dy': 0.24}, {'x': 0.25, 'y': 1.8, 'dx': 0.24, 'dy': 0.9}, {'x': 0.0, 'y': 0.0, 'dx': 0.9, 'dy': 1.9}]}, {'name': 'R1', 'value': '10k', 'package': '0603', 'pads': [{'x': -0.85, 'y': -6.35, 'dx': 1.1, 'dy': 1.0}, {'x': 0.85, 'y': -6.35, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'JP1', 'value': 'VEE-GND', 'package': 'PAD-JUMPER-2-NC_BY_PASTE_NO_SILK', 'pads': [{'x': -0.0, 'y': 7.219, 'dx': 1.27, 'dy': 0.635}, {'x': 0.0, 'y': 8.033, 'dx': 1.27, 'dy': 0.635}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -5.08, 'y': 10.16, 'id': 'VEE', 'label': 'VEE'}, {'x': -5.08, 'y': 7.62, 'id': 'VCC', 'label': 'VCC'}, {'x': -5.08, 'y': 5.08, 'id': 'GND', 'label': 'GND'}, {'x': -5.08, 'y': 2.54, 'id': 'Z', 'label': 'Z'}, {'x': -5.08, 'y': -0.0, 'id': 'S0', 'label': 'S0'}, {'x': -5.08, 'y': -2.54, 'id': 'S1', 'label': 'S1'}, {'x': -5.08, 'y': -5.08, 'id': 'S2', 'label': 'S2'}, {'x': -5.08, 'y': -7.62, 'id': 'E', 'label': '!E!'}]]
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
