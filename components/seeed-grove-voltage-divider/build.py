"""Seeed Grove voltage divider. Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 24.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -6.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("NC", 1.0, -6.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -6.3, BT, P["gold"], 0.05)
kit.pin_anchor("SIG", 3.0, -6.3, BT + 6.4)
kit.box("dial_switch", 4.0, 4.0, 2.0, 6, 5, BT, P["ic"], 0.1)
kit.box("j1_terminal", 6.0, 3.0, 3.0, -6, 5, BT, P["tin"], 0.05)
kit.pin_anchor("J1", -6, 5, BT + 3.0)
kit.part_anchor("divider", 0, 0, BT + 1.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
