"""SIM card socket breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Sim_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 31.242, 'holes': [{'x': -8.89, 'y': 12.319, 'drill': 3.302}, {'x': -8.89, 'y': -13.081, 'drill': 3.302}], 'header': [{'x': -11.43, 'y': 8.509, 'id': 'VCC', 'label': 'VCC'}, {'x': -11.43, 'y': 5.969, 'id': 'RST', 'label': 'RST'}, {'x': -11.43, 'y': 3.429, 'id': 'CLK', 'label': 'CLK'}, {'x': -11.43, 'y': 0.889, 'id': 'SW1', 'label': 'SW1'}, {'x': -11.43, 'y': -1.651, 'id': 'SW2', 'label': 'SW2'}, {'x': -11.43, 'y': -4.191, 'id': 'IO', 'label': 'I/O'}, {'x': -11.43, 'y': -6.731, 'id': 'VPP', 'label': 'VPP'}, {'x': -11.43, 'y': -9.271, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'U2', 'value': 'SIMHOLDER', 'package': 'SIMHOLDER2', 'pads': [{'x': 2.33, 'y': 13.949, 'dx': 1.2, 'dy': 2.2}, {'x': -0.27, 'y': 13.909, 'dx': 1.2, 'dy': 2.2}, {'x': 4.78, 'y': 13.909, 'dx': 1.2, 'dy': 2.2}, {'x': 7.31, 'y': 13.909, 'dx': 1.2, 'dy': 2.2}, {'x': 7.34, 'y': -11.361, 'dx': 1.2, 'dy': 2.0}, {'x': 4.7, 'y': -11.341, 'dx': 1.2, 'dy': 2.0}, {'x': 2.26, 'y': -11.361, 'dx': 1.2, 'dy': 2.0}, {'x': -0.1, 'y': -11.361, 'dx': 1.2, 'dy': 2.0}]}]}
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
