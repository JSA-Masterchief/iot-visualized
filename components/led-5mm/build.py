"""5 mm red LED (Kingbright WP7113SRD/D). Units: mm.
Lead spacing 2.54 mm and the flat on the cathode side from KiCad LED_D5.0mm; 5 mm body.
Body height, flange and the internal anvil/post are approximate."""
import kit
kit.start()
P = kit.palette()
red = kit.glass("epoxy_red", (0.95, 0.08, 0.05), 0.5)
# flange with a flat on the cathode (-X) side
fl = kit.cyl("flange", 2.9, 1.0, 0, 0, 0, red, 48)
cut = kit.box("cut", 2, 8, 3, -3.65, 0, -1, red)
b = fl.modifiers.new("f", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"
kit.bpy.context.view_layer.objects.active = fl; kit.bpy.ops.object.modifier_apply(modifier="f"); kit.bpy.data.objects.remove(cut)
kit.cyl("body", 2.5, 5.2, 0, 0, 1.0, red, 48)
kit.dome("tip", 2.5, 0, 0, 6.2, red)
# inside: the big anvil holds the die (cathode), the small post is the anode
kit.box("anvil", 1.4, 0.5, 4.2, -0.9, 0, 0.4, P["steel"])
kit.box("cup", 1.6, 1.0, 0.5, -0.9, 0, 4.5, P["steel"])
kit.box("die", 0.35, 0.35, 0.2, -0.9, 0, 5.0, kit.mat("die", (1, 0.3, 0.2), 0, .3))
kit.box("post", 0.8, 0.5, 4.0, 0.95, 0, 0.4, P["steel"])
kit.part_anchor("die", -0.9, 0, 6.2)
kit.part_anchor("flat", -2.7, 0, 0.6)
kit.part_anchor("lens", 0.0, 0, 8.9)
for x, nm, ln in ((-1.27, "K", 17.0), (1.27, "A", 19.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln + 0.6, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
