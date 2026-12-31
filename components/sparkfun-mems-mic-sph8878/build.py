"""Analog MEMS microphone SPH8878LR5H-1 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Analog_MEMS_Microphone_Breakout_SPH8878LR5H-1.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 13.97, 'height': 10.16, 'holes': [{'x': -4.445, 'y': -1.27, 'drill': 0.9}], 'header': [{'x': 5.715, 'y': 2.54, 'id': 'AUD', 'label': 'AUD'}, {'x': 5.715, 'y': 0.0, 'id': 'GND', 'label': 'GND'}, {'x': 5.715, 'y': -2.54, 'id': 'VCC', 'label': 'VCC'}], 'other_th': [(-4.445, 2.54)], 'smd': [{'name': 'R1', 'value': '10k', 'package': '0603', 'pads': [{'x': 3.962, 'y': -0.776, 'dx': 1.0, 'dy': 1.1}, {'x': 3.962, 'y': -2.476, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '10k', 'package': '0603', 'pads': [{'x': 3.962, 'y': 2.501, 'dx': 1.0, 'dy': 1.1}, {'x': 3.962, 'y': 0.801, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R3', 'value': '4.7k', 'package': '0603', 'pads': [{'x': -2.235, 'y': 2.096, 'dx': 1.0, 'dy': 1.1}, {'x': -2.235, 'y': 3.796, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R4', 'value': '300k', 'package': '0603', 'pads': [{'x': 0.977, 'y': 2.362, 'dx': 1.1, 'dy': 1.0}, {'x': -0.723, 'y': 2.362, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C3', 'value': '27pF', 'package': '0603', 'pads': [{'x': -0.723, 'y': 3.835, 'dx': 1.1, 'dy': 1.0}, {'x': 0.977, 'y': 3.835, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C4', 'value': '0.1uF', 'package': '0603', 'pads': [{'x': 0.291, 'y': -2.692, 'dx': 1.1, 'dy': 1.0}, {'x': -1.409, 'y': -2.692, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C1', 'value': '4.7uF', 'package': '0603', 'pads': [{'x': -5.524, 'y': 3.835, 'dx': 1.1, 'dy': 1.0}, {'x': -3.824, 'y': 3.835, 'dx': 1.1, 'dy': 1.0}]}, {'name': 'C2', 'value': '1.0uF', 'package': '0603', 'pads': [{'x': 2.489, 'y': 0.801, 'dx': 1.0, 'dy': 1.1}, {'x': 2.489, 'y': 2.501, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'U1', 'value': 'OPA344', 'package': 'SOT23-5', 'pads': [{'x': 0.945, 'y': -1.28, 'dx': 1.2, 'dy': 0.55}, {'x': 0.945, 'y': -0.33, 'dx': 1.2, 'dy': 0.55}, {'x': 0.945, 'y': 0.62, 'dx': 1.2, 'dy': 0.55}, {'x': -1.656, 'y': 0.62, 'dx': 1.2, 'dy': 0.55}, {'x': -1.656, 'y': -1.28, 'dx': 1.2, 'dy': 0.55}]}, {'name': 'U3', 'value': 'SPH8878LR5H-1', 'package': 'SPH8878LR5H-1', 'pads': [{'x': -5.263, 'y': 0.785, 'dx': 0.685, 'dy': 0.482}, {'x': -5.263, 'y': -0.018, 'dx': 0.685, 'dy': 0.523}, {'x': -3.627, 'y': -0.018, 'dx': 0.685, 'dy': 0.523}, {'x': -3.627, 'y': 0.785, 'dx': 0.685, 'dy': 0.482}, {'x': -4.455, 'y': -1.93, 'dx': 0.25, 'dy': 0.25}, {'x': -4.445, 'y': 0.393, 'dx': 0.4, 'dy': 0.4}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U3', parts_at={'chip': 'U3'})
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
