"""Seeed Grove 0.54 in red dual alphanumeric display. Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_grove_black", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -16.3, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -16.3, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -16.3, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -16.3, BT + 6.4)
kit.box("digit_a", 14.0, 10.0, 2.0, -8, 6, BT, P["ic"], 0.1)
kit.box("digit_b", 14.0, 10.0, 2.0, 8, 6, BT, P["ic"], 0.1)
kit.box("segments_a", 10.0, 6.0, 0.6, -8, 6, BT + 2.0, P["red"], 0.05)
kit.box("segments_b", 10.0, 6.0, 0.6, 8, 6, BT + 2.0, P["red"], 0.05)
kit.part_anchor("display", 0, 6, BT + 2.6)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
