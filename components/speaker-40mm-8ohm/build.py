"""Same Sky CLS0402MA-1 40 mm round speaker. Units: mm. 40 mm diameter and 5.3 mm depth from the datasheet.
The cone, dust cap and frame shape are approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("frame", 20.0, 5.3, 0, 0, 0, kit.mat("frame", (0.05, 0.05, 0.05), 0, .5), 64)
kit.cyl("cone", 17.0, 0.6, 0, 0, 3.0, kit.mat("cone", (0.85, 0.85, 0.82), 0, .6), 64)
kit.cyl("cap", 5.0, 1.4, 0, 0, 3.6, P["steel"], 32)
kit.part_anchor("cone", 0, 0, 5.0)
kit.part_anchor("cap", 0, 0, 5.0)
for x, nm in ((-6.0, "T1"), (6.0, "T2")):
    kit.box(f"pad_{nm}", 3.0, 2.0, 0.3, x, -14.0, 0.0, P["tin"])
    kit.pin_anchor(nm, x, -14.0, -1.2)
kit.export()
