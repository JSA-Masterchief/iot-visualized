"""Kingbright WP7113QWC/D 5 mm (T-1 3/4) white LED, water clear lens. Units: mm.
Flange 5.9 mm, body 5.0 mm, 1.0 mm flange height and the 8.6 mm overall height are from the Kingbright drawing.
The cathode is the lead the drawing labels Cathode. The datasheet shows no flat on the flange, so none is modelled.
Lead length is shortened in the model (the datasheet gives 27 mm minimum). Lens height and anvil are approximate."""
import kit
kit.start()
P = kit.palette()
lens = kit.glass("water_clear", (0.75, 0.9, 1.0), 0.25)
kit.cyl("flange", 2.95, 1.0, 0, 0, 0, lens, 48)
kit.cyl("body", 2.5, 5.1, 0, 0, 1.0, lens, 48)
kit.dome("lens", 2.5, 0, 0, 6.1, lens)
kit.box("anvil", 1.4, 0.5, 4.0, -0.9, 0, 1.2, P["steel"])
kit.box("cup", 1.6, 1.0, 0.5, -0.9, 0, 4.2, P["steel"])
kit.box("die", 0.35, 0.35, 0.2, -0.9, 0, 4.7, kit.mat("die", (0.95, 0.95, 0.9), 0, .3))
kit.box("post", 0.8, 0.5, 4.0, 0.95, 0, 1.2, P["steel"])
kit.part_anchor("die", -0.9, 0, 4.9)
kit.part_anchor("lens", 0.0, 0, 8.6)
for x, nm, ln in ((-1.27, "K", 15.0), (1.27, "A", 15.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 0.5)
kit.export()
