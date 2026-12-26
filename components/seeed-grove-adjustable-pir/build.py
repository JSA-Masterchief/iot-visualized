"""Seeed Grove adjustable PIR motion sensor. Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -6.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -6.3, BT + 6.4)
kit.cyl("lens", 7.0, 4.0, 0, 3.0, BT, P["white"], 40)
kit.cyl("pot_time", 1.5, 2.0, 11.0, -2.0, BT, P["gold"], 24)
kit.cyl("pot_sens", 1.5, 2.0, 15.0, -2.0, BT, P["gold"], 24)
kit.part_anchor("pyro", 0, 3.0, BT + 2.0)
kit.part_anchor("lens", 0, 3.0, BT + 4.0)
kit.part_anchor("pots", 13.0, -2.0, BT + 2.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
