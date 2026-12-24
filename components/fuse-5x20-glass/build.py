"""Bel Fuse 5SF series quick-acting fuse, 5 x 20 mm glass tube. Units: mm. Overall 5 mm diameter and 20 mm length from the
datasheet title; the end-cap width and the wire ends are approximate."""
import kit
kit.start()
P = kit.palette()
kit.cyl("glass", 2.5, 15.0, 0, 0, 3.0, kit.glass("glass_tube", (0.75, 0.85, 0.9), 0.4), 40, axis="X")
kit.cyl("cap_1", 2.5, 2.5, -8.75, 0, 3.0, P["tin"], 32, axis="X")
kit.cyl("cap_2", 2.5, 2.5, 8.75, 0, 3.0, P["tin"], 32, axis="X")
kit.part_anchor("glass", 0, 0, 5.5)
kit.pin_anchor("C1", -10.5, 0, 3.0)
kit.pin_anchor("C2", 10.5, 0, 3.0)
kit.export()
