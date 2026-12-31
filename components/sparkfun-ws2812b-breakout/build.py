"""WS2812B RGB LED breakout (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFunws2812bBreakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 17.78, 'height': 12.7, 'holes': [{'x': 6.35, 'y': 3.81, 'drill': 3.302}, {'x': -6.35, 'y': 3.81, 'drill': 3.302}], 'header': [{'x': -7.62, 'y': 0.0, 'id': '5V', 'label': '5V'}, {'x': -7.62, 'y': -2.54, 'id': 'DI', 'label': 'DI'}, {'x': -7.62, 'y': -5.08, 'id': 'GND', 'label': 'GND'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603-CAP', 'pads': [{'x': -4.445, 'y': -3.593, 'dx': 1.0, 'dy': 1.1}, {'x': -4.445, 'y': -1.893, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'WS2812B', 'package': 'WS2812B', 'pads': [{'x': -2.577, 'y': -0.534, 'dx': 1.651, 'dy': 1.0}, {'x': 2.577, 'y': -0.534, 'dx': 1.651, 'dy': 1.0}, {'x': 2.577, 'y': -3.734, 'dx': 1.651, 'dy': 1.0}, {'x': -2.577, 'y': -3.734, 'dx': 1.651, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
extra = [[{'x': 7.62, 'y': 0.0, 'id': '5V_B', 'label': '5V'}, {'x': 7.62, 'y': -2.54, 'id': 'DO', 'label': 'DO'}, {'x': 7.62, 'y': -5.08, 'id': 'GND_B', 'label': 'GND'}]]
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
