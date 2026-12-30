"""STHS34PF80 presence and motion sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Qwiic_Presence_STHS34PF80.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': -10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}, {'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': 10.16, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -11.43, 'id': 'V3V3', 'label': '3V3'}, {'x': -1.27, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -11.43, 'id': 'CS', 'label': 'CS'}, {'x': 6.35, 'y': -11.43, 'id': 'INT', 'label': 'INT'}], 'other_th': [], 'smd': [{'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -11.037, 'y': 5.715, 'dx': 1.0, 'dy': 1.0}, {'x': -9.283, 'y': 5.715, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'J1', 'value': 'Qwiic', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J2', 'value': 'Qwiic', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 3.39, 'y': -5.08, 'dx': 1.1, 'dy': 1.0}, {'x': 1.69, 'y': -5.08, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -3.39, 'y': -5.08, 'dx': 1.1, 'dy': 1.0}, {'x': -1.69, 'y': -5.08, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R3', 'value': '1k', 'package': '0603', 'pads': [{'x': -5.08, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}, {'x': -5.08, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '1.0uF', 'package': '0603', 'pads': [{'x': 5.08, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}, {'x': 5.08, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '10k', 'package': '0603', 'pads': [{'x': 4.23, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': 5.93, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U2', 'value': 'STHS34PF80', 'package': 'OLGA-10L', 'pads': [{'x': -1.475, 'y': 0.0, 'dx': 0.75, 'dy': 0.285}, {'x': -1.475, 'y': 0.5, 'dx': 0.75, 'dy': 0.285}, {'x': -1.475, 'y': 1.0, 'dx': 0.75, 'dy': 0.285}, {'x': -1.475, 'y': -0.5, 'dx': 0.75, 'dy': 0.285}, {'x': -1.475, 'y': -1.0, 'dx': 0.75, 'dy': 0.285}, {'x': 1.475, 'y': 0.0, 'dx': 0.75, 'dy': 0.285}, {'x': 1.475, 'y': -0.5, 'dx': 0.75, 'dy': 0.285}, {'x': 1.475, 'y': -1.0, 'dx': 0.75, 'dy': 0.285}, {'x': 1.475, 'y': 0.5, 'dx': 0.75, 'dy': 0.285}, {'x': 1.475, 'y': 1.0, 'dx': 0.75, 'dy': 0.285}]}, {'name': 'R5', 'value': '10k', 'package': '0603', 'pads': [{'x': 0.85, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': -0.85, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -5.93, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}, {'x': -4.23, 'y': 3.81, 'dx': 1.1, 'dy': 1.0}]}]}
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
kit.export()
