"""Kingbright WP59EGW bi-colour 5 mm LED (red and green chips, common cathode). Units: mm.
Dome diameter 5 mm, flange 5.9 mm, body and leads from the datasheet drawing. Leads 2.54 mm apart."""
import kit
kit.start()
P = kit.palette()
ep = kit.glass("epoxy_bicolour", (0.95, 0.9, 0.85), 0.5)
kit.cyl("flange", 2.95, 1.0, 0, 0, 0, ep, 48)
kit.cyl("body", 2.5, 5.0, 0, 0, 1.0, ep, 48)
kit.dome("tip", 2.5, 0, 0, 6.0, ep)
kit.box("die_red", 0.4, 0.4, 0.2, -0.6, 0, 3.4, kit.mat("die_red", (1, 0.25, 0.15), 0, .3))
kit.box("die_green", 0.4, 0.4, 0.2, 0.6, 0, 3.4, kit.mat("die_green", (0.1, 0.85, 0.25), 0, .3))
kit.part_anchor("die_red", -0.6, 0, 3.8)
kit.part_anchor("die_green", 0.6, 0, 3.8)
for nm, x in (("AR", -2.54), ("K", 0.0), ("AG", 2.54)):
    kit.box(f"lead_{nm}", 0.5, 0.5, 10.0, x, 0, -10.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -11.5)
kit.export()
