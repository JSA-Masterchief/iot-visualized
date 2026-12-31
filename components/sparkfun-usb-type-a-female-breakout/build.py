"""USB Type A female breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (USB_Type_A_Female_Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 20.32, 'height': 25.4, 'holes': [{'x': -7.62, 'y': 10.16, 'drill': 3.302}, {'x': -7.62, 'y': -10.16, 'drill': 3.302}, {'x': 7.62, 'y': 10.16, 'drill': 3.302}, {'x': 7.62, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': 8.89, 'y': 3.81, 'id': 'VCC', 'label': 'VCC'}, {'x': 8.89, 'y': 1.27, 'id': 'DM', 'label': 'D-'}, {'x': 8.89, 'y': -1.27, 'id': 'DP', 'label': 'D+'}, {'x': 8.89, 'y': -3.81, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'JP1', 'value': 'USB+SHIELDUSB-A-S-NOSILK-FEMALE', 'package': 'USB-A-S-NOSILK-FEMALE', 'pads': [{'x': 1.672, 'y': 1.0, 'dx': 3.0, 'dy': 0.9}, {'x': 1.672, 'y': 3.5, 'dx': 3.0, 'dy': 0.9}, {'x': 1.672, 'y': -1.0, 'dx': 3.0, 'dy': 0.9}, {'x': 1.672, 'y': -3.5, 'dx': 3.0, 'dy': 0.9}]}, {'name': 'R1', 'value': '0', 'package': '0603-RES', 'pads': [{'x': 3.39, 'y': -8.89, 'dx': 1.1, 'dy': 1.0}, {'x': 1.69, 'y': -8.89, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='JP1', parts_at={'chip': 'JP1'})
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
