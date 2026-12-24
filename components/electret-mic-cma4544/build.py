"""Electret condenser microphone CMA-4544PF-W. Units: mm.
Body 9.7 mm across and 4.5 mm high, leads 2.54 mm apart, from the datasheet mechanical drawing."""
import kit
kit.start()
P = kit.palette()
can = kit.mat("mic_can", (0.1, 0.1, 0.11), 0.2, .5)
kit.cyl("can", 4.85, 4.5, 0, 0, 0.0, can, 48)
kit.cyl("mesh", 4.7, 0.2, 0, 0, 4.5, kit.mat("mic_mesh", (0.2, 0.2, 0.21), 0.5, .6), 48)
kit.part_anchor("diaphragm", 0, 0, 4.9)
kit.part_anchor("fet", 0, 0, 2.0)
for nm, y in (("OUT", 1.27), ("GND", -1.27)):
    kit.box(f"lead_{nm}", 0.45, 0.45, 8.0, 0, y, -8.0, P["tin"])
    kit.pin_anchor(nm, 0, y, -9.5)
kit.export()
