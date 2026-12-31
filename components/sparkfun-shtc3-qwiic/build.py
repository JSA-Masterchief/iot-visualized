"""SHTC3 humidity and temperature sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SHTC3 Breakout.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': -10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -3.81, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -1.27, 'y': -11.43, 'id': '3V3', 'label': '3.3V'}, {'x': 1.27, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 3.81, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}], 'other_th': [], 'smd': [{'name': 'J2', 'value': 'QWIIC_RIGHT_ANGLE', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J4', 'value': 'QWIIC_RIGHT_ANGLE', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R3', 'value': '1k', 'package': '0603', 'pads': [{'x': -7.454, 'y': -7.112, 'dx': 1.1, 'dy': 1.0}, {'x': -5.754, 'y': -7.112, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -5.727, 'y': -5.461, 'dx': 1.0, 'dy': 1.0}, {'x': -7.481, 'y': -5.461, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'U1', 'value': 'SHTC3', 'package': 'SHTC3', 'pads': [{'x': -0.798, 'y': -0.008, 'dx': 0.55, 'dy': 0.35}, {'x': -0.798, 'y': -1.008, 'dx': 0.55, 'dy': 0.35}, {'x': 1.052, 'y': -1.008, 'dx': 0.55, 'dy': 0.35}, {'x': 1.052, 'y': -0.008, 'dx': 0.55, 'dy': 0.35}, {'x': 0.127, 'y': -0.508, 'dx': 0.7, 'dy': 1.6}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 0.977, 'y': 4.572, 'dx': 1.1, 'dy': 1.0}, {'x': -0.723, 'y': 4.572, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 0.977, 'y': 6.35, 'dx': 1.1, 'dy': 1.0}, {'x': -0.723, 'y': 6.35, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -0.723, 'y': 1.651, 'dx': 1.1, 'dy': 1.0}, {'x': 0.977, 'y': 1.651, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'PWRLED', 'value': 'JUMPER-SMT_2_NC_TRACE_SILK', 'package': 'SMT-JUMPER_2_NC_TRACE_SILK', 'pads': [{'x': -6.604, 'y': -9.004, 'dx': 1.27, 'dy': 0.66}, {'x': -6.604, 'y': -10.046, 'dx': 1.27, 'dy': 0.66}]}]}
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
