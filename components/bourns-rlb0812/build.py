"""Bourns RLB0812 series radial lead inductor. Units: mm.
Body diameter 6.7 mm (+/- 0.5), body height 10.0 mm (+/- 1.0), lead spacing 3.0 mm (+/- 0.5), standoff 2.5 mm and
lead length 25 mm (+/- 5), lead diameter 0.65 mm, all from the Bourns RLB product dimension table. The lead length in the
model is the datasheet's nominal value, and the body is a plain cylinder (the datasheet has a drawing of the shape)."""
import kit
kit.start()
P = kit.palette()
tube = kit.mat("shrink_tube", (0.45, 0.25, 0.1), 0, .5)
kit.cyl("body", 3.35, 10.0, 0, 0, 2.5, kit.mat("ferrite_core", (0.04, 0.04, 0.045), 0, .45), 40)
kit.cyl("tube", 3.4, 10.0, 0, 0, 2.5, tube, 40)
kit.part_anchor("core", 0, 0, 7.5)
kit.part_anchor("tube", 0, 0, 12.5)
for x, nm in ((-1.5, "P1"), (1.5, "P2")):
    kit.cyl(f"lead_{nm}", 0.325, 25.0, x, 0, -22.5, P["tin"], 12)
    kit.pin_anchor(nm, x, 0, -22.5)
kit.export()
