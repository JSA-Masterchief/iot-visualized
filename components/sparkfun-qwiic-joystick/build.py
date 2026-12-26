"""Qwiic joystick (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Qwiic Joystick.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 50.8, 'holes': [{'x': 10.16, 'y': 22.86, 'drill': 3.302}, {'x': -10.16, 'y': 22.86, 'drill': 3.302}, {'x': 10.16, 'y': 2.54, 'drill': 3.302}, {'x': -10.16, 'y': 2.54, 'drill': 3.302}, {'x': -10.16, 'y': -22.86, 'drill': 3.302}, {'x': 10.16, 'y': -22.86, 'drill': 3.302}], 'header': [{'x': -3.81, 'y': 24.13, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': 24.13, 'id': 'VCC', 'label': '3V3'}, {'x': 1.27, 'y': 24.13, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.81, 'y': 24.13, 'id': 'SCL', 'label': 'SCL'}], 'other_th': [(-2.54, 6.35), (-2.54, 3.81), (-0.0, 6.35), (0.0, 3.81), (2.54, 6.35), (2.54, 3.81), (-7.62, -6.032), (7.62, -6.032), (7.62, -19.367), (-7.62, -19.367), (2.54, -22.86), (0.0, -22.86), (-2.54, -22.86), (-10.16, -12.7), (-10.16, -15.24), (-10.16, -10.16), (3.175, -5.08), (-3.175, -5.08), (-3.175, 0.0), (3.175, 0.0)], 'smd': [{'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 5.5, 'y': 16.51, 'dx': 1.1, 'dy': 1.0}, {'x': 7.2, 'y': 16.51, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -0.877, 'y': 16.51, 'dx': 1.0, 'dy': 1.0}, {'x': 0.877, 'y': 16.51, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'J1', 'value': '', 'package': '1X04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 15.5, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': 9.9, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 14.2, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 13.2, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 12.2, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 11.2, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J4', 'value': '', 'package': '1X04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': 9.9, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 15.5, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': 11.2, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 12.2, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 13.2, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 14.2, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 7.2, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}, {'x': 5.5, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R6', 'value': '1k', 'package': '0603', 'pads': [{'x': 0.85, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}, {'x': -0.85, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R7', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -7.2, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}, {'x': -5.5, 'y': 19.05, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R8', 'value': '10k', 'package': '0603', 'pads': [{'x': -5.5, 'y': 16.51, 'dx': 1.1, 'dy': 1.0}, {'x': -7.2, 'y': 16.51, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U2', 'value': 'ATTINY85', 'package': 'ATTINY85', 'pads': [{'x': -3.683, 'y': 12.065, 'dx': 1.524, 'dy': 0.762}, {'x': -3.683, 'y': 10.795, 'dx': 1.524, 'dy': 0.762}, {'x': -3.683, 'y': 9.525, 'dx': 1.524, 'dy': 0.762}, {'x': -3.683, 'y': 8.255, 'dx': 1.524, 'dy': 0.762}, {'x': 3.727, 'y': 8.255, 'dx': 1.524, 'dy': 0.762}, {'x': 3.727, 'y': 9.525, 'dx': 1.524, 'dy': 0.762}, {'x': 3.727, 'y': 10.795, 'dx': 1.524, 'dy': 0.762}, {'x': 3.727, 'y': 12.065, 'dx': 1.524, 'dy': 0.762}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U2', parts_at={'chip': 'U2', 'qwiic': 'J1'})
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
# W9 review additions
kit.box("thumbstick_base", 25.4, 26.67, 9.0, 0.0, -12.06, 1.6, kit.mat("stick_black", (0.02, 0.02, 0.025), 0, .5), 0.4)
kit.cyl("thumbstick_stem", 3.0, 9.0, 0.0, -12.06, 10.6, kit.palette()["ic"], 24)
kit.cyl("thumbstick_cap", 6.5, 2.5, 0.0, -12.06, 19.6, kit.palette()["ic"], 32)
kit.export()
