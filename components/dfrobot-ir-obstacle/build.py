"""DFRobot Gravity digital adjustable IR proximity sensor (SEN0019). Units: mm. Z up, cylinder lying on the table, lens end toward +X.
# W9 review: rebuilt from the wiki dimension drawing (45 mm long, 18 mm diameter, nuts 23.2 mm) and product photo: an M18 threaded cylinder with a cable, not a PCB."""
import kit, fam
kit.start()
P = kit.palette()
Z = 11.6                       # axis height: the 23.2 mm nuts rest on the table
yel = kit.mat("m18_yellow", (0.85, 0.55, 0.02), 0, .5)
blk = kit.mat("m18_black", (0.02, 0.02, 0.025), 0, .6)
lens = kit.mat("ir_lens_dark_red", (0.18, 0.02, 0.03), 0, .2)
kit.cyl("body", 9.0, 41.5, -1.25, 0, Z, yel, 48, axis="X")
kit.cyl("nut_a", 11.6, 4.0, 6.0, 0, Z, blk, 6, axis="X")
kit.cyl("nut_b", 11.6, 4.0, 11.0, 0, Z, blk, 6, axis="X")
kit.cyl("lens_cap", 9.0, 3.0, 21.0, 0, Z, lens, 48, axis="X")
kit.cyl("emitter_lens", 3.0, 0.4, 22.6, -3.8, Z, kit.mat("ir_lens2", (0.3, 0.04, 0.05), 0, .2), 24, axis="X")
kit.cyl("receiver_lens", 3.0, 0.4, 22.6, 3.8, Z, kit.mat("ir_lens3", (0.3, 0.04, 0.05), 0, .2), 24, axis="X")
kit.cyl("cable", 2.2, 22.0, -33.0, 0, Z, blk, 20, axis="X")
for pid, y, col in (("VCC", -1.6, (0.35, 0.18, 0.05)), ("GND", 0.0, (0.05, 0.2, 0.7)), ("OUT", 1.6, (0.02, 0.02, 0.025))):
    kit.cyl("wire_" + pid, 0.5, 7.0, -47.5, y, Z, kit.mat("wire_" + pid, col, 0, .5), 10, axis="X")
    kit.pin_anchor(pid, -51.2, y, Z)
kit.part_anchor("emitter", 22.8, -3.8, Z)
kit.part_anchor("receiver", 22.8, 3.8, Z)
kit.part_anchor("connector", -44.0, 0, Z + 1.5)
kit.export()
