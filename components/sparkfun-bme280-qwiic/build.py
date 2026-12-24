"""BME280 atmospheric sensor, Qwiic (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Qwiic_Atmospheric_Sensor__BME280_.zip); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -11.43, 'id': 'V3V3', 'label': '3V3'}, {'x': -1.27, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -11.43, 'id': 'CS', 'label': 'CS'}, {'x': 6.35, 'y': -11.43, 'id': 'ADR', 'label': 'ADR'}], 'other_th': [], 'smd': [{'name': 'R3', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -3.48, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}, {'x': -3.48, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -5.08, 'y': -2.96, 'dx': 1.0, 'dy': 1.1}, {'x': -5.08, 'y': -4.66, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'J1', 'value': 'QWIIC', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J2', 'value': 'QWIIC', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 3.81, 'y': -1.03, 'dx': 1.0, 'dy': 1.1}, {'x': 3.81, 'y': -2.73, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'BME280', 'package': 'LGA-8-2.5X2.5', 'pads': [{'x': -1.025, 'y': -0.975, 'dx': 0.5, 'dy': 0.35}, {'x': -1.025, 'y': -0.325, 'dx': 0.5, 'dy': 0.35}, {'x': -1.025, 'y': 0.325, 'dx': 0.5, 'dy': 0.35}, {'x': -1.025, 'y': 0.975, 'dx': 0.5, 'dy': 0.35}, {'x': 1.025, 'y': 0.975, 'dx': 0.5, 'dy': 0.35}, {'x': 1.025, 'y': 0.325, 'dx': 0.5, 'dy': 0.35}, {'x': 1.025, 'y': -0.325, 'dx': 0.5, 'dy': 0.35}, {'x': 1.025, 'y': -0.975, 'dx': 0.5, 'dy': 0.35}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 3.81, 'y': 0.522, 'dx': 1.0, 'dy': 1.1}, {'x': 3.81, 'y': 2.222, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R1', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -2.884, 'y': 2.997, 'dx': 1.1, 'dy': 1.0}, {'x': -4.584, 'y': 2.997, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 7.225, 'y': -5.69, 'dx': 1.1, 'dy': 1.0}, {'x': 5.525, 'y': -5.69, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -10.656, 'y': -7.087, 'dx': 1.0, 'dy': 1.0}, {'x': -8.902, 'y': -7.087, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R5', 'value': '1k', 'package': '0603', 'pads': [{'x': -8.929, 'y': -8.661, 'dx': 1.1, 'dy': 1.0}, {'x': -10.629, 'y': -8.661, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1', 'qwiic': 'J1'})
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
