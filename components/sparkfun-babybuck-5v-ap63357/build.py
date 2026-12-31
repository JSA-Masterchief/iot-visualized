"""BabyBuck regulator breakout 5 V AP63357 (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Buck_Regulator_AP63357DV-7_BabyBuck5V.brd); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 15.875, 'height': 13.208, 'holes': [], 'header': [{'x': 6.54, 'y': 4.826, 'id': 'EN', 'label': 'EN'}, {'x': 6.54, 'y': 2.286, 'id': 'VIN', 'label': 'VIN'}, {'x': 6.54, 'y': -0.254, 'id': 'GND', 'label': 'GND'}, {'x': 6.54, 'y': -2.794, 'id': 'V5', 'label': '5V'}], 'other_th': [], 'smd': [{'name': 'C1', 'value': '47pF', 'package': '0402-TIGHT', 'pads': [{'x': -6.032, 'y': 0.516, 'dx': 0.6, 'dy': 0.6}, {'x': -6.032, 'y': 1.516, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C2', 'value': '0.1uF', 'package': '0402-TIGHT', 'pads': [{'x': -6.032, 'y': -0.516, 'dx': 0.6, 'dy': 0.6}, {'x': -6.032, 'y': -1.516, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'C3', 'value': '22uF', 'package': '0805', 'pads': [{'x': 3.746, 'y': -1.916, 'dx': 1.2, 'dy': 0.8}, {'x': 3.746, 'y': -0.116, 'dx': 1.2, 'dy': 0.8}]}, {'name': 'C4', 'value': '22uF', 'package': '0805', 'pads': [{'x': 3.746, 'y': -3.799, 'dx': 1.2, 'dy': 0.8}, {'x': 3.746, 'y': -5.599, 'dx': 1.2, 'dy': 0.8}]}, {'name': 'C6', 'value': '4.7uF', 'package': '0805', 'pads': [{'x': 0.826, 'y': 3.313, 'dx': 1.2, 'dy': 0.8}, {'x': 0.825, 'y': 1.513, 'dx': 1.2, 'dy': 0.8}]}, {'name': 'C5', 'value': '4.7uF', 'package': '0805', 'pads': [{'x': -0.952, 'y': 3.313, 'dx': 1.2, 'dy': 0.8}, {'x': -0.952, 'y': 1.513, 'dx': 1.2, 'dy': 0.8}]}, {'name': 'L1', 'value': '6.8UH', 'package': '07A7_6U8H', 'pads': [{'x': -3.982, 'y': -2.794, 'dx': 1.85, 'dy': 3.5}, {'x': 1.568, 'y': -2.794, 'dx': 1.85, 'dy': 3.5}]}, {'name': 'R1', 'value': '220K', 'package': '0402-TIGHT', 'pads': [{'x': -7.048, 'y': 1.516, 'dx': 0.6, 'dy': 0.6}, {'x': -7.048, 'y': 0.516, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R2', 'value': '41.2K', 'package': '0402-TIGHT', 'pads': [{'x': -6.032, 'y': 3.548, 'dx': 0.6, 'dy': 0.6}, {'x': -6.032, 'y': 2.548, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R3', 'value': '93.1k', 'package': '0402-TIGHT', 'pads': [{'x': -2.976, 'y': 4.953, 'dx': 0.6, 'dy': 0.6}, {'x': -1.976, 'y': 4.953, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'R4', 'value': '22k', 'package': '0402-TIGHT', 'pads': [{'x': -5.008, 'y': 4.953, 'dx': 0.6, 'dy': 0.6}, {'x': -4.008, 'y': 4.953, 'dx': 0.6, 'dy': 0.6}]}, {'name': 'U1', 'value': 'AP63357', 'package': 'V-DFN3020-13', 'pads': [{'x': -2.945, 'y': 3.29, 'dx': 1.5, 'dy': 0.8}, {'x': -2.945, 'y': 1.79, 'dx': 1.5, 'dy': 0.8}, {'x': -2.83, 'y': 2.54, 'dx': 1.73, 'dy': 0.4}, {'x': -3.995, 'y': 3.39, 'dx': 0.3, 'dy': 0.6}, {'x': -4.445, 'y': 3.39, 'dx': 0.3, 'dy': 0.6}, {'x': -4.895, 'y': 3.39, 'dx': 0.3, 'dy': 0.6}, {'x': -4.895, 'y': 1.69, 'dx': 0.3, 'dy': 0.6}, {'x': -4.445, 'y': 1.69, 'dx': 0.3, 'dy': 0.6}, {'x': -3.995, 'y': 1.69, 'dx': 0.3, 'dy': 0.6}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='U1', parts_at={'chip': 'U1'})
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
