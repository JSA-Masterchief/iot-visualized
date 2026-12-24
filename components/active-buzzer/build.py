"""Active buzzer, 12 mm, with built-in driver (Multicomp, Farnell 2171929). Units: mm.
12 mm diameter, 9.5 mm height and 7.6 mm pin spacing from KiCad Buzzer_12x9.5RM7.6."""
import kit
kit.start()
P = kit.palette()
kit.cyl("housing", 6.0, 9.5, 0, 0, 0, P["plastic"], 64)
kit.cyl("top_ring", 5.6, 0.05, 0, 0, 9.5, kit.mat("matte", (0.05, 0.05, 0.05), 0, .9), 64)
kit.cyl("sound_hole", 1.0, 0.1, 0, 0, 9.45, kit.mat("void", (0, 0, 0), 0, 1), 32)
kit.text("+", 2.2, 3.8, 0, 9.56, P["silk"])
kit.part_anchor("hole", 0, 0, 10.8)
kit.part_anchor("driver", -3.5, 0, 6.0)
for x, nm, ln in ((3.8, "PLUS", 16.0), (-3.8, "MINUS", 13.0)):
    kit.box(f"lead_{nm}", 0.6, 0.6, ln, x, 0, -ln + 0.3, P["tin"])
    kit.pin_anchor(nm, x, 0, -ln - 1.5)
kit.export()
