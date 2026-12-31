"""Seeed Grove smart IR gesture sensor (PAJ7660). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 43.0, 21.0, BT, 0, 0, 0, kit.mat("pcb_grove_green", (0.04, 0.32, 0.1), 0, .5), 0.0)
kit.box("grove_housing", 10.0, 5.0, 6.0, 0, -6.8, BT, P["white"], 0.2)
kit.box("grove_pin", 0.6, 0.6, 6.2, -3.0, -6.8, BT, P["gold"], 0.05)
kit.pin_anchor("GND", -3.0, -6.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, -1.0, -6.8, BT, P["gold"], 0.05)
kit.pin_anchor("VCC", -1.0, -6.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 1.0, -6.8, BT, P["gold"], 0.05)
kit.pin_anchor("SDA", 1.0, -6.8, BT + 6.4)
kit.box("grove_pin", 0.6, 0.6, 6.2, 3.0, -6.8, BT, P["gold"], 0.05)
kit.pin_anchor("SCL", 3.0, -6.8, BT + 6.4)
kit.box("paj_camera", 6.0, 6.0, 3.0, 0, 4, BT, P["ic"], 0.2)
kit.box("paj_lens", 3.0, 3.0, 1.0, 0, 4, BT + 3.0, P["crystal"], 0.2)
kit.part_anchor("paj7660", 0, 4, BT + 4.0)
# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings
kit.export()
