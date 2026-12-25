"""MAX3232 RS-232 transceiver breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (MAX3232_Breakout_v11.brd (in the MAX3232_Breakout_v11 Eagle zip)); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 13.97, 'holes': [], 'header': [{'x': -11.43, 'y': -5.715, 'id': 'R2OUT', 'label': 'R2OUT'}, {'x': -8.89, 'y': -5.715, 'id': 'R1OUT', 'label': 'R1OUT'}, {'x': -6.35, 'y': -5.715, 'id': 'T2IN', 'label': 'T2IN'}, {'x': -3.81, 'y': -5.715, 'id': 'T1IN', 'label': 'T1IN'}, {'x': -1.27, 'y': -5.715, 'id': 'GND', 'label': 'GND'}, {'x': 1.27, 'y': -5.715, 'id': 'VCC', 'label': '3V-5.5V'}, {'x': 3.81, 'y': -5.715, 'id': 'R2IN', 'label': 'R2IN'}, {'x': 6.35, 'y': -5.715, 'id': 'R1IN', 'label': 'R1IN'}, {'x': 8.89, 'y': -5.715, 'id': 'T2OUT', 'label': 'T2OUT'}, {'x': 11.43, 'y': -5.715, 'id': 'T1OUT', 'label': 'T1OUT'}], 'other_th': [], 'smd': [{'name': 'U1', 'value': 'MAX3232', 'package': 'SO016', 'pads': [{'x': 4.445, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': 3.175, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': 1.905, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': 0.635, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': -0.635, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': -1.905, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': -3.175, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': -4.445, 'y': 3.435, 'dx': 0.6, 'dy': 1.2}, {'x': -4.445, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': -3.175, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': -1.905, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': -0.635, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': 0.635, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': 1.905, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': 3.175, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}, {'x': 4.445, 'y': -2.165, 'dx': 0.6, 'dy': 1.2}]}, {'name': 'C1', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': 5.168, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}, {'x': 3.468, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': 1.485, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}, {'x': -0.215, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C3', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': 7.755, 'y': 1.553, 'dx': 1.0, 'dy': 1.1}, {'x': 7.755, 'y': 3.253, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C4', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': -1.944, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}, {'x': -3.644, 'y': 5.715, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C5', 'value': '.1uF', 'package': '0603-CAP', 'pads': [{'x': 7.752, 'y': -2.166, 'dx': 1.0, 'dy': 1.1}, {'x': 7.752, 'y': -0.466, 'dx': 1.0, 'dy': 1.1}]}]}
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
