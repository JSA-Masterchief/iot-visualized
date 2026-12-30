"""Seeed Grove 10 A DC current sensor (ACS725). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 30.0, 30.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -11.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -11.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -11.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -11.3, BT + 6.4)
kit.box("acs725_chip", 6.0, 6.0, 1.2, 0, 6, BT, P["ic"], 0.1)
kit.box("screw_terminal_a", 8.0, 6.0, 5.0, -8, 6, BT, P["tin"], 0.1)
kit.box("screw_terminal_b", 8.0, 6.0, 5.0, 8, 6, BT, P["tin"], 0.1)
kit.part_anchor("acs725", 0, 6, BT + 1.2)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
