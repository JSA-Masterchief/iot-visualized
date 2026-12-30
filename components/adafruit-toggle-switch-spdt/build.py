"""Adafruit 3221 mini toggle switch (MTS-102 type). Units: mm. 32.9 x 13.1 x 12.0 mm overall from the page; lug pitch 4.7 mm from the drawing; thread and lever approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 13.2, 7.9, 9.5, 0, 0, 0, kit.mat("tog_blue", (0.05, 0.2, 0.55), 0, .4), 0.4)
kit.cyl("thread", 3.0, 8.8, 0, 0, 9.5, P["steel"], 32)
kit.cyl("nut", 4.5, 1.5, 0, 0, 14.0, P["steel"], 6)
kit.cyl("lever", 1.5, 11.0, 0, 0, 18.3, P["tin"], 24)
kit.part_anchor("lever", 0, 0, 29.0)
kit.part_anchor("body", 6.0, 3.0, 5.0)
for nm, x in (("LUG_A", -4.7), ("COMMON", 0.0), ("LUG_B", 4.7)):
    kit.box(f"lug_{nm}", 0.8, 2.0, 4.0, x, 0, -4.0, P["tin"])
    kit.pin_anchor(nm, x, 0, -4.5)
kit.export()
