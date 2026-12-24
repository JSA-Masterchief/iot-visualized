"""LM7805 5 V linear regulator, TO-220. Units: mm.
Lead spacing 2.54 mm and body outline from KiCad TO-220-3_Vertical; pins 1 IN, 2 GND, 3 OUT from the
TI datasheet. Tab height and hole are approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 10.0, 4.4, 9.0, 0, 0, 0, P["ic"], 0.15)
tab = kit.box("tab", 10.0, 1.3, 6.5, 0, 1.55, 9.0, P["steel"], 0.1)
hole = kit.cyl("hole", 1.85, 4, 0, 1.55, 12.3, P["steel"], 32, axis="Y")
b = tab.modifiers.new("h", "BOOLEAN"); b.object = hole; b.operation = "DIFFERENCE"
kit.bpy.context.view_layer.objects.active = tab; kit.bpy.ops.object.modifier_apply(modifier="h"); kit.bpy.data.objects.remove(hole)
t = kit.text("LM7805", 1.3, 0, -2.25, 5.5, P["silk"]); t.rotation_euler[0] = 1.5708
kit.part_anchor("tab", 0, 2.4, 13.5)
kit.part_anchor("die", 0, -2.6, 3.0)
for i, nm in enumerate(("IN", "GND", "OUT")):
    x = -2.54 + i * 2.54
    kit.box(f"lead_{nm}_w", 1.4, 0.5, 2.0, x, 0, -2.0, P["tin"])
    kit.box(f"lead_{nm}", 0.8, 0.5, 11.0, x, 0, -13.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -14.5 - (3.0 if i == 1 else 0))
kit.export()
