"""Seeed Grove water level sensor (I2C, strip). Units: mm. Z up, board bottom at z=0. Outline approximate unless the wiki gives a size."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.0, 133.0, BT, 0, 0, 0, kit.mat("pcb_grove_blue", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -62.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -62.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -62.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -62.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -62.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -62.8, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -62.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -62.8, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -62.8, BT + 6.4)
kit.box("strip", 6.0, 110.0, 1.0, 0, 0.0, BT, P["gold"], 0.05)
kit.box("controller", 4.0, 4.0, 1.0, 0, -58.0, BT, P["ic"], 0.05)
kit.part_anchor("strip", 0, 0.0, BT + 0.5)
kit.part_anchor("chip", 0, -58.0, BT + 1.5)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
