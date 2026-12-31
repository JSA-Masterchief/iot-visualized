"""74HC595 shift register breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Shift_Register_Breakout-74HC595.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 22.86, 'height': 30.48, 'holes': [], 'header': [{'x': -10.16, 'y': 8.89, 'id': 'QA', 'label': 'A'}, {'x': -10.16, 'y': 6.35, 'id': 'QB', 'label': 'B'}, {'x': -10.16, 'y': 3.81, 'id': 'QC', 'label': 'C'}, {'x': -10.16, 'y': 1.27, 'id': 'QD', 'label': 'D'}, {'x': -10.16, 'y': -1.27, 'id': 'QE', 'label': 'E'}, {'x': -10.16, 'y': -3.81, 'id': 'QF', 'label': 'F'}, {'x': -10.16, 'y': -6.35, 'id': 'QG', 'label': 'G'}, {'x': -10.16, 'y': -8.89, 'id': 'QH', 'label': 'H'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': '74LS595D', 'package': 'SO16', 'pads': [{'x': -1.803, 'y': 4.445, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': 3.175, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': 1.905, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': 0.635, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': -0.635, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': -1.905, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': -3.175, 'dx': 2.032, 'dy': 0.66}, {'x': -1.803, 'y': -4.445, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': -4.445, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': -3.175, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': -1.905, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': -0.635, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': 0.635, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': 1.905, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': 3.175, 'dx': 2.032, 'dy': 0.66}, {'x': 4.343, 'y': 4.445, 'dx': 2.032, 'dy': 0.66}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': -5.08, 'y': 13.97, 'id': 'VCC', 'label': 'VCC'}, {'x': -2.54, 'y': 13.97, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': 13.97, 'id': 'RESET', 'label': '/Reset'}, {'x': 2.54, 'y': 13.97, 'id': 'OE', 'label': '/OE'}, {'x': 5.08, 'y': 13.97, 'id': 'CLOCK', 'label': 'Clock'}, {'x': 7.62, 'y': 13.97, 'id': 'LATCH', 'label': 'L_Clock'}, {'x': 10.16, 'y': 13.97, 'id': 'SER_IN', 'label': 'SER_IN'}], [{'x': -5.08, 'y': -13.97, 'id': 'VCC_B', 'label': 'VCC'}, {'x': -2.54, 'y': -13.97, 'id': 'GND_B', 'label': 'GND'}, {'x': 0.0, 'y': -13.97, 'id': 'RESET_B', 'label': '/Reset'}, {'x': 2.54, 'y': -13.97, 'id': 'OE_B', 'label': '/OE'}, {'x': 5.08, 'y': -13.97, 'id': 'CLOCK_B', 'label': 'Clock'}, {'x': 7.62, 'y': -13.97, 'id': 'LATCH_B', 'label': 'L_Clock'}, {'x': 10.16, 'y': -13.97, 'id': 'SER_OUT', 'label': 'SER_OUT'}]]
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
