"""Soil moisture sensor, analog (SparkFun). Units: mm. Board outline, holes, header pads and component positions extracted from
SparkFun's published Eagle file (SparkFun_Soil_Moisture_Sensor.zip); component shapes are simplified boxes."""
import kit, fam
kit.start()
g = {'width': 22.86, 'height': 60.96, 'holes': [{'x': -8.89, 'y': 27.94, 'drill': 3.302}, {'x': 8.89, 'y': 27.94, 'drill': 3.302}], 'header': [{'x': -3.698, 'y': 26.899, 'id': 'VCC', 'label': 'VCC'}, {'x': -0.02, 'y': 26.899, 'id': 'GND', 'label': 'GND'}, {'x': 3.658, 'y': 26.899, 'id': 'SIG', 'label': 'SIG'}], 'other_th': [(-2.54, 24.13), (0.0, 24.13), (2.54, 24.13)], 'smd': [{'name': 'Q1', 'value': '2N3904', 'package': 'SOT23-3', 'pads': [{'x': -0.95, 'y': 18.05, 'dx': 0.8, 'dy': 0.9}, {'x': 0.95, 'y': 18.05, 'dx': 0.8, 'dy': 0.9}, {'x': 0.0, 'y': 20.15, 'dx': 0.8, 'dy': 0.9}]}, {'name': 'R1', 'value': '10k', 'package': '0603-RES', 'pads': [{'x': 2.54, 'y': 19.9, 'dx': 1.0, 'dy': 1.1}, {'x': 2.54, 'y': 18.2, 'dx': 1.0, 'dy': 1.1}]}, {'name': 'R2', 'value': '100', 'package': '0603-RES', 'pads': [{'x': -2.54, 'y': 18.2, 'dx': 1.0, 'dy': 1.1}, {'x': -2.54, 'y': 19.9, 'dx': 1.0, 'dy': 1.1}]}]}
fam.eagle_board(g, colour=(0.55, 0.0, 0.0), main='Q1', parts_at={'chip': 'Q1'})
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
_cuts = [[(-6.35, -31.48), (-6.35, -30.48), (-3.81, -22.86), (-3.81, 13.97), (-2.54, 15.24), (2.54, 15.24), (3.81, 13.97), (3.81, -22.86), (6.35, -30.48), (6.35, -31.48)], [(-12.43, -31.48), (-12.43, -22.86), (-11.43, -22.86), (-8.89, -30.48), (-8.89, -31.48)], [(8.89, -31.48), (8.89, -30.48), (11.43, -22.86), (12.43, -22.86), (12.43, -31.48)]]
pcb = kit.bpy.data.objects["pcb"]
for _poly in _cuts:
    _o = kit.outline_board("slot_cut", _poly[::-1], 10.0, pcb.data.materials[0])
    _o.location.z = -4.0
    _m = pcb.modifiers.new("s", "BOOLEAN")
    _m.object = _o
    _m.operation = "DIFFERENCE"
    kit.bpy.context.view_layer.objects.active = pcb
    kit.bpy.ops.object.modifier_apply(modifier="s")
    kit.bpy.data.objects.remove(_o)
kit.export()
