"""Vishay BAV70 (doc 86376), SOT-23. Units: mm. Simplified SOT-23: pins 1 and 2 at the bottom of the drawing, pin 3 at the top centre.
Body about 2.9 x 1.3 mm outline; pad spacing approximate."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 2.0, 2.6, 1.0, 0, 0, 0.4, kit.mat("body", (0.05, 0.05, 0.06), 0, .45), 0.1)
kit.box("mark", 0.8, 0.5, 0.05, -0.3, 0.4, 1.42, kit.mat("mark", (0.9, 0.9, 0.9), 0, .4))
kit.part_anchor("die", 0, 0, 1.9)
for pid, x, y in (("A1", -0.95, -1.1), ("A2", 0.95, -1.1), ("K", 0.0, 1.1)):
    kit.box("lead_" + pid, 0.5, 0.6, 0.2, x, y, 0.1, P["tin"], 0.05)
    kit.pin_anchor(pid, x, y, -0.5)
kit.export()
