"""VEML6030 ambient light sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Ambient_Light_Sensor_VEML6030.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': 10.16, 'y': 10.16, 'drill': 3.048}, {'x': -10.16, 'y': 10.16, 'drill': 3.048}, {'x': 10.16, 'y': -10.16, 'drill': 3.048}, {'x': -10.16, 'y': -10.16, 'drill': 3.048}], 'header': [{'x': -5.08, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -11.43, 'id': 'V3V3', 'label': '3V3'}, {'x': 0.0, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 2.54, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.08, 'y': -11.43, 'id': 'INT', 'label': 'INT'}], 'other_th': [], 'smd': [{'name': 'J1', 'value': '', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J2', 'value': '', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R1', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -1.27, 'y': -5.93, 'dx': 1.0, 'dy': 1.1}, {'x': -1.27, 'y': -4.23, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '4.7k', 'package': '0603', 'pads': [{'x': 1.651, 'y': -4.23, 'dx': 1.0, 'dy': 1.1}, {'x': 1.651, 'y': -5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '10k', 'package': '0603', 'pads': [{'x': -3.81, 'y': -4.23, 'dx': 1.0, 'dy': 1.1}, {'x': -3.81, 'y': -5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 1.944, 'y': -1.778, 'dx': 1.1, 'dy': 1.0}, {'x': 3.644, 'y': -1.778, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'U1', 'value': 'VEML6030', 'package': 'VEML6030', 'pads': [{'x': 0.65, 'y': 0.88, 'dx': 0.3, 'dy': 0.55}, {'x': 0.0, 'y': 0.88, 'dx': 0.3, 'dy': 0.55}, {'x': -0.65, 'y': 0.88, 'dx': 0.3, 'dy': 0.55}, {'x': -0.65, 'y': -0.87, 'dx': 0.3, 'dy': 0.55}, {'x': -0.0, 'y': -0.87, 'dx': 0.3, 'dy': 0.55}, {'x': 0.65, 'y': -0.87, 'dx': 0.3, 'dy': 0.55}]}, {'name': 'R4', 'value': '1k', 'package': '0603', 'pads': [{'x': -10.959, 'y': 4.318, 'dx': 1.1, 'dy': 1.0}, {'x': -9.259, 'y': 4.318, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -9.359, 'y': 5.613, 'dx': 1.0, 'dy': 1.0}, {'x': -11.113, 'y': 5.613, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R5', 'value': '10k', 'package': '0603', 'pads': [{'x': 0.217, 'y': 3.099, 'dx': 1.1, 'dy': 1.0}, {'x': 1.917, 'y': 3.099, 'dx': 1.1, 'dy': 1.0}]}]}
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
