"""AS6212 temperature sensor (SparkFun Qwiic). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (Sparkfun_AS6212_Qwiic.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 25.4, 'height': 25.4, 'holes': [{'x': 10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': 10.16, 'drill': 3.302}, {'x': -10.16, 'y': -10.16, 'drill': 3.302}, {'x': 10.16, 'y': -10.16, 'drill': 3.302}], 'header': [{'x': -6.35, 'y': -11.43, 'id': 'GND', 'label': 'GND'}, {'x': -3.81, 'y': -11.43, 'id': 'V3V3', 'label': '3V3'}, {'x': -1.27, 'y': -11.43, 'id': 'SDA', 'label': 'SDA'}, {'x': 1.27, 'y': -11.43, 'id': 'SCL', 'label': 'SCL'}, {'x': 3.81, 'y': -11.43, 'id': 'ALRT_AD1', 'label': 'ALRT/AD1'}, {'x': 6.35, 'y': -11.43, 'id': 'ADD0', 'label': 'ADD0'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': -0.572, 'y': -4.013, 'dx': 1.1, 'dy': 1.0}, {'x': -2.272, 'y': -4.013, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'D1', 'value': 'RED', 'package': 'LED-0603', 'pads': [{'x': -11.266, 'y': -4.724, 'dx': 1.0, 'dy': 1.0}, {'x': -9.512, 'y': -4.724, 'dx': 1.0, 'dy': 1.0}]}, {'name': 'J3', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': -11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': -7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': -7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'R1', 'value': '1k', 'package': '0603', 'pads': [{'x': -11.34, 'y': -6.172, 'dx': 1.1, 'dy': 1.0}, {'x': -9.64, 'y': -6.172, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R2', 'value': '10k', 'package': '0603', 'pads': [{'x': 10.4, 'y': 5.055, 'dx': 1.1, 'dy': 1.0}, {'x': 8.7, 'y': 5.055, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R4', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 9.056, 'y': -6.553, 'dx': 1.1, 'dy': 1.0}, {'x': 10.756, 'y': -6.553, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'R5', 'value': '2.2k', 'package': '0603', 'pads': [{'x': 9.081, 'y': -4.851, 'dx': 1.1, 'dy': 1.0}, {'x': 10.781, 'y': -4.851, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'J2', 'value': 'QWIIC_RA', 'package': 'JST04_1MM_RA JST', 'pads': [{'x': 11.295, 'y': -2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 11.295, 'y': 2.8, 'dx': 2.0, 'dy': 1.2}, {'x': 7.62, 'y': -1.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': -0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 0.5, 'dx': 1.35, 'dy': 0.6}, {'x': 7.62, 'y': 1.5, 'dx': 1.35, 'dy': 0.6}]}, {'name': 'U2', 'value': 'AS6212', 'package': 'WLCSP', 'pads': [{'x': 0.0, 'y': -0.2, 'dx': 0.25, 'dy': 0.25}, {'x': 0.4, 'y': -0.2, 'dx': 0.25, 'dy': 0.25}, {'x': 0.4, 'y': 0.2, 'dx': 0.25, 'dy': 0.25}, {'x': 0.0, 'y': 0.2, 'dx': 0.25, 'dy': 0.25}, {'x': -0.4, 'y': 0.2, 'dx': 0.25, 'dy': 0.25}, {'x': -0.4, 'y': -0.2, 'dx': 0.25, 'dy': 0.25}]}, {'name': 'R6', 'value': '10k', 'package': '0603', 'pads': [{'x': 10.375, 'y': 6.528, 'dx': 1.1, 'dy': 1.0}, {'x': 8.675, 'y': 6.528, 'dx': 1.1, 'dy': 1.0}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U2', parts_at={'chip': 'U2', 'qwiic': 'J3'})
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
