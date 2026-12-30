"""Seeed Grove barometer, high accuracy (HP206F). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.4, 41.8, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -17.2, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -17.2, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -17.2, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -17.2, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -17.2, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -17.2, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -17.2, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -17.2, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -17.2, BT + 6.4)
kit.box("hp206f_chip", 4.0, 4.0, 1.0, 0, 6, BT, P["ic"], 0.1)
kit.part_anchor("hp206f", 0, 6, BT + 1.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
