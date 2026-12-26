"""LOLIN D1 mini HP303B shield (barometric pressure and temperature, I2C). Units: mm. Z up, board bottom at z=0.
Outline, holes and header pads are the D1 mini layout (approximate for this shield). The HP303B, the pull-ups,
the SDO jumper and the 4-pin I2C connector are boxes placed by eye."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
pcb = kit.outline_board("pcb", [(11.3, -14.1), (11.688, -14.049), (12.05, -13.899), (12.361, -13.661), (12.599, -13.35), (12.749, -12.988), (12.8, -12.6), (12.8, 12.6), (12.749, 12.988), (12.599, 13.35), (12.361, 13.661), (12.05, 13.899), (11.688, 14.049), (11.3, 14.1), (-11.3, 14.1), (-11.688, 14.049), (-12.05, 13.899), (-12.361, 13.661), (-12.599, 13.35), (-12.749, 12.988), (-12.8, 12.6), (-12.8, -6.2), (-10.8, -7.3), (-10.8, -12.6), (-10.749, -12.988), (-10.599, -13.35), (-10.361, -13.661), (-10.05, -13.899), (-9.688, -14.049), (-9.3, -14.1)], BT, kit.mat("pcb_hp303b", (0.026, 0.127, 0.55), 0, .5))
kit.drill(pcb, 0.8, 7.1, 11.8)
kit.torus("hole_ring", 1.1, 0.12, 7.1, 11.8, BT, P["tin"])
kit.drill(pcb, 0.8, -9.8, -12.7)
kit.torus("hole_ring", 1.1, 0.12, -9.8, -12.7, BT, P["tin"])
kit.cyl("pad", 0.6, 0.04, -11.43, 12.6, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, 10.06, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, 7.52, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, 4.98, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, 2.44, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, -0.1, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, -2.64, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, -11.43, -5.18, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, 12.6, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, 10.06, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, 7.52, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, 4.98, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, 2.44, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, -0.1, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, -2.64, BT, P["gold"], 20)
kit.cyl("pad", 0.6, 0.04, 11.43, -5.18, BT, P["gold"], 20)
kit.pin_anchor("SCL", 11.43, 7.52, BT + 0.8)
kit.pin_anchor("SDA", 11.43, 4.98, BT + 0.8)
kit.pin_anchor("3V3", -11.43, -5.18, BT + 0.8)
kit.pin_anchor("GND", 11.43, -2.64, BT + 0.8)
# W9 review additions (positions measured on the wemos.cc product photo)
kit.box("hp303b", 4.1, 3.8, 1.0, 2.0, -10.8, BT, P["ic"], 0.05)
fam.chip_text("HP303B", 0.6, 2.0, -10.8, BT + 1.01)
kit.part_anchor("sensor", 2.0, -10.8, BT + 1.6)
kit.box("pullups", 1.6, 0.8, 0.5, 0.2, -9.8, BT, P["ic"], 0.05)
kit.box("pullups", 1.6, 0.8, 0.5, 3.8, -8.9, BT, P["ic"], 0.05)
kit.part_anchor("pullups", 0.2, -9.8, BT + 1.1)
kit.box("jumper", 2.0, 2.0, 0.3, 5.0, -11.5, BT, P["gold"], 0.05)
kit.part_anchor("sdo_jumper", 5.0, -11.5, BT + 0.9)
kit.box("i2c_port", 6.4, 4.7, 3.0, -2.7, -2.2, BT, P["white"], 0.2)
kit.part_anchor("i2c_port", -2.7, -2.2, BT + 3.6)
_cuts = [(-8.0, -6.3, -13.2, 0.9), (6.2, 7.9, -13.2, 0.9), (-8.0, 7.9, -0.9, 0.9)]
for _x0, _x1, _y0, _y1 in _cuts:
    _o = kit.box("slot_cut", _x1 - _x0, _y1 - _y0, 10.0, (_x0 + _x1) / 2, (_y0 + _y1) / 2, -4.0, pcb.data.materials[0])
    _m = pcb.modifiers.new("s", "BOOLEAN")
    _m.object = _o
    _m.operation = "DIFFERENCE"
    kit.bpy.context.view_layer.objects.active = pcb
    kit.bpy.ops.object.modifier_apply(modifier="s")
    kit.bpy.data.objects.remove(_o)
kit.export()
