"""onsemi 2N2907A in TO-18 (case 206AA) metal can, 3 leads. Units: mm.
Same TO-18 package as the 2N2222A: can diameter 5.84 mm max and height 4.32 to 5.33 mm, leads 0.41 to 0.53 mm, at least 12.7 mm
long, from the onsemi drawing. The lead circle is approximate (2.54 mm equilateral triangle), as for the 2N2222A."""
import kit
kit.start()
P = kit.palette()
can = kit.mat("can_steel", (0.7, 0.7, 0.72), 1, .35)
kit.cyl("can", 2.8, 4.8, 0, 0, 0, can, 40)
kit.cyl("key", 0.3, 0.6, 0, 2.8, 0.0, can, 12)
kit.part_anchor("can", 0, 0, 2.4)
kit.part_anchor("die", 0, 0, 2.5)
for x, y, nm in ((0.0, 1.47, "C"), (-1.27, -0.73, "E"), (1.27, -0.73, "B")):
    kit.cyl(f"lead_{nm}", 0.23, 13.0, x, y, -13.0, P["tin"], 12)
    kit.pin_anchor(nm, x, y, -13.5)
kit.export()
