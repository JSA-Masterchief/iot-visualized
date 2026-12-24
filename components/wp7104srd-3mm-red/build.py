"""Kingbright WP7104SRD/D 3 mm (T-1) super bright red LED. Units: mm.
Lead spacing 2.54 mm, the 3.2 mm flange, the 2.9 mm body and the 5.4 mm overall height are from the Kingbright
package drawing. The cathode is the lead marked CATHODE on the drawing. Lead length is shortened in the model
(the datasheet gives 27 mm minimum); the dome is approximate."""
import kit
kit.start()
P = kit.palette()
red = kit.glass("epoxy_red", (0.95, 0.08, 0.05), 0.5)
kit.cyl("flange", 1.6, 1.0, 0, 0, 0, red, 40)
kit.cyl("body", 1.45, 2.95, 0, 0, 1.0, red, 40)
kit.dome("tip", 1.45, 0, 0, 3.95, red)
kit.box("anvil", 0.9, 0.4, 2.0, -0.6, 0, 1.2, P["steel"])
kit.box("die", 0.3, 0.3, 0.15, -0.6, 0, 2.2, kit.mat("die", (1, 0.3, 0.2), 0, .3))
kit.part_anchor("die", -0.6, 0, 2.3)
kit.part_anchor("lens", 0, 0, 5.4)
for x, nm, ln in ((-1.27, "K", 15.0), (1.27, "A", 15.0)):
    kit.box(f"lead_{nm}", 0.5, 0.5, ln, x, 0, -ln, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 0.5)
kit.export()
