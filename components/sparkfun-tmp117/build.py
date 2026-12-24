"""TMP117 precision temperature sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Sparkfun_TMP117_Qwiic_v1.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': -10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -5.08, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -11.43, 'id': '3V3', 'label': '3.3V'}, {'x': 0.0, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 2.54, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.08, 'y': -11.43, 'id': 'INT', 'label': 'INT'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -3.175, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}, {'x': -3.175, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -9.639, 'y': -4.724, 'dx': 1.0, 'dy': 1.0}, {'x': -11.393, 'y': -4.724, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'J3', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R1', 'value': '1k', 'package': '0603', 'pads': [{'x': -9.691, 'y': -6.198, 'dx': 1.1, 'dy': 1.0}, {'x': -11.391, 'y': -6.198, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '10k', 'package': '0603', 'pads': [{'x': -7.2, 'y': 4.445, 'dx': 1.1, 'dy': 1.0}, {'x': -5.5, 'y': 4.445, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '10k', 'package': '0603', 'pads': [{'x': 3.175, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}, {'x': 3.175, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 9.017, 'y': -4.611, 'dx': 1.0, 'dy': 1.1}, {'x': 9.017, 'y': -6.311, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R5', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 11.354, 'y': -4.611, 'dx': 1.0, 'dy': 1.1}, {'x': 11.354, 'y': -6.311, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'J2', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'U1', 'value': 'TMP117', 'package': 'TMP117', 'pads': [{'x': 0.975, 'y': 0.65, 'dx': 0.45, 'dy': 0.3}, {'x': 0.975, 'y': -0.0, 'dx': 0.45, 'dy': 0.3}, {'x': 0.975, 'y': -0.65, 'dx': 0.45, 'dy': 0.3}, {'x': -0.975, 'y': -0.65, 'dx': 0.45, 'dy': 0.3}, {'x': -0.975, 'y': 0.0, 'dx': 0.45, 'dy': 0.3}, {'x': -0.975, 'y': 0.65, 'dx': 0.45, 'dy': 0.3}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1', 'qwiic': 'J3'})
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
