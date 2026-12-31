"""STTS22H temperature sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Temperature_Sensor-STTS22H.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': -10.16, 'y': 10.16, 'drill': 3.048}, {'x': -10.16, 'y': -10.16, 'drill': 3.048}, {'x': 10.16, 'y': 10.16, 'drill': 3.048}, {'x': 10.16, 'y': -10.16, 'drill': 3.048}], 'header': [{'x': -5.08, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -2.54, 'y': -11.43, 'id': 'V3V3', 'label': '3V3'}, {'x': 0.0, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 2.54, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 5.08, 'y': -11.43, 'id': 'INT', 'label': 'INT'}], 'other_th': [], 'smd': [{'name': 'R1', 'value': '2.2k', 'package': '0603', 'pads': [{'x': -2.54, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 2.54, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'J1', 'value': 'QWIIC_RIGHT_ANGLE', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.27, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.27, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.595, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.595, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.595, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.595, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'J2', 'value': 'QWIIC_RIGHT_ANGLE', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': 11.709, 'y': 6.109, 'dx': 1.0, 'dy': 1.0}, {'x': 11.709, 'y': 4.355, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'R4', 'value': '1k', 'package': '0603', 'pads': [{'x': 9.855, 'y': 4.433, 'dx': 1.0, 'dy': 1.1}, {'x': 9.855, 'y': 6.133, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R7', 'value': '56k', 'package': '0603', 'pads': [{'x': 2.54, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R8', 'value': '15k', 'package': '0603', 'pads': [{'x': -0.0, 'y': 4.23, 'dx': 1.0, 'dy': 1.1}, {'x': 0.0, 'y': 5.93, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U2', 'value': 'STTS22H', 'package': 'UDFN-6L', 'pads': [{'x': -0.89, 'y': 0.65, 'dx': 0.7, 'dy': 0.27}, {'x': -0.89, 'y': 0.0, 'dx': 0.7, 'dy': 0.27}, {'x': -0.89, 'y': -0.65, 'dx': 0.7, 'dy': 0.27}, {'x': 0.89, 'y': -0.65, 'dx': 0.7, 'dy': 0.27}, {'x': 0.89, 'y': 0.0, 'dx': 0.7, 'dy': 0.27}, {'x': 0.89, 'y': 0.65, 'dx': 0.7, 'dy': 0.27}, {'x': 0.01, 'y': 0.0, 'dx': 0.65, 'dy': 1.45}]}, {'name': 'R3', 'value': '10k', 'package': '0603', 'pads': [{'x': -4.191, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}, {'x': -4.191, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -2.54, 'y': -0.85, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': 0.85, 'dx': 1.0, 'dy': 1.1}]}]}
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
