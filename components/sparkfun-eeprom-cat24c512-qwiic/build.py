"""CAT24C512 512 kbit EEPROM (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Qwiic EEPROM.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': -10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': -11.43, 'id': 'WP', 'label': 'WP'}, {'x': -2.54, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': 0.0, 'y': -11.43, 'id': '3V3', 'label': '3.3V'}, {'x': 2.54, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 5.08, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}], 'other_th': [], 'smd': [{'name': 'R4', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -1.27, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}, {'x': -1.27, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R5', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 1.27, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}, {'x': 1.27, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'J2', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -0.85, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}, {'x': 0.85, 'y': -4.191, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'J4', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R3', 'value': '1k', 'package': '0603', 'pads': [{'x': -7.708, 'y': 6.35, 'dx': 1.1, 'dy': 1.0}, {'x': -6.008, 'y': 6.35, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -11.037, 'y': 6.35, 'dx': 1.0, 'dy': 1.0}, {'x': -9.283, 'y': 6.35, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U1', 'value': 'CAT24C51', 'package': 'SO08', 'pads': [{'x': 2.8, 'y': -1.905, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': -0.635, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': 0.635, 'dx': 1.2, 'dy': 0.6}, {'x': 2.8, 'y': 1.905, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': 1.905, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': 0.635, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -0.635, 'dx': 1.2, 'dy': 0.6}, {'x': -2.8, 'y': -1.905, 'dx': 1.2, 'dy': 0.6}]}, {'name': 'R1', 'value': '100k', 'package': '0603', 'pads': [{'x': -6.184, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}, {'x': -4.484, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '100k', 'package': '0603', 'pads': [{'x': -2.628, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}, {'x': -0.928, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R6', 'value': '100k', 'package': '0603', 'pads': [{'x': 0.928, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}, {'x': 2.628, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R7', 'value': '100k', 'package': '0603', 'pads': [{'x': 6.184, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}, {'x': 4.484, 'y': -5.842, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1', 'qwiic': 'J2'})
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
