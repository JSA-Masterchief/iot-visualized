"""Diodes Inc. DB101-DB107 (DS21211), DB-1. Units: mm. Top view, +Y at the top of the drawing: ~ ~ on the top edge, + (left) and - (right)
on the bottom edge. Body about 9.4 x 6.35 x 3.3 mm and lead pitch 5.15 mm (table typical M); row spacing 7.6 mm is the middle of the B range."""
import kit
kit.start()
P = kit.palette()
kit.box("body", 9.4, 6.35, 3.3, 0, 0, 4.5, P["ic"], 0.1)
kit.box("mark", 1.2, 0.3, 0.05, -2.575, -1.9, 7.78, P["silk"])
kit.part_anchor("body", 0, 0, 8.6)
kit.part_anchor("die", 0, 0, 5.5)
for pid, x, y in (("AC1", -2.575, 3.8), ("AC2", 2.575, 3.8), ("PLUS", -2.575, -3.8), ("MINUS", 2.575, -3.8)):
    kit.box("lead_" + pid, 0.5, 0.4, 6.0, x, y, -1.5, P["tin"])
    kit.box("stub_" + pid, 0.5, 1.0, 0.4, x, y * 0.9, 5.2, P["tin"])
    kit.pin_anchor(pid, x, y, -3.2)
kit.export()
