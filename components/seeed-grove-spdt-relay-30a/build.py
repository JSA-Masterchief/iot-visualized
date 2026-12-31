"""Seeed Grove SPDT relay (30 A). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -16.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC_W", 1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -16.3, BT + 6.4)
kit.box("relay30_body", 24.0, 20.0, 18.0, 0, 6, BT, P["red"], 0.6)
kit.box("relay30_cap", 24.0, 20.0, 3.0, 0, 6, BT + 18.0, P["plastic"], 0.6)
kit.pin_anchor("COM", -10, 18, BT + 2.0)
kit.pin_anchor("NC", 0, 18, BT + 2.0)
kit.pin_anchor("NO", 10, 18, BT + 2.0)
kit.part_anchor("spdt_30a", 0, 6, BT + 21.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
